#!/usr/bin/env python3
"""Generate the Updated Games section for a draft release."""

import argparse
import json
import subprocess
from pathlib import Path, PurePosixPath


REPO_ROOT = Path(__file__).resolve().parents[1]


def git_paths(*args: str) -> list[str]:
    output = subprocess.check_output(
        ["git", *args], cwd=REPO_ROOT, encoding="utf-8", errors="surrogateescape"
    )
    return [path for path in output.split("\0") if path]


def display_name(folder: str) -> str:
    metadata_path = REPO_ROOT / "worlds" / folder / "archipelago.json"
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return folder

    game = metadata.get("game") if isinstance(metadata, dict) else None
    return game if isinstance(game, str) and game else folder


def updated_games(base: str) -> list[str]:
    previous_worlds = set(git_paths("ls-tree", "-z", "-d", "--name-only", f"{base}:worlds"))
    current_worlds = set(git_paths("ls-tree", "-z", "-d", "--name-only", "HEAD:worlds"))
    changed_paths = git_paths("diff", "--name-only", "--no-renames", "-z", base, "HEAD", "--", "worlds/")
    changed_worlds = {parts[1] for path in changed_paths if len(parts := PurePosixPath(path).parts) >= 3}
    updated_worlds = changed_worlds & previous_worlds & current_worlds
    return sorted(map(display_name, sorted(updated_worlds)), key=str.casefold)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="previous published release ref")
    args = parser.parse_args()

    games = updated_games(args.base) if args.base else []
    print("## Updated Games")
    if games:
        print()
        for game in games:
            print(f"- {game}")


if __name__ == "__main__":
    main()
