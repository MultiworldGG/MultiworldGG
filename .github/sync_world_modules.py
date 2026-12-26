"""Materialize pinned world submodules into real ``worlds/<name>/`` directories.

Reads the submodules of a ``world-submodules`` checkout (never initialized), fetches
each world's folder at the pinned commit, applies the MultiworldGG conventions,
and three-way merges the upstream change onto the target checkout's existing
copy. The target's lock file records the upstream pin each directory was last
synced from, so only worlds whose pin moved are touched.

``.gitmodules`` keys read per submodule, beyond ``path`` and ``url``:
    tag: release tag the gitlink points at.
    version: released world version, written to the manifest's ``world_version``.
    world-path: folder holding the world inside the upstream repo. Detected when
        absent: ``worlds/<name>`` in an Archipelago fork, else the repo root.
    asset: release asset to unpack instead, for repos whose tagged tree does not
        hold the released world source.
"""
from __future__ import annotations

import argparse
import ast
import builtins
import codecs
import errno
import hashlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import symtable
import sys
import tempfile
import tokenize
import unicodedata
import urllib.parse
import urllib.request
import warnings
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from functools import partial
from itertools import accumulate
from pathlib import Path, PurePosixPath

from pathspec import GitIgnoreSpec

LOCK_PATH = ".github/world_modules.lock.json"
GLOBAL_IGNORE = "data/GLOBAL.apignore"
REPO_META = {".git", ".github", ".gitignore", ".gitattributes", ".gitmodules"}
# an upstream .gitattributes would steer how the target repository stores the world
SKIP_NAMES = {"__pycache__", ".git", ".gitattributes"}
# names NTFS or HFS+ resolve to .git; git refuses to add or to receive them
GIT_ALIAS = re.compile(r"(?:.*\\)?(?:\.git|git~\d+)[ .]*(?:[:\\].*)?", re.I | re.S)
HFS_IGNORED = dict.fromkeys([*range(0x200C, 0x2010), *range(0x202A, 0x202F), *range(0x206A, 0x2070), 0xFEFF])
# a line merge of these can load and still hold an entry twice
DATA_FILES = (".json", ".yaml", ".yml", ".csv")
LFS_POINTER = b"version https://git-lfs.github.com/spec/"
MAX_ASSET_BYTES = 1 << 30
# GitHub rejects a push that holds a larger file
MAX_FILE_BYTES = 95 << 20
MAX_LINK_DEPTH = 3
WORLD_SECONDS = 900
# upstream .gitmodules name the repos nested gitlinks are fetched from
GIT_ENV = {"GIT_ALLOW_PROTOCOL": "https", "GIT_TERMINAL_PROMPT": "0"}


@dataclass(frozen=True)
class Pin:
    url: str
    sha: str
    tag: str = ""
    version: str = ""
    path: str = ""
    asset: str = ""

    def label(self) -> str:
        return f"{self.tag or 'commit'} ({self.sha[:7]})"

    @property
    def core(self) -> bool:
        return bool(re.search(r"github\.com[:/]ArchipelagoMW/Archipelago(\.git)?/?$", self.url, re.I))


@dataclass
class Result:
    name: str
    action: str
    old: str = ""
    new: str = ""
    changed: int = 0
    notes: list[str] = field(default_factory=list)


class TimeLimit(Exception):
    pass


@contextmanager
def time_limit(seconds: int) -> Iterator[None]:
    """Raise ``TimeLimit`` in the block after ``seconds``; unlimited where SIGALRM is missing."""
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def expire(signum: int, frame: object) -> None:
        raise TimeLimit(f"gave up after {seconds} seconds")

    previous = signal.signal(signal.SIGALRM, expire)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def plain(text: object) -> str:
    """``text`` on one line that neither a workflow command nor markdown can break out of."""
    return " ".join(str(text).split()).replace("<", "&lt;")


def code(text: str) -> str:
    return "`" + " ".join(text.split()).replace("`", "'") + "`"


def skipped(rel: str) -> bool:
    """Whether upstream path ``rel`` must stay out of the target repository."""
    parts = PurePosixPath(rel.translate(HFS_IGNORED)).parts
    return any(part.lower() in SKIP_NAMES or GIT_ALIAS.fullmatch(part) for part in parts)


def git(cwd: Path, *args: str, stdin: bytes | None = None, check: bool = True) -> bytes:
    proc = subprocess.run(
        ["git", "-c", "core.autocrlf=false", "-c", "core.quotepath=false", *args],
        cwd=cwd, input=stdin, capture_output=True, env={**os.environ, **GIT_ENV},
    )
    if check and proc.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])} failed: {proc.stderr.decode(errors='replace').strip()[-400:]}")
    return proc.stdout


def read_modules(modules: Path) -> dict[str, Pin]:
    """Map world name to its pin, from ``.gitmodules`` and the gitlinks at HEAD."""
    config: dict[str, dict[str, str]] = {}
    for line in git(modules, "config", "-f", ".gitmodules", "--list").decode().splitlines():
        key, _, value = line.partition("=")
        match = re.fullmatch(r"submodule\.(.+)\.([a-z-]+)", key)
        if match:
            config.setdefault(match.group(1), {})[match.group(2)] = value
    links = {}
    for line in git(modules, "ls-tree", "HEAD", "worlds/").decode().splitlines():
        meta, path = line.split("\t", 1)
        mode, _, sha = meta.split()
        if mode == "160000":
            links[path] = sha
    pins = {}
    for entry in config.values():
        path = entry.get("path", "")
        if path in links:
            pins[PurePosixPath(path).name] = Pin(
                url=entry["url"], sha=links[path], tag=entry.get("tag", ""), version=entry.get("version", ""),
                path=entry.get("world-path", ""), asset=entry.get("asset", ""),
            )
    return pins


