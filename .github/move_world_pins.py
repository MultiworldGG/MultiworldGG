"""Move the pinned world submodules to the newest release the apworlds index lists.

Edits ``.gitmodules`` and the gitlinks in a ``world-submodules`` checkout and
stages both. A pin moves only within the repository it already names. Core
worlds arrive with the upstream merges and are left alone.

``.gitmodules`` keys read here, beyond those of ``sync_world_modules.py``:
    hold: any value keeps the pin where it is.
    branch: for a repository without release tags, the branch whose head the
        pin takes once the index lists a newer ``version``.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

from sync_world_modules import Pin, code, git, plain

# index versions are normalized; anything else would reach a commit message unchecked
VERSION = re.compile(r"[vV]?\d[\w.+!-]*")
ASSET = re.compile(r"https://github\.com/([^/]+/[^/]+)/releases/download/(.+)/([^/?#]+)", re.I)


@dataclass(frozen=True)
class Release:
    repo: str
    tag: str
    asset: str
    version: str
    created: str
    prerelease: bool

    @property
    def order(self) -> tuple[tuple[int, ...], str]:
        """Version first, so a backport is not an upgrade; a hotfix sharing its version goes by date."""
        return numbers(self.version), self.created


def numbers(version: str) -> tuple[int, ...]:
    match = re.match(r"[vV]?(\d+(?:\.\d+)*)", version)
    parts = [int(part) for part in match[1].split(".")] if match else []
    while parts and not parts[-1]:
        parts.pop()
    return tuple(parts)


def read_releases(file: Path) -> list[Release]:
    """The releases listed in a world's index file; none when the index lacks it."""
    try:
        versions = json.loads(file.read_bytes())["versions"]
    except FileNotFoundError:
        return []
    releases = []
    for entry in versions.values():
        match, version = ASSET.fullmatch(entry["download_url"]), str(entry["world_version"])
        if match and VERSION.fullmatch(version) and entry.get("created_at") and not entry.get("ignore"):
            repo, tag, asset = (urllib.parse.unquote(part).lstrip("-") for part in match.groups())
            releases.append(Release(
                repo, tag, asset, version, entry["created_at"], bool(entry.get("prerelease"))))
    return releases


def repository(url: str) -> str:
    return re.sub(r"^https://github\.com/|(\.git)?/?$", "", url, flags=re.I).lower()


def newest(entry: dict[str, str], releases: list[Release]) -> Release | None:
    """The release ``entry`` should move to, if any is newer than its pin.

    It must be both later and no lower in version: the index mislabels some old
    releases with high versions. Prereleases count only for a world pinned to one.
    """
    pinned = [r for r in releases if r.tag == entry.get("tag")]
    since = min((r.created for r in pinned), default="")
    current = numbers(entry.get("version", ""))
    return max((
        r for r in releases
        if r.tag != entry.get("tag") and r.created > since
        and (numbers(r.version) > current or pinned and numbers(r.version) == current)
        and (not r.prerelease or pinned and all(p.prerelease for p in pinned))
    ), key=lambda r: r.order, default=None)


def resolve(url: str, ref: str) -> str | None:
    """The commit ``ref`` names in the repository at ``url``."""
    refs = {}
    for line in git(Path.cwd(), "ls-remote", url, ref, f"{ref}^{{}}").decode().splitlines():
        sha, name = line.split("\t", 1)
        refs[name] = sha
    return refs.get(f"{ref}^{{}}", refs.get(ref))


def read_entries(modules: Path) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    for line in git(modules, "config", "-f", ".gitmodules", "--list").decode().splitlines():
        key, _, value = line.partition("=")
        match = re.fullmatch(r"submodule\.worlds/(.+)\.([a-z-]+)", key)
        if match:
            entries.setdefault(match[1], {})[match[2]] = value
    return entries


def move(modules: Path, name: str, entry: dict[str, str], release: Release) -> str | None:
    """Stage ``name`` at ``release``; returns why it could not, if so."""
    if "tag" in entry:
        if release.repo.lower() != repository(entry["url"]):
            return f"{release.version} was released from {release.repo}"
        values, ref = {"tag": release.tag, "version": release.version}, f"refs/tags/{release.tag}"
        if "asset" in entry:
            values["asset"] = release.asset
    else:
        values, ref = {"version": release.version}, f"refs/heads/{entry['branch']}"
    sha = resolve(entry["url"], ref)
    if sha is None:
        return f"{ref} is gone from {entry['url']}"
    for key, value in values.items():
        git(modules, "config", "-f", ".gitmodules", f"submodule.worlds/{name}.{key}", value)
    git(modules, "update-index", "--cacheinfo", f"160000,{sha},worlds/{name}")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modules", type=Path, required=True, help="world-submodules checkout")
    parser.add_argument("--index", type=Path, required=True, help="index folder of an apworlds checkout")
    parser.add_argument("--message", type=Path, help="write the commit message body here")
    parser.add_argument("--summary", type=Path, help="write a markdown summary here")
    args = parser.parse_args()

    moved, notes = [], []
    for name, entry in sorted(read_entries(args.modules).items()):
        if Pin(entry["url"], "").core or "hold" in entry or not entry.keys() & {"tag", "branch"}:
            continue
        release = newest(entry, read_releases(args.index / f"{name}.json"))
        if release is None:
            continue
        try:
            problem = move(args.modules, name, entry, release)
        except RuntimeError as error:  # one unreachable repository must not block the rest
            problem = str(error)
        if problem:
            notes.append(f"- {name}: {code(problem)}")
            print(f"::warning::{name}: {plain(problem)}")
        else:
            moved.append(f"{name}: {entry.get('version', 'unversioned')} to {release.version}")
            print(moved[-1])
    git(args.modules, "add", ".gitmodules")
    if args.message:
        args.message.write_text("\n".join(moved) + "\n", encoding="utf-8")
    if args.summary:
        lines = ["**Pins moved**", "", *(f"- {code(line)}" for line in moved)] if moved else ["No pin moved."]
        if notes:
            lines += ["", "**Newer releases that need a hand**", "", *notes]
        args.summary.write_text("\n".join(lines) + "\n\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
