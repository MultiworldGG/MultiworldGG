# Tests for .github/move_world_pins.py

import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

sys.path.insert(0, str(Path(__file__).parents[2] / ".github"))
try:
    import move_world_pins as pins
finally:
    sys.path.pop(0)

OLD, NEW = "1" * 40, "2" * 40


def release(tag: str, version: str, day: int, repo: str = "me/world", asset: str = "world.apworld", **flags) -> dict:
    return {"download_url": f"https://github.com/{repo}/releases/download/{tag}/{asset}",
            "world_version": version, "created_at": f"2026-01-{day:02}T00:00:00Z", **flags}


def listed(*entries: dict) -> list:
    with TemporaryDirectory() as tmp:
        file = Path(tmp) / "world.json"
        file.write_text(json.dumps({"versions": dict(enumerate(entries))}), encoding="utf-8")
        return pins.read_releases(file)


class TestNewest(unittest.TestCase):
    def newest(self, entry: dict, *entries: dict) -> str | None:
        found = pins.newest(entry, listed(*entries))
        return found and found.tag

    def test_order(self) -> None:
        pinned = {"tag": "v2.0", "version": "2.0"}
        base = release("v2.0", "2.0", 10)
        for name, other, expected in (
            ("newer version", release("v2.1", "2.1", 11), "v2.1"),
            ("ten is more than nine", release("v2.10", "2.10", 11), "v2.10"),
            ("hotfix named like a beta", release("v2.0b", "2.0b0", 11), "v2.0b"),
            ("backport", release("v1.9", "1.9", 12), None),
            ("tag with a slash", release("world/v2.1", "2.1", 11), "world/v2.1"),
            ("older", release("v1.0", "1.0", 1), None),
            ("older but mislabelled", release("v1.0", "100.0", 1), None),
            ("released together", release("v2.1", "2.1", 10), None),
            ("uploaded again", release("v2.0", "2.0.post2", 12), None),
            ("prerelease", release("v3", "3.0rc1", 12, prerelease=True), None),
            ("withdrawn", release("v3", "3.0", 12, ignore=True), None),
            ("odd version", release("v3", "3.0\n::error::", 12), None),
            ("undated", {**release("v3", "3.0", 12), "created_at": None}, None),
            ("not on GitHub", {**release("v3", "3.0", 12), "download_url": "https://example.org/w.apworld"}, None),
        ):
            with self.subTest(name):
                self.assertEqual(self.newest(pinned, base, other), expected)

    def test_prerelease_follows_a_pinned_prerelease(self) -> None:
        self.assertEqual(self.newest(
            {"tag": "b1", "version": "1.0b1"},
            release("b1", "1.0b1", 1, prerelease=True), release("b2", "1.0b2", 2, prerelease=True)), "b2")

    def test_pin_no_longer_a_prerelease(self) -> None:
        self.assertIsNone(self.newest(
            {"tag": "v1", "version": "1.0"}, release("v1", "1.0", 1, prerelease=True),
            release("v1", "1.0.post2", 1), release("v2-rc", "2.0rc1", 2, prerelease=True)))

    def test_pin_the_index_does_not_list(self) -> None:
        pinned = {"tag": "mine", "version": "2.0"}
        self.assertIsNone(self.newest(pinned, release("v2.0", "2.0.0", 9)))
        self.assertEqual(self.newest(pinned, release("v2.0.1", "2.0.1", 9)), "v2.0.1")
        self.assertEqual(listed(), [])


class TestMain(unittest.TestCase):
    MODULES = {
        "asset": {"url": "https://github.com/me/Asset.git", "tag": "v1", "version": "1.0", "asset": "old.apworld"},
        "core": {"url": "https://github.com/ArchipelagoMW/Archipelago.git", "branch": "main"},
        "gone": {"url": "https://github.com/me/gone.git", "tag": "v1", "version": "1.0"},
        "held": {"url": "https://github.com/me/held.git", "tag": "v1", "version": "1.0", "hold": "true"},
        "moved": {"url": "https://github.com/me/moved.git", "tag": "v1", "version": "1.0"},
        "untagged": {"url": "https://github.com/me/untagged", "branch": "main", "version": "1.0"},
    }

    def test_moves_only_what_it_can(self) -> None:
        def fake(url: str, ref: str) -> str | None:
            return None if "gone" in url else NEW

        with TemporaryDirectory() as tmp:
            modules, index = Path(tmp) / "modules", Path(tmp) / "index"
            modules.mkdir()
            index.mkdir()
            subprocess.run(["git", "init", "-q", str(modules)], check=True)
            for name, entry in self.MODULES.items():
                for key, value in {"path": f"worlds/{name}", **entry}.items():
                    pins.git(modules, "config", "-f", ".gitmodules", f"submodule.worlds/{name}.{key}", value)
                pins.git(modules, "update-index", "--add", "--cacheinfo", f"160000,{OLD},worlds/{name}")
                repo = "other/repo" if name in ("moved", "untagged") else f"me/{name}"
                (index / f"{name}.json").write_text(json.dumps({"versions": {
                    "v1": release("v1", "1.0", 1, repo), "v2": release("v2", "2.0", 2, repo, "new.apworld"),
                }}), encoding="utf-8")
            message, summary = Path(tmp) / "message", Path(tmp) / "summary"
            argv = ["move", "--modules", str(modules), "--index", str(index),
                    "--message", str(message), "--summary", str(summary)]
            with mock.patch.object(pins, "resolve", fake), mock.patch.object(sys, "argv", argv), \
                    redirect_stdout(StringIO()):
                self.assertEqual(pins.main(), 0)

            entries = pins.read_entries(modules)
            links = {line.split("/")[-1]: line.split()[1]
                     for line in pins.git(modules, "ls-files", "-s", "worlds").decode().splitlines()}
            self.assertEqual(links, {**dict.fromkeys(self.MODULES, OLD), "asset": NEW, "untagged": NEW})
            self.assertEqual(
                {key: entries["asset"][key] for key in ("tag", "version", "asset")},
                {"tag": "v2", "version": "2.0", "asset": "new.apworld"})
            self.assertEqual(entries["untagged"], {
                **self.MODULES["untagged"], "path": "worlds/untagged", "version": "2.0"})
            for name in ("core", "gone", "held", "moved"):
                self.assertEqual(entries[name], {**self.MODULES[name], "path": f"worlds/{name}"})
            self.assertEqual(message.read_text(encoding="utf-8"), "asset: 1.0 to 2.0\nuntagged: 1.0 to 2.0\n")
            text = summary.read_text(encoding="utf-8")
            self.assertIn("- gone: `refs/tags/v2 is gone from https://github.com/me/gone.git`", text)
            self.assertIn("- moved: `2.0 was released from other/repo`", text)


if __name__ == "__main__":
    unittest.main()