class Upstream:
    """Blobless clones of upstream repos, one per URL, kept under ``root``."""

    def __init__(self, root: Path):
        self.root = root

    def repo(self, url: str, sha: str) -> Path:
        repo = self.root / hashlib.sha1(url.encode()).hexdigest()[:16]
        if not repo.exists():
            repo.mkdir(parents=True)
            git(repo, "init", "-q", "--bare")
            git(repo, "remote", "add", "origin", url)
        if git(repo, "rev-parse", "-q", "--verify", f"{sha}^{{commit}}", check=False):
            return repo
        try:
            git(repo, "fetch", "-q", "--no-tags", "--depth", "1", "--filter=blob:none", "origin", sha)
        except RuntimeError:
            git(repo, "fetch", "-q", "--tags", "origin")
        return repo

    def world_path(self, repo: Path, pin: Pin, name: str) -> str:
        if pin.path:
            return "" if pin.path == "." else pin.path.strip("/")
        top = set(git(repo, "ls-tree", "--name-only", pin.sha).decode().splitlines())
        if "MultiServer.py" in top:
            return f"worlds/{name}"
        if "__init__.py" in top:
            return ""
        raise RuntimeError("cannot locate the world folder; set world-path in .gitmodules")

    def export(self, pin: Pin, name: str, dest: Path) -> list[str]:
        """Write the pinned world folder to ``dest``.

        Returns:
            Folders filled from nested gitlinks, relative to ``dest``.
        """
        if pin.asset:
            export_asset(pin, dest)
            return []
        repo = self.repo(pin.url, pin.sha)
        return self._export_tree(repo, pin.url, pin.sha, self.world_path(repo, pin, name), dest, REPO_META)

    def _export_tree(self, repo: Path, url: str, sha: str, path: str, dest: Path, meta: set[str],
                     depth: int = 0) -> list[str]:
        if depth > MAX_LINK_DEPTH:
            raise RuntimeError(f"gitlinks nest deeper than {MAX_LINK_DEPTH} levels")
        treeish = f"{sha}:{path}" if path else sha
        blobs, links = [], []
        for record in git(repo, "ls-tree", "-r", "-z", treeish).split(b"\0"):
            if not record:
                continue
            head, rel = record.split(b"\t", 1)
            mode, _, oid = head.decode().split()
            rel = rel.decode()
            parts = PurePosixPath(rel).parts
            if skipped(rel) or (not path and parts[0] in meta):
                continue
            if ".." in parts or rel.startswith("/"):
                raise RuntimeError(f"upstream tree holds an unsafe path: {rel!r}")
            if mode == "160000":
                links.append((rel, oid))
            elif mode != "120000":
                blobs.append((rel, oid))
        dest.mkdir(parents=True, exist_ok=True)
        if blobs:
            wanted = "\n".join(sorted({oid for _, oid in blobs})).encode()
            git(repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", "-q", "--no-tags",
                "--no-write-fetch-head", "--filter=blob:none", "--stdin", "origin", stdin=wanted, check=False)
            out = git(repo, "cat-file", "--batch", stdin="\n".join(oid for _, oid in blobs).encode())
            pos = 0
            for rel, oid in blobs:
                end = out.index(b"\n", pos)
                header = out[pos:end].split()
                if len(header) != 3:
                    raise RuntimeError(f"upstream object {oid} for {rel!r} is unavailable")
                size = int(header[2])
                write_file(dest, rel, out[end + 1:end + 1 + size])
                pos = end + 2 + size
        vendored = []
        if links:
            sub_urls = self._submodule_urls(repo, url, sha)
            for rel, oid in links:
                key = f"{path}/{rel}" if path else rel
                if key not in sub_urls:
                    raise RuntimeError(f"nested gitlink {key!r} has no .gitmodules entry upstream")
                sub = self.repo(sub_urls[key], oid)
                nested = self._export_tree(sub, sub_urls[key], oid, "", dest / rel, {".git", ".github"}, depth + 1)
                vendored += [rel, *(f"{rel}/{inner}" for inner in nested)]
        return vendored

    @staticmethod
    def _submodule_urls(repo: Path, url: str, sha: str) -> dict[str, str]:
        blob = git(repo, "show", f"{sha}:.gitmodules")
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(blob)
        try:
            lines = git(repo, "config", "-f", tmp.name, "--list").decode().splitlines()
        finally:
            os.unlink(tmp.name)
        entries: dict[str, dict[str, str]] = {}
        for line in lines:
            key, _, value = line.partition("=")
            match = re.fullmatch(r"submodule\.(.+)\.([a-z-]+)", key)
            if match:
                entries.setdefault(match.group(1), {})[match.group(2)] = value
        base = url.removesuffix(".git") + "/"
        urls = {}
        for entry in entries.values():
            if "path" in entry and "url" in entry:
                link = re.sub(r"^git@github\.com:", "https://github.com/", entry["url"])
                urls[entry["path"]] = urllib.parse.urljoin(base, link) if link.startswith(".") else link
        return urls


def write_file(root: Path, rel: str, data: bytes) -> None:
    target = (root / rel).resolve()
    if root.resolve() not in target.parents:
        raise RuntimeError(f"refusing to write outside the world folder: {rel!r}")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    except OSError as error:
        print(f"::warning::skipped {plain(repr(rel))}: {plain(error)}")


def export_asset(pin: Pin, dest: Path) -> None:
    """Unpack the pinned release's ``.apworld`` asset into ``dest``."""
    base = pin.url.removesuffix(".git")
    url = f"{base}/releases/download/{urllib.parse.quote(pin.tag)}/{urllib.parse.quote(pin.asset)}"
    request = urllib.request.Request(url, headers={"User-Agent": "sync-world-modules"})
    with urllib.request.urlopen(request, timeout=300) as response:
        unpack_asset(zipfile.ZipFile(io.BytesIO(response.read())), dest, pin.asset)


def unpack_asset(archive: zipfile.ZipFile, dest: Path, label: str = "asset") -> None:
    """Unpack a packed world: its one folder, with a manifest that may sit beside it."""
    if sum(info.file_size for info in archive.infolist()) > MAX_ASSET_BYTES:
        raise RuntimeError(f"{label} unpacks to more than {MAX_ASSET_BYTES >> 20} MiB")
    # loose files first, so the packed folder's own manifest wins
    names = sorted(
        (n for n in archive.namelist() if not n.endswith(("/", ".pyc")) and not skipped(n)), key=lambda n: "/" in n)
    tops = {n.split("/", 1)[0] for n in names if "/" in n}
    loose = {n for n in names if "/" not in n}
    strip = len(tops.pop()) + 1 if len(tops) == 1 and loose <= {"archipelago.json"} else 0
    dest.mkdir(parents=True, exist_ok=True)
    for name in names:
        write_file(dest, name[strip:] if "/" in name else name, archive.read(name))


def list_files(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        return {}
    return {
        p.relative_to(root).as_posix(): p for p in root.rglob("*")
        if p.is_file() and not SKIP_NAMES.intersection(p.relative_to(root).parts)
    }


# --- MultiworldGG conventions ----------------------------------------------

PRUNED = re.compile(r"(^|/)(\.github|\.idea|\.vscode|build)/|\.py[co]$|\.ignore$")
KEPT_DOCS = re.compile(r"docs/(en_[^/]+|setup_[a-z]{2})\.md")
IGNORE_FILES = (".apignore", "apworld.ignore", "build/apworld.ignore")


def prune_tree(root: Path, global_ignore: list[str]) -> None:
    """Drop what the apworld build and the world's own ignore lists leave out."""
    lines = list(global_ignore)
    for name in IGNORE_FILES:
        try:
            own = (root / name).read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        lines += [line for line in own if line.strip() != "requirements.txt"]
    spec = GitIgnoreSpec.from_lines(lines)
    for rel, path in list_files(root).items():
        if rel == "archipelago.json" or KEPT_DOCS.fullmatch(rel):
            continue
        if PRUNED.search(rel) or spec.match_file(rel):
            path.unlink()


def normal_version(value: str) -> str | None:
    """Reduce a release version to the three integers ``world_version`` must hold."""
    match = re.match(r"\s*[vV]?(\d+(?:\.\d+)*)", value)
    return ".".join((match.group(1).split(".") + ["0", "0"])[:3]) if match else None


def manifest_value(root: Path, key: str) -> str | None:
    """A string from the world's manifest; None when it or the manifest is missing."""
    try:
        value = json.loads((root / "archipelago.json").read_bytes().decode("utf-8-sig")).get(key)
    except (OSError, UnicodeDecodeError, ValueError, AttributeError):
        return None
    return value if isinstance(value, str) else None


def dump_like(manifest: dict, like: bytes) -> bytes:
    """Serialize in the layout ``like`` uses: one line, or its indentation and inline lists."""
    text = like.decode("utf-8-sig").replace("\r\n", "\n")
    indent = re.search(r"\n([ \t]{1,8})\S", text)
    out = json.dumps(manifest, indent=indent.group(1) if indent else None, ensure_ascii=text.isascii())
    if indent and re.search(r"\[[^][\n]+\]", text):
        out = re.sub(r"\[\n\s*([^][{}]*?)\n\s*\]", lambda m: "[" + re.sub(r",\n\s*", ", ", m[1]) + "]", out)
    return (out + "\n" * text.endswith("\n")).encode()


def rewrite_manifest(data: bytes, version: str, game: str | None) -> bytes:
    """Give ``archipelago.json`` the keys a built apworld carries.

    A manifest without ``compatible_version`` is written out on one line, the
    way the apworld build emits it; one that has it keeps its layout.
    """
    manifest = json.loads(data.decode("utf-8-sig"))
    new = {
        "authors" if key == "contributors" and "authors" not in manifest else key: value
        for key, value in manifest.items()
    }
    released = normal_version(version or str(new.get("world_version", "")))
    if released:
        new["world_version"] = released
    if game:
        new["game"] = game
    if "compatible_version" not in new:
        new["compatible_version"] = 7
        new.setdefault("version", 7)
        return json.dumps(new).encode()
    if new == manifest:
        return data.replace(b"\r\n", b"\n")
    return dump_like(new, data)


def _name(node: ast.AST) -> str | None:
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


WORLD_CLASS = re.compile(rb"^class\s+\w+\s*\([^)]{0,400}\bWorld\b", re.M)


def world_game(root: Path) -> str | None:
    """The ``game`` of the folder's World subclass, when it is one string literal."""
    games: set[str | None] = set()
    for rel, path in list_files(root).items():
        if not rel.endswith(".py") or rel.split("/")[0] in ("test", "tests"):
            continue
        source = path.read_bytes()
        if not WORLD_CLASS.search(source):
            continue
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError):
            continue
        constants = {
            target.id: node.value.value for node in tree.body
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
            for target in node.targets if isinstance(target, ast.Name)
        }
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef) or not any(_name(base) == "World" for base in node.bases):
                continue
            for stmt in node.body:
                targets = stmt.targets if isinstance(stmt, ast.Assign) else [getattr(stmt, "target", None)]
                value = getattr(stmt, "value", None)
                if value is None or not any(isinstance(t, ast.Name) and t.id == "game" for t in targets):
                    continue
                game = constants.get(value.id) if isinstance(value, ast.Name) else getattr(value, "value", None)
                games.add(game if isinstance(game, str) else None)
    return games.pop() if len(games) == 1 else None


def secure_name(name: str) -> str:
    """Mirror werkzeug's ``secure_filename``, which the WebHost finds pages by."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9_.-]", "", "_".join(re.sub(r"[/\\]", " ", plain).split())).strip("._")


def rename_info_page(root: Path, game: str) -> None:
    """Name the single English game page so the WebHost finds it by the game's name."""
    pages = [page for page in (root / "docs").glob("en_*.md") if page.name != "en_Setup.md"]
    found = f"en_{secure_name(game)}.md"
    wanted = "en_" + re.sub(r'[<>:"|?*\x00-\x1f]', "", re.sub(r"[/\\]", " ", game)).strip(" ._") + ".md"
    if len(pages) == 1 and secure_name(pages[0].name).lower() != found.lower() and secure_name(wanted) == found:
        pages[0].rename(pages[0].with_name(wanted))


OPTIONS_SECTION = (
    "## Where is the options page?\n"
    "\n"
    "The [player options page for this game](../player-options) contains all the options you\n"
    "need to configure and export a config file.\n"
    "\n"
)


HAS_OPTIONS = re.compile(r"player-(options|settings)|^#+[ \t]*where is the (options|settings) page", re.I | re.M)


def add_options_section(text: str) -> str:
    """Link the options page from a game page that does not, below its title."""
    title = re.match(r"#(?!#)[^\n]*\n(?:[ \t]*\r?\n)*", text)
    if not title or HAS_OPTIONS.search(text):
        return text
    eol = "\r\n" if "\r\n" in text else "\n"
    head = title.group() if title.group().count("\n") > 1 else title.group() + eol
    return head + OPTIONS_SECTION.replace("\n", eol) + text[title.end():]


APNAME_BLOCK = (
    "try:\n"
    "    from Utils import instance_name as apname\n"
    "except ImportError:\n"
    "    apname = \"Archipelago\"\n"
)
# the block as bind_apname leaves it, blank line included
BOUND = re.compile(
    rb"^" + rb"\r?\n".join(map(re.escape, APNAME_BLOCK.encode().splitlines())) + rb"\r?\n(?:\r?\n)?", re.M)
BRAND = re.compile(r"(?<![\w./])Archipelago(?![\w/])")
AP_TOKEN = re.compile(r"\bAP\b")
TITLE_NAMES = {"base_title", "title"}
TITLE_CALLS = {"title", "wm_title"}
# MultiworldGG reads JSON through meteorjson, which has the same API
ORJSON = re.compile(rb"(?<![\w.-])orjson(?![\w-])")
ORJSON_PIN = re.compile(rb"^orjson(?![\w-])[^;#\r\n]*?(?=[ \t]*(?:[;#\r\n]|\Z))", re.M)
METEORJSON_PIN = b"meteorjson>=3.12,<4"


def _tutorial_literal(source: str) -> str:
    source = re.sub(r"\b([Aa])n Archipelago\b", r"\1 MultiworldGG", source)
    source = source.replace("d'Archipelago", "de MultiworldGG")
    return AP_TOKEN.sub("MWGG", BRAND.sub("MultiworldGG", source))


def _title_literal(source: str, fstring: bool, word: re.Pattern[str]) -> str:
    if fstring:
        return word.sub("{apname}", source)
    prefix, body = re.fullmatch(r"([A-Za-z]*)(.*)", source, re.S).groups()
    if "b" in prefix.lower() or not word.search(body):
        return source
    body = body.replace("{", "{{").replace("}", "}}")
    return "f" + prefix.replace("u", "").replace("U", "") + word.sub("{apname}", body)


def _description(call: ast.Call) -> ast.expr | None:
    if len(call.args) > 1:
        return None if any(isinstance(arg, ast.Starred) for arg in call.args[:2]) else call.args[1]
    return next((keyword.value for keyword in call.keywords if keyword.arg == "description"), None)


def rewrite_python(text: str) -> str:
    """Brand tutorial descriptions and route client window titles through ``apname``.

    Only string literals in a ``Tutorial`` description and in assignments to
    ``base_title`` or ``title``, or calls such as ``root.title(...)``, change;
    ``bind_apname`` defines the name. Needs the Python 3.12+ tokenizer, which
    splits f-strings into their literal parts.
    """
    if not re.search(r"Archipelago|\bAP\b", text) or not re.search(r"Tutorial|title", text):
        return text
    if re.search(r"\r(?!\n)", text):
        return text
    try:
        tree = ast.parse(text)
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (SyntaxError, ValueError, tokenize.TokenError):
        return text
    lines = io.StringIO(text).readlines()
    starts = [0, *accumulate(map(len, lines))]

    def at(row: int, col: int) -> int:
        return starts[row - 1] + col

    def at_bytes(row: int, col: int) -> int:
        return starts[row - 1] + len(lines[row - 1].encode()[:col].decode())

    literals, depth = [], 0
    for token in tokens:
        if token.type == tokenize.FSTRING_START:
            depth += 1
        elif token.type == tokenize.FSTRING_END:
            depth -= 1
        elif (token.type, depth) in ((tokenize.STRING, 0), (tokenize.FSTRING_MIDDLE, 1)):
            literals.append((at(*token.start), at(*token.end), token.type == tokenize.FSTRING_MIDDLE))

    edits: dict[tuple[int, int], str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _name(node.func) == "Tutorial":
            value, target = _description(node), None
        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Attribute) or node.func.attr not in TITLE_CALLS or len(node.args) != 1:
                continue
            value, target = node.args[0], "title"
        elif isinstance(node, (ast.Assign, ast.AnnAssign)) or (
                isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            value, target = node.value, _name(targets[0]) if len(targets) == 1 else None
            if target not in TITLE_NAMES:
                continue
        else:
            continue
        if value is None:
            continue
        start = at_bytes(value.lineno, value.col_offset)
        end = at_bytes(value.end_lineno, value.end_col_offset)
        parts = [part for part in literals if start <= part[0] and part[1] <= end]
        if target is None:
            word = None
        elif any("Archipelago" in text[a:b] for a, b, _ in parts):
            word = re.compile("Archipelago")
        elif target == "base_title" and not any(_name(part) == "apname" for part in ast.walk(value)):
            word = AP_TOKEN
        else:
            continue
        for a, b, fstring in parts:
            new = _title_literal(text[a:b], fstring, word) if word else _tutorial_literal(text[a:b])
            if new != text[a:b]:
                edits.setdefault((a, b), new)

    branded = text
    for (a, b), new in sorted(edits.items(), reverse=True):
        branded = branded[:a] + new + branded[b:]
    try:
        ast.parse(branded)
    except (SyntaxError, ValueError):
        # an escape such as \N{...} that does not survive becoming an f-string
        return text
    return branded


def _unbound_reads(text: str) -> set[str]:
    """Names some scope reads as globals that the module itself never binds."""
    top = symtable.symtable(text, "<world>", "exec")
    reads, tables = set(), [top]
    for table in tables:
        tables += table.get_children()
        # a class body reads the global until its own assignment: ``name = name``
        reads |= {
            symbol.get_name() for symbol in table.get_symbols()
            if symbol.is_referenced() and (
                table is top or symbol.is_global() or table.get_type() == "class" and symbol.is_local())
        }
    bound = {symbol.get_name() for symbol in top.get_symbols() if symbol.is_assigned() or symbol.is_imported()}
    return reads - bound - set(dir(builtins))


def _logical_start(text: str, row: int) -> int:
    """First line of the logical line that holds line ``row``, both 1-based."""
    start, fresh = row, True
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type in (tokenize.NL, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT):
                continue
            if fresh:
                if token.start[0] > row:
                    break
                start = token.start[0]
            fresh = token.type == tokenize.NEWLINE
    except (tokenize.TokenError, SyntaxError):
        return row
    return start


def bind_apname(text: str) -> str:
    """Define ``apname`` in a module that reads it as a global it never binds.

    The block goes in front of the first top-level class or function, or of
    the first statement reading the name when that comes earlier.
    """
    if "apname" not in text or re.search(r"\r(?!\n)", text):
        return text
    try:
        tree = ast.parse(text)
        if "apname" not in _unbound_reads(text):
            return text
    except (SyntaxError, ValueError):
        return text
    for stmt in tree.body:
        if isinstance(stmt, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) or any(
                isinstance(node, ast.Name) and node.id == "apname" for node in ast.walk(stmt)):
            break
    first = min([stmt.lineno, *(d.lineno for d in getattr(stmt, "decorator_list", ()))])
    row = _logical_start(text, first) - 1
    lines = io.StringIO(text).readlines()
    eol = "\r\n" if "\r\n" in text else "\n"
    bound = "".join(lines[:row]) + APNAME_BLOCK.replace("\n", eol) + eol + "".join(lines[row:])
    try:
        ast.parse(bound)
    except SyntaxError as error:
        raise RuntimeError(f"no place for the apname block near line {first}") from error
    return bound


def unbind_apname(data: bytes) -> bytes:
    """Drop the apname block from a module, when ``bind_apname`` would put it back as it is."""
    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    bare, found = BOUND.subn(b"", data[len(bom):], count=1)
    try:
        if found and bind_apname(bare.decode()).encode() == data[len(bom):]:
            return bom + bare
    except (UnicodeDecodeError, RuntimeError):
        pass
    return data


def lift_apname(data: bytes) -> bytes:
    """Move the apname block up when a merge left it below where ``bind_apname`` puts it."""
    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    found = BOUND.search(data, len(bom))
    if not found:
        return data
    try:
        bound = bind_apname((data[len(bom):found.start()] + data[found.end():]).decode()).encode()
    except (UnicodeDecodeError, RuntimeError):
        return data
    again = BOUND.search(bound)
    return bom + bound if again and again.start() < found.start() - len(bom) else data


def star_exports(rel: str, files: dict[str, Path], star: ast.ImportFrom) -> set[str]:
    """Public names a relative star import in module ``rel`` binds, when its module is among ``files``."""
    parents = PurePosixPath(rel).parents
    if not 0 < star.level <= len(parents):
        return set()
    module = parents[star.level - 1].joinpath(*(star.module or "").split("."))
    for path in (f"{module}.py", (module / "__init__.py").as_posix()):
        try:
            top = symtable.symtable(files[path].read_bytes().decode("utf-8-sig"), "<world>", "exec")
        except (KeyError, OSError, UnicodeDecodeError, SyntaxError, ValueError):
            continue
        names = {symbol.get_name() for symbol in top.get_symbols() if symbol.is_assigned() or symbol.is_imported()}
        return set() if "__all__" in names else {name for name in names if not name.startswith("_")}
    return set()


def _imports(tree: ast.Module) -> dict[str, ast.stmt]:
    """Map each name a module-level import binds to a statement importing that name alone."""
    found: dict[str, ast.stmt] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module != "__future__":
            for alias in stmt.names:
                if alias.name != "*":
                    found[alias.asname or alias.name] = ast.ImportFrom(stmt.module, [alias], stmt.level)
        elif isinstance(stmt, ast.Import):
            for alias in stmt.names:
                found[alias.asname or alias.name.split(".")[0]] = ast.Import([alias])
    return found


def restore_imports(merged: str, ours: str, exported=lambda star: set()) -> tuple[str, list[str]]:
    """Import again what ``merged`` still reads but, unlike ``ours``, no longer imports.

    Upstream dropping an import merges cleanly even when code that only
    MultiworldGG's copy carries still uses the name. ``exported`` gives the
    names a star import of the merged module binds, where that is known.

    Returns:
        The module, and the names imported again.
    """
    if re.search(r"\r(?!\n)", merged):
        return merged, []
    try:
        tree = ast.parse(merged)
        reads = _unbound_reads(merged)
        had = _imports(ast.parse(ours))
    except (SyntaxError, ValueError):
        return merged, []
    stars = [stmt for stmt in tree.body if isinstance(stmt, ast.ImportFrom) and stmt.names[0].name == "*"]
    for star in stars:
        reads -= exported(star)
    # a star import of the same module still provides a public name
    same = {(star.module, star.level) for star in stars}
    lost = {
        name: stmt for name, stmt in had.items() if name in reads and not (
            isinstance(stmt, ast.ImportFrom) and not stmt.names[0].asname and not name.startswith("_")
            and (stmt.module, stmt.level) in same)
    }
    if not lost:
        return merged, []
    # below the leading imports, else above the first statement
    row, body = 0, list(tree.body)
    if ast.get_docstring(tree, clean=False) is not None:
        row = body.pop(0).end_lineno
    for stmt in body:
        if not isinstance(stmt, (ast.Import, ast.ImportFrom)):
            if stmt.lineno <= row:
                row = _logical_start(merged, stmt.lineno) - 1
            break
        row = stmt.end_lineno
    if not row:
        first = min([body[0].lineno, *(d.lineno for d in getattr(body[0], "decorator_list", ()))])
        row = _logical_start(merged, first) - 1
    lines = io.StringIO(merged).readlines()
    eol = "\r\n" if "\r\n" in merged else "\n"
    if row and not lines[row - 1].endswith("\n"):
        lines[row - 1] += eol
    added = [ast.unparse(lost[name]) + eol for name in sorted(lost)]
    restored = "".join(lines[:row] + added + lines[row:])
    try:
        # compiling also rejects a __future__ import that is no longer first
        compile(restored, "<world>", "exec", dont_inherit=True)
    except (SyntaxError, ValueError):
        return merged, []
    return restored, sorted(lost)


_REPO =r"github\.com/ArchipelagoMW/Archipelago(?=/(?:releases(?:/latest)?/?(?![\w/])|blob/main/))"
_WORD = r"(?<![\w/\\.#@-])Archipelago"
# rooms, seeds and trackers exist on the site they were made on only
_ROOM = r"(?i:room|seed|tracker|generic_tracker|sphere_tracker|dl_patch|slot_file|hosted)/"
AP_REPO = re.compile(_REPO, re.I)
LINK = re.compile(r"\[([^\]\[]*)\]\((<?[^)\s]*)\)")
OWN_TARGET = re.compile(
    rf"<?(?:https?://)?(?:www\.)?(?:{_REPO}|archipelago\.gg(?!/discord|/{_ROOM}))|/|\.\./", re.I)
GUIDE_LINK = re.compile(r"\]\((?:\./)?(setup_[a-z]{2})\.md(#[^)\s]*)?\)")
LINK_WORD = re.compile(_WORD + r"(?![\w/\\-]|\.\w)")
PROSE_WORD = re.compile(
    _WORD + r"(?= (?i:install|installation|folder|directory|website|multiworld|launcher)\b)"
    r"(?! (?i:multiworld randomizer)\b)"
)
SHIELDED = re.compile(r'https?://\S+|"[^"\n]*"|\*\*[^*\n]*\*\*|\[[^\]\n]*\]\(')
SITE_LINK = re.compile(rf"\]\(https?://(?:www\.)?archipelago\.gg(/(?!discord\b|{_ROOM})[^)\s]+)\)")
SITE_HOST = re.compile(
    rf"(?<=\[)((?:https?://)?(?:www\.)?)archipelago\.gg\b(?!/discord|/{_ROOM})"
    r"|(?<![\w/\[.-])((?:https?://)?(?:www\.)?)archipelago\.gg\b(?!/[\w#?])", re.I,
)
PROGRAM = re.compile(
    r"\bArchipelago(?=(?:Launcher|Generate|Server|Host|Biz[Hh]awkClient)(?:\.exe)?\b)|(?<=Setup\.)Archipelago\b"
)
URL = re.compile(r"https?://(?:[^\s<>()|\]`*]|\([^\s<>()]*\))+")
PROGRAM_DATA = re.compile(r"(C:[/\\])ProgramData([/\\])Archipelago(?![\w.-])", re.I)
INSTALL_DIR = re.compile(
    r"(?<![\w.-])(?<!ProgramData[/\\])Archipelago(?=[/\\](?i:output|players?|host\.yaml|logs|data)\b)"
)
APWORLD_LINE = re.compile(r"\bap[ -]?worlds?\b|custom_worlds?", re.I)
# a link crediting Archipelago's people stays theirs; SOH stands in for it meanwhile
CREDIT = re.compile(r"\[[^][\n]*\bArchipelago (?i:team|community|developers?|devs)\b[^][\n]*\]\([^)\s]*\)")
FENCE = re.compile(r"[ \t>]*(`{3,}|~{3,})(.*)", re.S)
MAX_LINE = 4000
# NUL stands in for a renamed brand word until the articles in front are fixed
ARTICLE_EN = re.compile(r"\b([Aa])n(?= \[?\0)")
ARTICLE_FR = re.compile(r"\b([DdLl])['\u2019](?=\[?\0)")


DISCORD_URL = "https://discord.multiworld.gg"
_DISCORD_LINK = "[MultiworldGG Discord](\0)"
_INVITE = (r"(?:(?:discord\.gg/|discord(?:app)?\.com/invite/)(?:8Z65BR2|archipelago)"
           r"|archipelago\.gg/discord)")
# A third ID is a permalink to a particular message, not a channel invitation.
_CHANNEL_URL = r"discord(?:app)?\.com/channels/731205301247803413/\d+"
_DISCORD_URL = (rf"(?<![\w./=-])(?:https?://)?(?:www\.)?(?:{_INVITE}|{_CHANNEL_URL})"
                r"/?(?![\w/-])(?:[?#][\w=&%-]+)?")
DISCORD_TARGET = re.compile(
    rf"\[([^\[\]\n]*)\]\(<?({_DISCORD_URL})>?\)|{_DISCORD_URL}", re.I)
DISCORD_REFERENCE = re.compile(
    rf"^\[(?P<name>(?:Archipelago|AP) [^\[\]\n]*Discord(?: server)?)\]:[ \t]+<?{_DISCORD_URL}", re.I | re.M)

# During cleanup NUL marks an invite URL and SOH a link to a specific AP channel.
_SERVER = r"(?:\[[^\[\]\n]*\]\(\x00\)|<?\x00>?)"
_KIND = r"(?:forum\s+)?(?:channels?|threads?)\b"
# Multi-word names need quotes or title case so we don't eat the preceding prose.
_NAME = r"(?:`[^`\n]+`|(?-i:[A-Z]\w*(?: (?:of |& )?[A-Z0-9]\w*){1,4})|[\w-]+)"
_CHANNEL = (rf"(?:(?:\x01|<#\d+>|[`*]*#[\w-]+[`*]*)(?:\s+{_KIND})?"
            rf"|{_NAME}\s+{_KIND})")
_DIRECTIONS = (rf"{_CHANNEL}(?:\s+(?:under|in)\s+the\s+{_CHANNEL})?"
               rf"(?:\s+(?:to [^.!?;\n\[\]]{{1,100}}, )?(?:or|and) (?:(?:visit|check) )?(?:the )?{_CHANNEL})?")
CHANNEL_BEFORE = re.compile(
    rf"(?<!\S)(?:the\s+)?{_DIRECTIONS}\s+(?:in|on|of|found)\s+(?=(?:the\s+)?(?:{_SERVER}|\x01))", re.I)
CHANNEL_AFTER = re.compile(
    rf"({_SERVER})(?:"
    rf",?\s+(?:(?:and\s+)?(?:visit|check|ask in|post in|head to|go to)|by going to|"
    rf"in(?: its post in)?|on|under|especially|specifically)\s+(?:the\s+)?{_DIRECTIONS}"
    rf"|\s+\((?:in\s+(?:the\s+)?(?:corresponding discussion of )?)?{_DIRECTIONS}\s*\)"
    rf"|(?:['\u2019]s)?\s+{_CHANNEL})", re.I)
CHANNEL_LISTING = re.compile(
    rf"\bIn the (?:offici?al )?({_SERVER}),?\s+there is (?:a|the) \x01", re.I)
SERVER_NAME = re.compile(
    r"\[[^\[\]\n]*\]|(\bthe\s+)(?:AP|Archipelago) (?:Official )?Discord(?: server)?\b"
    r"(?:[ \t]+(?:\(\x00\)|<?\x00>?))?", re.I)

# Only drop complete directions. A redirect cannot move a bot, a post or a pinned FAQ.
_BOT_COMMAND = r"&[a-zA-Z][\w-]*\b(?![;=])"
BOT_COMMAND = re.compile(rf"(?<![\w=]){_BOT_COMMAND}")
_SENTENCE_START = r"(?:^|(?<=[.!?] ))[ \t]*"
BOT_DIRECTION = re.compile(
    rf"{_SENTENCE_START}(?:See|Use|Type|Run|Send)\s+`?{_BOT_COMMAND}`?\s+(?:in|on)\s+(?:the\s+)?"
    rf"(?:{_SERVER}|\[[^\[\]\n]*\]\({re.escape(DISCORD_URL)}\))"
    rf"(?:\s+for\s+(?:(?:full|more)\s+)?(?:information|details|help))?\.(?=\s|$)[ \t]*", re.I | re.M)
POST_DIRECTION = re.compile(
    rf"{_SENTENCE_START}You can find it on the {_SERVER}, in its post in the {_CHANNEL}\.(?=\s|$)[ \t]*", re.I | re.M)


def rewrite_discord(text: str, references: list[str]) -> str:
    """Redirect server invitations and drop directions to channels that don't carry over."""
    if "discord" not in text.lower():
        return text
    # A comparison of the two servers' rules would become misleading.
    if DISCORD_URL in text and "server rules" in text.lower():
        return text
    original = text
    for name in references:
        text = text.replace(f"[{name}]", "[MultiworldGG Discord]")

    def target(match: re.Match[str]) -> str:
        label, url = match.groups()
        if label is None:
            return "\0"
        if DISCORD_TARGET.fullmatch(label):
            return "[\0](\0)"
        if "#" in label or re.search(r"\b(channel|thread)\b", label, re.I):
            return "\x01"
        if "/channels/" in url.lower():
            # Named resources such as [Universal Tracker] still live at their original URL.
            if re.search(r"\bdiscord\b|^here$|^`", label, re.I):
                return "\x01"
            return match[0]
        label = re.sub(r"\b(?:Archipelago|AP)\b", "\0", label, flags=re.I)
        label = ARTICLE_FR.sub(r"\1e ", label).replace("\0", "MultiworldGG")
        return f"[{label}](\0)"

    text = DISCORD_TARGET.sub(target, text)
    if not re.search(r"discord(?:app)?\.com/channels/|\bthanks\b", text, re.I):
        text = SERVER_NAME.sub(lambda m: m[1] + _DISCORD_LINK if m[1] else m[0], text)
    text = CHANNEL_BEFORE.sub("", text)
    text = BOT_DIRECTION.sub("", text)
    if "\0" not in text and "\x01" not in text:
        return text
    if BOT_COMMAND.search(text):
        # Leave unfamiliar instructions at their original destination for review.
        return original
    text = POST_DIRECTION.sub("", text)
    text = re.sub(r"Check the pinned FAQ and/or ask(?= for help in the \x01)", "Ask", text)
    text = re.sub(rf"Discord['\u2019]s\]\(\x00\)(?=\s+{_CHANNEL})", "Discord](\0)", text, flags=re.I)
    text = CHANNEL_AFTER.sub(r"\1", text)
    text = CHANNEL_LISTING.sub(r"Visit the \1", text)
    text = re.sub(r"(\x00\)) and pinging\b", r"\1 and ping", text)
    text = re.sub(r"(\x00\) pour demander de l'aide) dans le forum \*[\w-]+\*", r"\1", text)
    return text.replace("\x01", _DISCORD_LINK).replace("\0", DISCORD_URL)


def _rewrite_line(line: str, prose: bool) -> str:
    def link_text(match: re.Match[str]) -> str:
        text, target = match.groups()
        return f"[{LINK_WORD.sub(chr(0), text) if OWN_TARGET.match(target) else text}]({target})"

    credits = CREDIT.findall(line)
    line = LINK.sub(link_text, CREDIT.sub("\x01", line))
    apworld = APWORLD_LINE.search(line)
    if prose and not apworld:
        shielded = [match.span() for match in SHIELDED.finditer(line)]
        line = PROSE_WORD.sub(
            lambda match: match.group() if any(a <= match.start() < b for a, b in shielded) else "\0", line)
    line = AP_REPO.sub("github.com/MultiworldGG/MultiworldGG", line)
    line = SITE_HOST.sub(r"\1\2multiworld.gg", SITE_LINK.sub(r"](\1)", line))
    if not apworld:
        line = PROGRAM_DATA.sub(r"\1Program Files\2MultiworldGG", line)
    urls = [match.span() for match in URL.finditer(line)]
    line = PROGRAM.sub(
        lambda match: match.group() if any(a <= match.start() < b for a, b in urls) else "MultiworldGG", line)
    line = INSTALL_DIR.sub("MultiworldGG", line)
    line = ARTICLE_FR.sub(r"\1e ", ARTICLE_EN.sub(r"\1", line)).replace("\0", "MultiworldGG")
    for credit in credits:
        line = line.replace("\x01", credit, 1)
    return line


def rewrite_markdown(text: str, prose: bool = False) -> str:
    """Point a world's docs at MultiworldGG's site, Discord, repo, programs and folders.

    Prose mentions are renamed only in guides that link the Archipelago
    release page, the ones written for the stock install, or when ``prose``
    says another revision of the guide does.
    """
    if "\0" in text or "\x01" in text:
        return text
    prose = prose or bool(AP_REPO.search(text))
    references = DISCORD_REFERENCE.findall(text)
    out, fence, depth = [], "", 0
    # Channel directions can wrap across lines, but never across a blank line or code fence.
    paragraph = []
    for line in text.splitlines(keepends=True):
        mark = FENCE.match(line)
        if fence and re.match(r"[ \t>]*", line)[0].count(">") < depth:
            # a fence opened in a block quote ends with the quote
            fence = ""
        if fence:
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
                fence = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            fence, depth = mark[1], line[:mark.start(1)].count(">")
        elif line.strip() and len(line) <= MAX_LINE:
            paragraph.append(_rewrite_line(line, prose))
            continue
        if paragraph:
            out.append(rewrite_discord("".join(paragraph), references))
            paragraph.clear()
        out.append(line)
    if paragraph:
        out.append(rewrite_discord("".join(paragraph), references))
    return "".join(out)


def link_guides(text: str, game: str) -> str:
    """Link setup guides by their site path; the site does not serve a page's sibling files."""
    path = urllib.parse.quote(game, safe="&:!',")
    return GUIDE_LINK.sub(lambda m: f"](/tutorial/{path}/{m[1]}{m[2] or ''})", text)


def prose_docs(root: Path) -> set[str]:
    """Guides under ``root`` that link the Archipelago release page."""
    found = set()
    for rel, path in list_files(root).items():
        if rel.startswith("docs/") and rel.endswith(".md"):
            try:
                if AP_REPO.search(path.read_text(encoding="utf-8")):
                    found.add(rel)
            except (OSError, UnicodeDecodeError):
                pass
    return found


def swap_orjson(root: Path) -> set[str]:
    """Point the world's code and requirements at meteorjson; returns the files changed."""
    changed = set()
    for rel, path in list_files(root).items():
        if rel.endswith(".py"):
            pattern, new = ORJSON, b"meteorjson"
        elif PurePosixPath(rel).name == "requirements.txt":
            pattern, new = ORJSON_PIN, METEORJSON_PIN
        else:
            continue
        data = path.read_bytes()
        swapped = pattern.sub(new, data)
        if swapped != data:
            path.write_bytes(swapped)
            changed.add(rel)
    return changed


def brand_tree(root: Path, vendored: list[str], bind: bool = False, prose: frozenset[str] = frozenset(),
               notes: list[str] | None = None) -> set[str]:
    """Apply the text conventions under ``root``; returns the files changed.

    ``bind`` also defines ``apname`` where it is used. Exported trees go
    without, so a block that moves with upstream's layout never reaches a merge.
    ``prose`` names the guides whose prose is renamed whatever they link, so a
    guide keeps its treatment when upstream edits its release link.
    """
    files = list_files(root)
    docs = [rel for rel in files if rel.startswith("docs/") and rel.endswith(".md")]
    if any(re.search(r"mwgg|multiworldgg", PurePosixPath(rel).name, re.I) for rel in docs):
        docs = []
    pages = [rel for rel in docs if re.fullmatch(r"docs/en_[^/]+", rel) and rel != "docs/en_Setup.md"]
    changed = swap_orjson(root)
    game = manifest_value(root, "game")
    for rel, path in files.items():
        if any(rel.startswith(f"{folder}/") for folder in vendored):
            continue
        if rel.endswith(".py"):
            rewrites = [rewrite_python, bind_apname] if bind else [rewrite_python]
        elif rel in docs:
            markdown = partial(rewrite_markdown, prose=rel in prose)
            rewrites = [markdown, add_options_section] if [rel] == pages else [markdown]
            if rel in pages and game:
                rewrites.append(partial(link_guides, game=game))
        else:
            continue
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        bom = "\ufeff" if text.startswith("\ufeff") else ""
        text = text[len(bom):]
        for rewrite in rewrites:
            text = rewrite(text)
        if notes is not None and rel in docs and "discord" in text.lower() and BOT_COMMAND.search(text):
            notes.append(f"{code(rel)}: review possible Discord bot instructions before merging")
        if (bom + text).encode("utf-8") != data:
            path.write_bytes((bom + text).encode("utf-8"))
            changed.add(rel)
    return changed


def rewrite_tree(root: Path, pin: Pin) -> None:
    """Give an exported world folder MultiworldGG's manifest and info page name."""
    game = world_game(root)
    manifest = root / "archipelago.json"
    seed = json.dumps({key: value for key, value in (("game", game), ("world_version", pin.version)) if value})
    if not pin.core:
        try:
            manifest.write_bytes(rewrite_manifest(manifest.read_bytes(), pin.version, game))
        except (OSError, UnicodeDecodeError, ValueError, AttributeError):
            # upstream ships none, or one that does not parse
            if pin.version:
                manifest.write_bytes(rewrite_manifest(seed.encode(), pin.version, game))
    game = game or manifest_value(root, "game")
    if game:
        rename_info_page(root, game)
    # the site reads guides as UTF-8; a merge would take any other encoding for a binary file
    for rel, path in list_files(root).items():
        if rel.startswith("docs/") and rel.endswith(".md"):
            data = path.read_bytes()
            if b"\0" not in data and not is_text(data):
                path.write_bytes(data.decode("cp1252", errors="replace").encode())


# --- three-way merge -------------------------------------------------------

def is_text(data: bytes) -> bool:
    if b"\0" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def match_eol(data: bytes, like: bytes) -> bytes:
    """Convert ``data`` to the line-ending style ``like`` uses."""
    crlf = like.count(b"\r\n")
    if crlf and crlf * 2 >= like.count(b"\n"):
        return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return data.replace(b"\r\n", b"\n")


def same_content(a: bytes, b: bytes) -> bool:
    return a == b or (is_text(a) and is_text(b) and a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n"))


def merge_manifest(base: bytes, theirs: bytes, ours: bytes) -> tuple[bytes, list[str]]:
    """Key-wise merge: upstream's changed keys win, MultiworldGG's additions stay.

    Returns:
        The merged manifest, and the keys both sides had changed.
    """
    b, t, o = (json.loads(x.decode("utf-8-sig")) for x in (base, theirs, ours))
    merged, clashes = dict(o), []
    for key in [*t, *(key for key in b if key not in t)]:
        # a seeded manifest lacks the game when the world's own is not a literal
        if b.get(key) == t.get(key) or (key == "game" and key not in t):
            continue
        # world_version follows the pin, whatever the directory said before
        if key != "world_version" and o.get(key) not in (b.get(key), t.get(key)):
            clashes.append(key)
        if key in t:
            merged[key] = t[key]
        else:
            merged.pop(key, None)
    return (ours if merged == o else dump_like(merged, ours)), clashes


def merge_text(base: bytes, theirs: bytes, ours: bytes, work: Path) -> tuple[bytes, int]:
    """Merge with ``git merge-file``; conflicting hunks resolve to upstream."""
    base, theirs = match_eol(base, ours), match_eol(theirs, ours)
    paths = [work / f"merge.{n}" for n in ("ours", "base", "theirs")]
    for path, data in zip(paths, (ours, base, theirs)):
        path.write_bytes(data)
    args = ["git", "merge-file", "-p", *map(str, paths)]
    proc = subprocess.run(args, capture_output=True)
    if proc.returncode == 0:
        return proc.stdout, 0
    if proc.returncode < 0 or proc.returncode > 127:
        raise RuntimeError(f"git merge-file failed: {proc.stderr.decode(errors='replace')}")
    resolved = subprocess.run([*args[:3], "--theirs", *args[3:]], capture_output=True)
    return resolved.stdout, proc.returncode


def merge_trees(base: Path, theirs: Path, ours: Path, work: Path,
                vendored: list[str] | tuple[str, ...] = ()) -> tuple[set[str], list[str]]:
    """Apply the base-to-theirs change onto ``ours``, a scratch copy of the world.

    A failure while the merged files are written leaves the copy half merged.
    Outside the ``vendored`` folders, Python files are compared and merged
    without the block ``bind_apname`` adds unless upstream carries it too, so
    the caller binds ``apname`` again afterwards.

    Returns:
        The files written or removed, and notes for anything a reviewer
        should look at.
    """
    b_files, t_files, o_files = list_files(base), list_files(theirs), list_files(ours)
    plan: dict[str, bytes | None] = {}
    notes, absent = [], []
    unbranded = tuple(f"{folder}/" for folder in vendored)
    # modules a relative star import may read: upstream's, and those only this copy has
    known = {**{rel: o_files[rel] for rel in o_files.keys() - b_files.keys()}, **t_files}
    for rel in sorted(b_files.keys() | t_files.keys()):
        b = b_files[rel].read_bytes() if rel in b_files else None
        t = t_files[rel].read_bytes() if rel in t_files else None
        o = o_files[rel].read_bytes() if rel in o_files else None
        if o is not None and rel.endswith(".py") and not rel.startswith(unbranded) and not any(
                side is not None and BOUND.search(side) for side in (b, t)):
            o = unbind_apname(o)
        if t == b or o == t:
            continue
        if o is not None and b is not None and same_content(o, b):
            result = t if t is None or not is_text(t) else match_eol(t, o)
        elif t is None:
            notes.append(f"{code(rel)}: removed upstream but edited here, kept")
            continue
        elif o is None and b is not None:
            absent.append(rel)
            continue
        elif o is None:
            result = t
        elif rel == "archipelago.json":
            try:
                result, clashes = merge_manifest(b or b"{}", t, o)
            except (UnicodeDecodeError, ValueError, AttributeError, TypeError):
                notes.append(f"{code(rel)}: not valid JSON on one side, kept")
                continue
            if clashes:
                notes.append(f"{code(rel)}: {', '.join(map(code, clashes))} changed on both sides, took upstream")
        elif is_text(o) and is_text(t) and (b is None or is_text(b)):
            result, conflicts = merge_text(b or b"", t, o, work)
            if conflicts and rel.endswith(DATA_FILES):
                result = match_eol(t, o)
                notes.append(f"{code(rel)}: data changed on both sides, took upstream's file")
            elif conflicts:
                notes.append(f"{code(rel)}: {conflicts} conflicting hunk(s) resolved to upstream")
            if rel.endswith(".py"):
                if not rel.startswith(unbranded):
                    result = lift_apname(result)
                bom = codecs.BOM_UTF8 if result.startswith(codecs.BOM_UTF8) else b""
                text, names = restore_imports(
                    result[len(bom):].decode(), o.decode("utf-8-sig"), partial(star_exports, rel, known))
                if names:
                    result = bom + text.encode()
                    notes.append(f"{code(rel)}: kept the import of {', '.join(map(code, names))}, "
                                 "dropped upstream but still used here")
        else:
            result = t
            notes.append(f"{code(rel)}: binary changed on both sides, took upstream")
        if result != o:
            plan[rel] = result
    # removals first: upstream may have turned a folder into a file or back
    for rel in sorted(plan, key=lambda rel: plan[rel] is not None):
        target, result = ours / rel, plan[rel]
        if result is None:
            target.unlink()
            for parent in target.parents:
                if parent == ours or any(parent.iterdir()):
                    break
                parent.rmdir()
            continue
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(result)
        except OSError as error:
            raise RuntimeError(f"cannot write {rel!r}: {error.strerror}") from error
    if absent:
        shown = ", ".join(map(code, absent[:5])) + (", ..." if len(absent) > 5 else "")
        notes.append(f"{len(absent)} file(s) changed upstream but absent here, left out: {shown}")
    return set(plan), notes


# --- driver ----------------------------------------------------------------

def drop_nameless(manifest: Path) -> bool:
    """Remove a manifest that names no game; the apworld build refuses one."""
    try:
        named = "game" in json.loads(manifest.read_bytes().decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError, ValueError, TypeError):
        return False
    if not named:
        manifest.unlink()
    return not named


def swap(staged: Path, ours: Path, aside: Path) -> None:
    """Put ``staged`` where ``ours`` is; a failure leaves ``ours`` as it was."""
    kept = ours.is_dir()
    if kept:
        try:
            os.replace(ours, aside)
        except OSError as error:
            if error.errno != errno.EXDEV:
                raise
            shutil.copytree(ours, aside, symlinks=True)
    try:
        if ours.is_dir():
            shutil.rmtree(ours)
        shutil.move(staged, ours)
    except BaseException:
        shutil.rmtree(ours, ignore_errors=True)
        if kept:
            shutil.copytree(aside, ours, symlinks=True, dirs_exist_ok=True)
        raise


class Syncer:
    def __init__(self, target: Path, upstream: Upstream, adopt: bool = False):
        self.target = target
        self.upstream = upstream
        self.adopt = adopt
        try:
            self.global_ignore = (target / GLOBAL_IGNORE).read_text(encoding="utf-8").splitlines()
        except OSError:
            self.global_ignore = []

    def export(self, pin: Pin, name: str, dest: Path) -> list[str]:
        """Write the world at ``pin`` to ``dest``, pruned and with MultiworldGG's manifest.

        Returns:
            Folders filled from nested gitlinks, relative to ``dest``.
        """
        vendored = self.upstream.export(pin, name, dest)
        # a release asset is already the built world; core worlds are carried whole
        if not pin.asset and not pin.core:
            prune_tree(dest, self.global_ignore)
        for rel, path in list_files(dest).items():
            if path.stat().st_size > MAX_FILE_BYTES:
                raise RuntimeError(f"{rel!r} is larger than {MAX_FILE_BYTES >> 20} MiB")
            with path.open("rb") as file:
                if file.read(len(LFS_POINTER)) == LFS_POINTER:
                    raise RuntimeError(f"{rel!r} is a Git LFS pointer, not the file itself")
        rewrite_tree(dest, pin)
        return vendored

    def sync(self, name: str, pin: Pin, old: Pin | None, work: Path) -> Result:
        """Bring ``worlds/<name>`` to ``pin``; the directory changes only once the merge is whole."""
        ours = self.target / "worlds" / name
        if old == pin:
            return Result(name, "current")
        here = normal_version(manifest_value(ours, "world_version") or "")
        if here and here == normal_version(pin.version) and (old is None or here != normal_version(old.version)):
            return Result(name, "adopted", old.label() if old else "", pin.label(), notes=[
                f"already at {here} here, recorded without merging"])
        if old is None and ours.is_dir():
            if self.adopt:
                return Result(name, "adopted", new=pin.label())
            return Result(name, "skipped", new=pin.label(), notes=[
                "no baseline in the lock file; rerun with --adopt to record this pin as already synced"])
        staged = work / "ours"
        with time_limit(WORLD_SECONDS):
            result = self._stage(name, pin, old, ours, staged, work)
        if result.changed:
            swap(staged, ours, work / "previous")
        return result

    def _stage(self, name: str, pin: Pin, old: Pin | None, ours: Path, staged: Path, work: Path) -> Result:
        theirs = work / "theirs"
        vendored = self.export(pin, name, theirs)
        base = work / "base"
        fresh = old is None or not ours.is_dir()
        base_vendored = [] if fresh else self.export(old, name, base)
        notes = []
        if not (base / "archipelago.json").exists() and drop_nameless(theirs / "archipelago.json"):
            notes.append("`archipelago.json` left out: the game name could not be read from the world")
        if fresh:
            shutil.copytree(theirs, staged)
            brand_tree(staged, vendored, bind=True, notes=notes)
            if not list_files(staged):
                raise RuntimeError("the pinned world folder holds no files")
            return Result(name, "added", new=pin.label(), changed=len(list_files(staged)), notes=notes)
        # upstream's guides are renamed alike at both pins. MultiworldGG's copy keeps
        # the wording it has, except in a guide that gains its release link at this pin
        prose = frozenset(prose_docs(base))
        late = frozenset(prose_docs(theirs)) - prose
        brand_tree(base, base_vendored, prose=late)
        brand_tree(theirs, vendored, prose=prose)
        shutil.copytree(ours, staged, symlinks=True)
        early = brand_tree(staged, vendored, prose=late) if late else set()
        changed, merged = merge_trees(base, theirs, staged, work, vendored)
        changed |= early | brand_tree(staged, vendored, bind=True, notes=notes)
        return Result(name, "updated", old.label(), pin.label(), len(changed), notes + merged)


def write_summary(results: list[Result], path: Path) -> None:
    shown = [r for r in results if r.action != "current"]
    lines = ["| World | Action | From | To | Files |", "|---|---|---|---|---|"]
    lines += [f"| {r.name} | {r.action} | {r.old} | {r.new} | {r.changed or ''} |" for r in shown]
    for r in shown:
        if r.notes:
            lines += ["", f"**{r.name}**", *[f"- {note}" for note in r.notes]]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modules", type=Path, required=True, help="world-submodules checkout")
    parser.add_argument("--target", type=Path, required=True, help="checkout to materialize into")
    parser.add_argument("--only", nargs="*", default=[], help="world names to limit the run to")
    parser.add_argument("--summary", type=Path, help="write a markdown summary here")
    parser.add_argument("--cache", type=Path, help="keep upstream clones here between runs")
    parser.add_argument("--adopt", action="store_true",
                        help="record the pin of worlds that exist without a lock entry as already synced")
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        parser.error("Python 3.12 or newer is required")
    warnings.simplefilter("ignore", SyntaxWarning)

    pins = read_modules(args.modules)
    lock_file = args.target / LOCK_PATH
    lock = json.loads(lock_file.read_text(encoding="utf-8")) if lock_file.exists() else {}
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        syncer = Syncer(args.target, Upstream(args.cache or Path(tmp) / "upstream"), args.adopt)
        for name in sorted(pins):
            if args.only and name not in args.only:
                continue
            old = Pin(**lock[name]) if name in lock else None
            work = Path(tmp) / "work" / name
            work.mkdir(parents=True)
            try:
                result = syncer.sync(name, pins[name], old, work)
            except Exception as error:  # one broken upstream must not block the rest
                reason = str(error) or type(error).__name__
                # a code span: upstream names may hold mentions, links or closing keywords
                result = Result(name, "failed", new=pins[name].label(), notes=[code(reason)])
                print(f"::error::{name}: {plain(reason)}")
            else:
                if result.action == "skipped":
                    print(f"::warning::{name}: {result.notes[0]}")
                elif result.action != "current":
                    lock[name] = {k: v for k, v in asdict(pins[name]).items() if v}
            shutil.rmtree(work, ignore_errors=True)
            results.append(result)
            if result.action != "current":
                print(f"{name}: {result.action} {result.old} -> {result.new} ({result.changed} files)")

    if any(r.action in ("updated", "added", "adopted") for r in results):
        lock_file.write_text(json.dumps(dict(sorted(lock.items())), indent=1) + "\n", encoding="utf-8", newline="\n")
    if args.summary:
        write_summary(results, args.summary)
    return int(any(r.action == "failed" for r in results))


if __name__ == "__main__":
    sys.exit(main())
