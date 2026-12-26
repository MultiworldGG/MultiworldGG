# Tests for .github/sync_world_modules.py

import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import dedent
from unittest import mock
from zipfile import ZipFile

SCRIPT = Path(__file__).parents[2] / ".github" / "sync_world_modules.py"
spec = importlib.util.spec_from_file_location("sync_world_modules", SCRIPT)
sync = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = sync
spec.loader.exec_module(sync)


def write_tree(root: Path, files: dict[str, str | bytes]) -> Path:
    for rel, data in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode() if isinstance(data, str) else data)
    return root


def read_tree(root: Path) -> dict[str, bytes]:
    return {rel: path.read_bytes() for rel, path in sync.list_files(root).items()}


class TestRewritePython(unittest.TestCase):
    def test_tutorial_description(self) -> None:
        source = dedent('''\
            class Web(WebWorld):
                tutorials = [Tutorial(
                    "Archipelago Setup",
                    "A guide to setting up an Archipelago"
                    f" game {x} for Archipelago and AP.",
                    "English", "setup_en.md", "setup/en", ["Archipelago Team"],
                )]
                french = Tutorial("Guide", description="Un guide d'Archipelago", authors=["Archipelago"])
        ''')
        self.assertEqual(sync.rewrite_python(source), dedent('''\
            class Web(WebWorld):
                tutorials = [Tutorial(
                    "Archipelago Setup",
                    "A guide to setting up a MultiworldGG"
                    f" game {x} for MultiworldGG and MWGG.",
                    "English", "setup_en.md", "setup/en", ["Archipelago Team"],
                )]
                french = Tutorial("Guide", description="Un guide de MultiworldGG", authors=["Archipelago"])
        '''))

    def test_title_uses_apname(self) -> None:
        source = dedent('''\
            import Utils

            @decorated
            class Manager:
                base_title = "Archipelago {x} Client"

            def run(ui):
                ui.base_title += f" | Archipelago {{raw}} {version}"
                other.base_title = "Game AP Client"
        ''')
        branded = sync.rewrite_python(source)
        self.assertEqual(branded, dedent('''\
            import Utils

            @decorated
            class Manager:
                base_title = f"{apname} {{x}} Client"

            def run(ui):
                ui.base_title += f" | {apname} {{raw}} {version}"
                other.base_title = f"Game {apname} Client"
        '''))
        bound = sync.bind_apname(branded)
        self.assertEqual(bound, branded.replace("@decorated", sync.APNAME_BLOCK + "\n@decorated"))
        self.assertEqual(sync.bind_apname(bound), bound)

    def test_title_calls(self) -> None:
        self.assertEqual(
            sync.rewrite_python(
                'self.root.title(f"Archipelago G {version}")\nwindow.wm_title("G | Archipelago")\n'
                'label.text("Archipelago")\nx = "Archipelago x".title()\nplot.title("AP score")\n'),
            'self.root.title(f"{apname} G {version}")\nwindow.wm_title(f"G | {apname}")\n'
            'label.text("Archipelago")\nx = "Archipelago x".title()\nplot.title("AP score")\n')

    def test_apname_is_bound_once(self) -> None:
        for bound in (
            'from Utils import instance_name as apname\ntitle = f"{apname}"\n',
            'def f():\n    apname = "x"\n    return f"{apname}"\n',
            'def f(apname):\n    return apname\n',
            'text = "apname"\n',
        ):
            with self.subTest(source=bound):
                self.assertEqual(sync.bind_apname(bound), bound)
        self.assertEqual(
            sync.bind_apname('"""Doc."""\r\nimport x\r\ntitle = f"{apname}"\r\n'),
            '"""Doc."""\r\nimport x\r\n' + sync.APNAME_BLOCK.replace("\n", "\r\n") + '\r\ntitle = f"{apname}"\r\n',
        )

    def test_apname_is_bound_where_it_is_read(self) -> None:
        for unbound in (
            'def f():\n    apname = "x"\n\n\nclass Manager:\n    base_title = f"{apname} Client"\n',
            'def f(apname):\n    return apname\n\n\ndef g():\n    return f"{apname}"\n',
            'x = (1,\n     2); title = f"{apname}"\n',
            '@(\n    decorated\n)\nclass Manager:\n    title = f"{apname}"\n',
            'x = """a\nb"""; title = f"{apname}"\n',
        ):
            with self.subTest(source=unbound):
                bound = sync.bind_apname(unbound)
                self.assertEqual(bound, sync.APNAME_BLOCK + "\n" + unbound)
                self.assertEqual(sync.bind_apname(bound), bound)

    def test_rewrite_is_stable(self) -> None:
        once = sync.rewrite_python('class Manager:\n    base_title = "Game AP Client | Archipelago"\n')
        self.assertEqual(once, 'class Manager:\n    base_title = f"Game AP Client | {apname}"\n')
        self.assertEqual(sync.rewrite_python(once), once)

    def test_lost_imports_are_restored(self) -> None:
        ours = 'from a import X, Y as Z\nimport b.c\nimport d as e\n\n\nclass Web:\n    x = X(Z, b, e)\n'
        merged = '"""Doc."""\nfrom a import *\nfrom d import e\n\n\nclass Web:\n    x = X(Z, b, e)\n'
        self.assertEqual(sync.restore_imports(merged, ours), (
            '"""Doc."""\nfrom a import *\nfrom d import e\nfrom a import Y as Z\nimport b.c\n'
            '\n\nclass Web:\n    x = X(Z, b, e)\n', ["Z", "b"]))
        self.assertEqual(sync.restore_imports("# note\r\nx = [X]\r\n", "from . import X\r\n"),
                         ("# note\r\nfrom . import X\r\nx = [X]\r\n", ["X"]))
        for kept in ('X = 1\nx = X\n', 'def f(X):\n    return X\n', 'x = "X"\n', 'def broken(:\n', 'x = X\rx = X\n'):
            with self.subTest(merged=kept):
                self.assertEqual(sync.restore_imports(kept, "from a import X\n"), (kept, []))
        for merged, restored in (
            ("class Web:\n    X = X\n", "from a import X\nclass Web:\n    X = X\n"),
            ("import os; x = X\n", "from a import X\nimport os; x = X\n"),
        ):
            with self.subTest(merged=merged):
                self.assertEqual(sync.restore_imports(merged, "from a import X\n"), (restored, ["X"]))
        self.assertEqual(sync.restore_imports("from a import *\nx = _x\n", "from a import _x\n"),
                         ("from a import *\nfrom a import _x\nx = _x\n", ["_x"]))

    def test_crlf_is_kept(self) -> None:
        result = sync.rewrite_python('def f():\r\n    title = "Archipelago"\r\n')
        self.assertEqual(result, 'def f():\r\n    title = f"{apname}"\r\n')

    def test_untouched(self) -> None:
        for source in (
            'logging_pairs = [("Client", "Archipelago")]\n',
            'popup(title="Archipelago", description="Archipelago")\n',
            'mod["title"] = "Archipelago"\n',
            'TITLE_SCREEN = "AP Randomizer"\ntitle = "AP Randomizer"\n',
            'base_title = b"Archipelago"\n',
            'base_title = "AM2R Multiworld Client"\ndisplay_name = "Archipelago"\n',
            'Tutorial("Archipelago", other.description)\n',
            'def broken(:\n    title = "Archipelago"\n',
            'base_title = "Archipelago \\N{EM DASH} Client"\n',
        ):
            with self.subTest(source=source):
                self.assertEqual(sync.rewrite_python(source), source)


class TestRewriteMarkdown(unittest.TestCase):
    def test_setup_guide(self) -> None:
        source = dedent('''\
            1. Install [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases/latest) and an [Archipelago mod](https://github.com/x/y).
            2. Open the Archipelago Launcher, then read the [Archipelago Setup Guide](https://archipelago.gg/tutorial/Archipelago/setup/en#x).
            3. Run `ArchipelagoLauncher.exe` in `C:\\ProgramData\\Archipelago` and copy to `Archipelago/Players`.
            4. Join the [Archipelago Discord](https://archipelago.gg/discord) or connect to archipelago.gg:38281.
            5. Put the apworld in your Archipelago install's custom_worlds.
            ```
            Archipelago Launcher
            ```
            6. Connect to an Archipelago multiworld, see "Archipelago Launcher" and **Archipelago Launcher**.
        ''')
        self.assertEqual(sync.rewrite_markdown(source), dedent('''\
            1. Install [MultiworldGG](https://github.com/MultiworldGG/MultiworldGG/releases/latest) and an [Archipelago mod](https://github.com/x/y).
            2. Open the MultiworldGG Launcher, then read the [MultiworldGG Setup Guide](/tutorial/Archipelago/setup/en#x).
            3. Run `MultiworldGGLauncher.exe` in `C:\\Program Files\\MultiworldGG` and copy to `MultiworldGG/Players`.
            4. Join the [MultiworldGG Discord](https://discord.multiworld.gg) or connect to multiworld.gg:38281.
            5. Put the apworld in your Archipelago install's custom_worlds.
            ```
            Archipelago Launcher
            ```
            6. Connect to a MultiworldGG multiworld, see "Archipelago Launcher" and **Archipelago Launcher**.
        '''))

    def test_discord_invites(self) -> None:
        url = "https://discord.multiworld.gg"
        for invite in ("https://discord.gg/8Z65BR2", "https://discord.gg/archipelago",
                       "https://discord.com/invite/8Z65BR2/", "https://archipelago.gg/discord"):
            with self.subTest(invite=invite):
                source = f"Join [Archipelago Discord Server]({invite}) or use <{invite}>.\r\n[{invite}]({invite})"
                expected = f"Join [MultiworldGG Discord Server]({url}) or use <{url}>.\r\n[{url}]({url})"
                self.assertEqual(sync.rewrite_markdown(source), expected)
                self.assertEqual(sync.rewrite_markdown(expected), expected)

    def test_discord_channel_directions(self) -> None:
        server = "[Archipelago Discord](https://discord.gg/archipelago)"
        channel = "https://discord.com/channels/731205301247803413/123456789"
        link = "[MultiworldGG Discord](https://discord.multiworld.gg)"
        for source, expected in (
            (f"Submit a bug report in the tech-support channel on the {server}.",
             f"Submit a bug report in the {link}."),
            (f"Ask in [#help]({channel}) on the {server} or open an issue.",
             f"Ask in the {link} or open an issue."),
            (f"Visit the {server}, in the Skyward Sword thread under the `future-game-design` channel.",
             f"Visit the {link}."),
            (f"Join the {server} and visit the `[PS2] Game` thread in the `future-game-design` forum channel.",
             f"Join the {link}."),
            (f"Ask in the {server} (`#help`) for help.", f"Ask in the {link} for help."),
            (f"Join the {server} and check\r\nthe #help channel for details.", f"Join the {link} for details."),
            (f"Visit the {server} and check\nthe #news channel to see if there's an outage, "
             "or visit the #game channel for\ntech support.", f"Visit the {link} for\ntech support."),
            ("Visit our [Discord's](https://discord.com/invite/8Z65BR2) tech-support channel for help.",
             "Visit our [Discord](https://discord.multiworld.gg) for help."),
            (f"In the official {server} under the `games` channel, there is a [Game thread]({channel}).",
             f"Visit the {link}."),
            (f"Report bugs in the {server}, by going to [the Game thread]({channel}) and pinging Jo.",
             f"Report bugs in the {link} and ping Jo."),
            (f"Ask in the [#help channel]({channel}).", f"Ask in the {link}."),
            ("Ask in the #game channel on the Archipelago Discord server.", f"Ask in the {link}."),
            ("Visit the Archipelago Discord (https://discord.gg/8Z65BR2) and go to <#123>.",
             f"Visit the {link}."),
        ):
            with self.subTest(source=source):
                self.assertEqual(sync.rewrite_markdown(source), expected)
                self.assertEqual(sync.rewrite_markdown(expected), expected)

    def test_discord_commands_do_not_move_with_the_invite(self) -> None:
        for server in ("AP discord server", "[Archipelago Discord](https://discord.gg/archipelago)",
                       "[MultiworldGG Discord](https://discord.multiworld.gg)"):
            with self.subTest(server=server):
                source = f"Generate Template Options. See `&template` in the {server} for full information.  <!-- notes -->"
                self.assertEqual(sync.rewrite_markdown(source), "Generate Template Options. <!-- notes -->")
        self.assertEqual(sync.rewrite_markdown("Use `&help` on the\nArchipelago Discord for details."), "")
        for kept in ("See `&help` on [another Discord](https://discord.gg/other).",
                     "```\nSee `&template` in the AP Discord.\n```\n",
                     "Try `&custom` with your settings in the AP Discord before continuing."):
            self.assertEqual(sync.rewrite_markdown(kept), kept)

    def test_discord_resources_do_not_move_with_the_invite(self) -> None:
        source = ("Use [Tracker](https://example.org/tracker). You can find it on the Archipelago Discord, "
                  "in its post in the future-game-design channel. It ships with the client.")
        self.assertEqual(sync.rewrite_markdown(source),
                         "Use [Tracker](https://example.org/tracker). It ships with the client.")
        source = ("Check the pinned FAQ and/or ask for help in the "
                  "[Discord channel](https://discord.com/channels/731205301247803413/123).")
        self.assertEqual(sync.rewrite_markdown(source), "Ask for help in the [MultiworldGG Discord](https://discord.multiworld.gg).")

    def test_discord_reference(self) -> None:
        source = ("Ask on [Archipelago DS3 Discord] for help.\n\n"
                  "[Archipelago DS3 Discord]: https://discord.com/channels/731205301247803413/123\n")
        self.assertEqual(sync.rewrite_markdown(source), (
            "Ask on [MultiworldGG Discord] for help.\n\n[MultiworldGG Discord]: https://discord.multiworld.gg\n"
        ))

    def test_discord_server_comparison(self) -> None:
        source = ("[Our Discord](https://discord.multiworld.gg) and "
                  "[Archipelago Discord](https://discord.gg/8Z65BR2) have different server rules.")
        self.assertEqual(sync.rewrite_markdown(source), source)

    def test_discord_unrelated_links_and_code(self) -> None:
        source = dedent('''\
            Join the #race channel on [another Discord](https://discord.gg/archipelago-races).
            [#game](https://discord.com/channels/123/456) and [docs](#setup).
            [Archipelago Discord](https://discord.com/channels/731205301247803413/123/456)
            [Universal Tracker](https://discord.com/channels/731205301247803413/123)
            Thanks to everyone in the Game thread in the Archipelago Discord server.
            ```
            [Archipelago Discord](https://discord.gg/8Z65BR2)
            ```
        ''')
        self.assertEqual(sync.rewrite_markdown(source), source)

    def test_prose_needs_release_link(self) -> None:
        source = "Open the Archipelago Launcher from your Archipelago install.\n"
        self.assertEqual(sync.rewrite_markdown(source), source)

    def test_options_section(self) -> None:
        page = "# Game\r\n\r\n## What does randomization do?\r\n"
        section = sync.OPTIONS_SECTION.replace("\n", "\r\n")
        self.assertEqual(sync.add_options_section(page), "# Game\r\n\r\n" + section + page[10:])
        self.assertEqual(sync.add_options_section("# Game\ntext\n"), "# Game\n\n" + sync.OPTIONS_SECTION + "text\n")
        for kept in (
            "# Game\n\nSee [options](../player-options).\n", "No title\n",
            "# Game\n\n## Where is the Options Page?\n\nThere is none yet.\n",
        ):
            self.assertEqual(sync.add_options_section(kept), kept)

    def test_fences(self) -> None:
        source = (
            "```rom_args: x```\nRun ArchipelagoLauncher.exe\n"
            "~~~\n```\nArchipelagoLauncher.exe\n~~~\nRun ArchipelagoServer\n"
            "````\n```\nArchipelagoHost\n````\n> ```\n> ArchipelagoGenerate\n> ```\n"
        )
        self.assertEqual(sync.rewrite_markdown(source), (
            "```rom_args: x```\nRun MultiworldGGLauncher.exe\n"
            "~~~\n```\nArchipelagoLauncher.exe\n~~~\nRun MultiworldGGServer\n"
            "````\n```\nArchipelagoHost\n````\n> ```\n> ArchipelagoGenerate\n> ```\n"
        ))

    def test_quote_ends_its_fence(self) -> None:
        source = "> ```\n> ArchipelagoGenerate\n\nRun ArchipelagoLauncher.exe\n```\nArchipelagoHost\n```\n"
        self.assertEqual(sync.rewrite_markdown(source),
                         source.replace("Run ArchipelagoLauncher", "Run MultiworldGGLauncher"))
        nested = "> > ```\n> > ArchipelagoHost\n> Run ArchipelagoLauncher.exe\n"
        self.assertEqual(sync.rewrite_markdown(nested), nested.replace("ArchipelagoLauncher", "MultiworldGGLauncher"))

    def test_program_beside_a_url(self) -> None:
        self.assertEqual(
            sync.rewrite_markdown("|https://example.com/x|C:\\ProgramData\\Archipelago\\ArchipelagoLauncher.exe|\n"),
            "|https://example.com/x|C:\\Program Files\\MultiworldGG\\MultiworldGGLauncher.exe|\n",
        )

    def test_left_alone(self) -> None:
        for source in (
            "* [Archipelago Team](https://archipelago.gg/) and the [Archipelago community](/faq/en).\n",
            "[dl](https://github.com/ArchipelagoMW/Archipelago/releases/download/0.6.4/Setup.Archipelago.0.6.4.exe)\n",
            "My [room](https://archipelago.gg/room/AbCdEf) is up.\n",
            "The [Archipelago tracker](https://archipelago.gg/tracker/AbCdEf).\n",
            "Join [archipelago.gg/room/x](https://archipelago.gg/room/x).\n",
            "My [Archipelago room](https://archipelago.gg/Room/AbCdEf).\n",
            "Get https://example.com/a_(b)/ArchipelagoLauncher.exe\n",
            "Put the apworld in C:\\ProgramData\\Archipelago\\custom_worlds, the yaml in C:\\ProgramData\\Archipelago\\Players\n",
            "ArchipelagoLauncher.exe " * 400 + "\n",
        ):
            with self.subTest(source=source[:60]):
                self.assertEqual(sync.rewrite_markdown(source), source)
        self.assertEqual(
            sync.rewrite_markdown("By the [Archipelago Team](https://archipelago.gg/) for [Archipelago](https://archipelago.gg).\n"),
            "By the [Archipelago Team](https://archipelago.gg/) for [MultiworldGG](https://multiworld.gg).\n",
        )

    def test_prose_can_be_forced(self) -> None:
        self.assertEqual(sync.rewrite_markdown("Open the Archipelago Launcher.\n", prose=True),
                         "Open the MultiworldGG Launcher.\n")

    def test_french_article(self) -> None:
        source = "Le [site d'Archipelago](/tutorial) et l'[Archipelago](https://archipelago.gg).\n"
        self.assertEqual(
            sync.rewrite_markdown(source),
            "Le [site de MultiworldGG](/tutorial) et le [MultiworldGG](https://multiworld.gg).\n",
        )


class TestManifest(unittest.TestCase):
    def test_container_keys_are_added_on_one_line(self) -> None:
        source = b'{\r\n  "game": "X",\r\n  "contributors": ["a"],\r\n  "world_version": "v1.2.3.4-beta"\r\n}\r\n'
        self.assertEqual(
            sync.rewrite_manifest(source, "", None),
            b'{"game": "X", "authors": ["a"], "world_version": "1.2.3", "compatible_version": 7, "version": 7}',
        )
        self.assertEqual(
            sync.rewrite_manifest(b'{"game": "X"}', "0.3.9", None),
            b'{"game": "X", "world_version": "0.3.9", "compatible_version": 7, "version": 7}',
        )
        self.assertEqual(
            sync.rewrite_manifest(b'{"world_version": "1.0.0"}', "", "Real"),
            b'{"world_version": "1.0.0", "game": "Real", "compatible_version": 7, "version": 7}',
        )

    def test_layout_is_kept_when_keys_exist(self) -> None:
        source = b'{\n\t"game": "Y: Subtitle",\n\t"world_version": "0.3.0-alpha",\n\t"compatible_version": 6\n}\n'
        self.assertEqual(sync.rewrite_manifest(source.replace(b"0.3.0-alpha", b"0.3.0"), "", None),
                         source.replace(b"0.3.0-alpha", b"0.3.0"))
        self.assertEqual(
            sync.rewrite_manifest(source, "1.5", "Y"),
            b'{\n\t"game": "Y",\n\t"world_version": "1.5.0",\n\t"compatible_version": 6\n}\n',
        )

    def test_merge_keeps_local_keys(self) -> None:
        base = b'{"game": "X", "world_version": "1.0.0", "flags": [], "version": 7}'
        theirs = b'{"game": "X", "world_version": "1.1.0", "minimum_ap_version": "0.6.7", "version": 7}'
        ours = b'{\n  "game": "X",\n  "world_version": "1.0.0",\n  "flags": [],\n  "authors": ["me"],\n  "version": 7\n}\n'
        self.assertEqual(sync.merge_manifest(base, theirs, ours), ((
            b'{\n  "game": "X",\n  "world_version": "1.1.0",\n  "authors": ["me"],\n  "version": 7,\n'
            b'  "minimum_ap_version": "0.6.7"\n}\n'
        ), []))

    def test_merge_reports_keys_changed_on_both_sides(self) -> None:
        base = b'{"game": "X", "world_version": "1.0.0", "authors": ["a"]}'
        theirs = b'{"game": "X", "world_version": "1.1.0", "authors": ["a", "b"], "k1": 1, "k2": 2, "k3": 3}'
        ours = b'{"game": "X", "world_version": "0.9.0", "authors": ["a", "me"]}'
        merged, clashes = sync.merge_manifest(base, theirs, ours)
        self.assertEqual(merged, b'{"game": "X", "world_version": "1.1.0", "authors": ["a", "b"], "k1": 1, "k2": 2, "k3": 3}')
        self.assertEqual(clashes, ["authors"])

    def test_merge_keeps_the_game_a_seed_lacks(self) -> None:
        base = b'{"game": "X", "world_version": "1.0.0"}'
        ours = b'{"game": "X", "world_version": "1.0.0", "authors": ["me"]}'
        self.assertEqual(sync.merge_manifest(base, b'{"world_version": "1.1.0"}', ours),
                         (b'{"game": "X", "world_version": "1.1.0", "authors": ["me"]}', []))

    def test_merge_without_change_keeps_the_layout(self) -> None:
        ours = b'{"game": "X",\n "authors": ["me"]}\n'
        self.assertEqual(sync.merge_manifest(b"{}", b'{"game": "X"}', ours), (ours, []))

    def test_layout_keeps_lists_and_encoding(self) -> None:
        inline = '{\n    "game": "X",\n    "authors": ["a", "b"],\n    "tags": []\n}\n'
        for like in (inline, inline.replace('["a", "b"]', '[\n        "a",\n        "b"\n    ]'), '{"game": "\u00e9"}'):
            with self.subTest(like=like):
                self.assertEqual(sync.dump_like(json.loads(like), like.encode()).decode(), like)
        self.assertEqual(sync.dump_like({"a": 1}, b'{\n' + b" " * 500 + b'"a": 1\n}\n'), b'{"a": 1}\n')


class TestTree(unittest.TestCase):
    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_prune(self) -> None:
        tree = write_tree(self.root / "w", {
            "__init__.py": "", "archipelago.json": "{}", ".apignore": "/docs\n/tools/\n", "rom.gba": "",
            "docs/setup_en.md": "", "docs/en_Game.md": "", "docs/dev_notes.md": "", "tools/gen.py": "",
            ".github/workflows/ci.yml": "", "build/apworld.ignore": "notes.*\nrequirements.txt\n",
            "notes.txt": "", "requirements.txt": "", "test/test_x.py": "", "data/build/x.bin": "",
        })
        sync.prune_tree(tree, ["/archipelago.json", "/.apignore", "*.gba"])
        self.assertEqual(set(read_tree(tree)), {
            "__init__.py", "archipelago.json", "docs/setup_en.md", "docs/en_Game.md", "requirements.txt",
            "test/test_x.py",
        })

    def test_rewrite_tree(self) -> None:
        tree = write_tree(self.root / "w", {
            "__init__.py": 'GAME = "My Game: Deluxe"\n\n\nclass MyWorld(World):\n    game = GAME\n',
            "archipelago.json": '{"game": "Wrong", "world_version": "1.0.0"}',
            "docs/en_MyGame.md": "# My Game\n\ninfo\n",
            "docs/setup_en.md": "Visit https://archipelago.gg today.\n",
            "README.md": "Visit https://archipelago.gg today.\n",
            "vendor/client.py": 'base_title = "Archipelago"\n',
        })
        sync.rewrite_tree(tree, sync.Pin("https://github.com/someone/world.git", "0" * 40, version="2.0"))
        sync.brand_tree(tree, ["vendor"])
        files = read_tree(tree)
        self.assertEqual(json.loads(files["archipelago.json"]), {
            "game": "My Game: Deluxe", "world_version": "2.0.0", "compatible_version": 7, "version": 7,
        })
        self.assertEqual(files["docs/en_My Game Deluxe.md"], b"# My Game\n\n" + sync.OPTIONS_SECTION.encode() + b"info\n")
        self.assertEqual(files["docs/setup_en.md"], b"Visit https://multiworld.gg today.\n")
        self.assertEqual(files["README.md"], b"Visit https://archipelago.gg today.\n")
        self.assertEqual(files["vendor/client.py"], b'base_title = "Archipelago"\n')

    def test_unpack_asset(self) -> None:
        for files in (
            {"w/__init__.py": "", "w/archipelago.json": "inner", "w/docs/a.md": "", "w/__pycache__/x.pyc": ""},
            {"archipelago.json": "outer", "w/__init__.py": "", "w/archipelago.json": "inner", "w/docs/a.md": ""},
            {"__init__.py": "", "archipelago.json": "inner", "docs/a.md": ""},
        ):
            with self.subTest(files=sorted(files)):
                data = io.BytesIO()
                with ZipFile(data, "w") as archive:
                    for name, text in files.items():
                        archive.writestr(name, text)
                dest = self.root / str(len(files)) / str("archipelago.json" in files)
                sync.unpack_asset(ZipFile(data), dest)
                self.assertEqual(read_tree(dest), {"__init__.py": b"", "archipelago.json": b"inner", "docs/a.md": b""})
        data = io.BytesIO()
        with ZipFile(data, "w") as archive:
            archive.writestr("archipelago.json", "outer")
            archive.writestr("w/__init__.py", "")
            for name in (".GIT/config", "w/git~1/a", "w/.gitattributes", "w/sub/.gitattributes"):
                archive.writestr(name, "")
        sync.unpack_asset(ZipFile(data), self.root / "loose")
        self.assertEqual(read_tree(self.root / "loose"), {"__init__.py": b"", "archipelago.json": b"outer"})

    def test_orjson_becomes_meteorjson(self) -> None:
        with TemporaryDirectory() as tmp:
            tree = write_tree(Path(tmp), {
                "__init__.py": "import orjson\r\ndata = orjson.loads('{}')\r\nworld.orjson = orjson_data\r\n",
                "vendor/a.py": "import meteorjson as orjson_like\n",
                "vendor/b.py": "from orjson import loads\n",
                "requirements.txt": "orjson>=3.9.10  # fast\nrequests\norjson-extra\norjson ; python_version > '3'",
            })
            self.assertEqual(sync.brand_tree(tree, ["vendor"]), {"__init__.py", "vendor/b.py", "requirements.txt"})
            self.assertEqual(read_tree(tree), {
                "__init__.py": b"import meteorjson\r\ndata = meteorjson.loads('{}')\r\nworld.orjson = orjson_data\r\n",
                "vendor/a.py": b"import meteorjson as orjson_like\n",
                "vendor/b.py": b"from meteorjson import loads\n",
                "requirements.txt":
                    b"meteorjson>=3.12,<4  # fast\nrequests\norjson-extra\nmeteorjson>=3.12,<4 ; python_version > '3'",
            })

    def test_guide_links_use_the_site_path(self) -> None:
        with TemporaryDirectory() as tmp:
            tree = write_tree(Path(tmp), {
                "archipelago.json": '{"game": "R & C: Size (Beta)"}',
                "docs/en_R.md": "[a](setup_en.md) [b](./setup_de.md#x) [c](other.md) [d](/tutorial/G/setup_en)\n",
                "docs/setup_en.md": "[a](setup_de.md)\n",
            })
            self.assertEqual(sync.brand_tree(tree, []), {"docs/en_R.md"})
            path = "/tutorial/R%20&%20C:%20Size%20%28Beta%29"
            self.assertEqual(
                (tree / "docs/en_R.md").read_text(encoding="utf-8").splitlines()[0],
                f"[a]({path}/setup_en) [b]({path}/setup_de#x) [c](other.md) [d](/tutorial/G/setup_en)")

    def test_guides_become_utf8(self) -> None:
        with TemporaryDirectory() as tmp:
            tree = write_tree(Path(tmp), {
                "docs/setup_en.md": "10\u201399%".encode("cp1252"), "docs/a.md": b"\0\xff", "notes.md": b"\x96"})
            sync.rewrite_tree(tree, sync.Pin("https://github.com/someone/world.git", "1"))
            self.assertEqual(read_tree(tree), {
                "docs/setup_en.md": "10\u201399%".encode(), "docs/a.md": b"\0\xff", "notes.md": b"\x96"})

    def test_info_page_name(self) -> None:
        for page, game, wanted in (
            ("en_Super Mario Bros.md", "Super Mario Bros.", "en_Super Mario Bros.md"),
            ("en_SMB.md", "Super Mario Bros.", "en_Super Mario Bros.md"),
            ("en_rimworld.md", "RimWorld", "en_rimworld.md"),
            ("en_AB.md", "A/B: C", "en_A B C.md"),
        ):
            with self.subTest(page=page, game=game):
                tree = write_tree(self.root / page / "w", {f"docs/{page}": "", "docs/en_Setup.md": ""})
                sync.rename_info_page(tree, game)
                self.assertEqual(set(read_tree(tree)), {f"docs/{wanted}", "docs/en_Setup.md"})

    def test_core_manifest_is_kept(self) -> None:
        tree = write_tree(self.root / "w", {"archipelago.json": '{\n  "game": "X"\n}\n'})
        sync.rewrite_tree(tree, sync.Pin("https://github.com/ArchipelagoMW/Archipelago.git", "0" * 40))
        self.assertEqual(read_tree(tree)["archipelago.json"], b'{\n  "game": "X"\n}\n')

    def test_merge_trees(self) -> None:
        base = write_tree(self.root / "base", {
            "a.py": "one\ntwo\nthree\n", "same.py": "x\n", "gone.py": "x\n", "edited_gone.py": "x\n",
            "conflict.py": "old\n", "missing.py": "x\n", "data.bin": b"\0old",
        })
        theirs = write_tree(self.root / "theirs", {
            "a.py": "one\ntwo\nTHREE\n", "same.py": "x\n", "conflict.py": "upstream\n", "missing.py": "y\n",
            "new.py": "new\n", "data.bin": b"\0new",
        })
        ours = write_tree(self.root / "ours", {
            "a.py": "ONE\r\ntwo\r\nthree\r\n", "same.py": "local\n", "gone.py": "x\n", "edited_gone.py": "local\n",
            "conflict.py": "local\n", "local.py": "keep\n", "data.bin": b"\0old",
        })
        work = self.root / "work"
        work.mkdir()
        changed, notes = sync.merge_trees(base, theirs, ours, work)
        self.assertEqual(read_tree(ours), {
            "a.py": b"ONE\r\ntwo\r\nTHREE\r\n", "same.py": b"local\n", "edited_gone.py": b"local\n",
            "conflict.py": b"upstream\n", "local.py": b"keep\n", "new.py": b"new\n", "data.bin": b"\0new",
        })
        self.assertEqual(changed, {"a.py", "gone.py", "conflict.py", "new.py", "data.bin"})
        self.assertEqual(len(notes), 3)

    def test_conflicting_data_file_is_taken_whole(self) -> None:
        def rooms(*names: str) -> str:
            return "[\n" + ",\n".join(f' {{\n  "name": "{name}"\n }}' for name in names) + "\n]\n"

        with TemporaryDirectory() as tmp:
            base, theirs, ours, work = (write_tree(Path(tmp) / name, {"rooms.json": text}) for name, text in (
                ("base", rooms("a", "b", "c")), ("theirs", rooms("a", "x", "b", "c", "d")),
                ("ours", rooms("a", "y", "b", "c", "d").replace("\n", "\r\n")), ("work", "")))
            _, notes = sync.merge_trees(base, theirs, ours, work)
            self.assertEqual(notes, ["`rooms.json`: data changed on both sides, took upstream's file"])
            self.assertEqual(read_tree(ours)["rooms.json"].decode(), rooms("a", "x", "b", "c", "d").replace("\n", "\r\n"))

    def test_merge_sees_through_the_apname_block(self) -> None:
        client = 'class Manager:\n    base_title = f"{apname} Client"\n'
        bound = (sync.APNAME_BLOCK + "\n" + client).replace("\n", "\r\n")
        base = write_tree(self.root / "base", {"gone.py": client, "edited.py": client, "data/x.json": "{}"})
        theirs = write_tree(self.root / "theirs", {"edited.py": "import x\n" + client, "data": "now a file"})
        ours = write_tree(self.root / "ours", {"gone.py": bound, "edited.py": bound, "data/x.json": "{}"})
        work = self.root / "work"
        work.mkdir()
        changed, notes = sync.merge_trees(base, theirs, ours, work)
        self.assertEqual(notes, [])
        self.assertEqual(changed, {"gone.py", "edited.py", "data", "data/x.json"})
        self.assertEqual(read_tree(ours), {"edited.py": ("import x\n" + client).replace("\n", "\r\n").encode(),
                                           "data": b"now a file"})
        sync.brand_tree(ours, [], bind=True)
        self.assertEqual(read_tree(ours)["edited.py"],
                         ("import x\n" + sync.APNAME_BLOCK + "\n" + client).replace("\n", "\r\n").encode())

    def test_merge_keeps_a_block_it_would_not_rebuild(self) -> None:
        client = 'class Manager:\n    base_title = f"{apname} Client"\n'
        bound = sync.APNAME_BLOCK + "\n" + client
        extended = sync.APNAME_BLOCK + "else:\n    BRANDED = True\n\n" + client
        base = write_tree(self.root / "base", {
            "upstream.py": bound, "extended.py": client, "lib/x.py": client, "moved.py": client})
        theirs = write_tree(self.root / "theirs", {"extended.py": client + "# new\n", "lib/x.py": client + "# new\n"})
        ours = write_tree(self.root / "ours", {
            "upstream.py": bound, "extended.py": extended, "lib/x.py": bound, "moved.py": "import x\n" + bound})
        work = self.root / "work"
        work.mkdir()
        changed, notes = sync.merge_trees(base, theirs, ours, work, ["lib"])
        self.assertEqual(notes, ["`moved.py`: removed upstream but edited here, kept"])
        self.assertEqual(changed, {"upstream.py", "extended.py", "lib/x.py"})
        self.assertEqual(read_tree(ours), {
            "extended.py": (extended + "# new\n").encode(), "lib/x.py": (bound + "# new\n").encode(),
            "moved.py": ("import x\n" + bound).encode(),
        })

    def test_merge_restores_an_import_upstream_dropped(self) -> None:
        body = "".join(f"x{n} = {n}\n" for n in range(6))
        web = "\n\nclass Web:\n    guide = Tutorial()\n"
        base = write_tree(self.root / "base", {"__init__.py": "from a import World\nfrom b import Tutorial\n\n" + body})
        theirs = write_tree(self.root / "theirs", {"__init__.py": "from a import *\n\n" + body})
        ours = write_tree(self.root / "ours", {
            "__init__.py": "from a import World\nfrom b import Tutorial\n\n" + body + web})
        work = self.root / "work"
        work.mkdir()
        changed, notes = sync.merge_trees(base, theirs, ours, work)
        self.assertEqual(notes, ["`__init__.py`: kept the import of `Tutorial`, dropped upstream but still used here"])
        self.assertEqual(read_tree(ours)["__init__.py"].decode(),
                         "from a import *\nfrom b import Tutorial\n\n" + body + web)

    def test_merge_trusts_a_relative_star_import(self) -> None:
        body = "".join(f"x{n} = {n}\n" for n in range(6))
        old, new = "from .items import table\n\n" + body, "from .data import *\n\n" + body
        base = write_tree(self.root / "base", {"__init__.py": old, "items.py": "table = {}\n"})
        theirs = write_tree(self.root / "theirs", {"__init__.py": new, "data.py": "table = {}\n"})
        ours = write_tree(self.root / "ours", {
            "__init__.py": old + "\n\nlocal = len(table)\n", "items.py": "table = {}\n"})
        work = self.root / "work"
        work.mkdir()
        changed, notes = sync.merge_trees(base, theirs, ours, work)
        self.assertEqual(notes, [])
        self.assertEqual(read_tree(ours)["__init__.py"].decode(), new + "\n\nlocal = len(table)\n")

    def test_merge_lifts_a_block_left_below_a_read(self) -> None:
        head = "import x\n" + "".join(f"x{n} = {n}\n" for n in range(6))
        client = '\nclass Manager:\n    base_title = f"{apname} Client"\n'
        early = 'title = f"{apname} Early"\n'
        base = write_tree(self.root / "base", {"Client.py": head + client})
        theirs = write_tree(self.root / "theirs", {"Client.py": early + head + client})
        ours = write_tree(self.root / "ours", {"Client.py": head + sync.APNAME_BLOCK + "\n" + client})
        work = self.root / "work"
        work.mkdir()
        sync.merge_trees(base, theirs, ours, work)
        self.assertEqual(read_tree(ours)["Client.py"].decode(), sync.APNAME_BLOCK + "\n" + early + head + client)

    def test_output_is_one_safe_line(self) -> None:
        self.assertEqual(sync.plain("a\n::error::x\r\n<!-- y"), "a ::error::x &lt;!-- y")
        self.assertEqual(sync.code("a`b\nc"), "`a'b c`")
        self.assertTrue(all(map(sync.skipped, ("a/.GIT/x", "git~1/a", "x/.gitattributes", "__pycache__/a.pyc"))))
        self.assertFalse(any(map(sync.skipped, ("a/git.py", ".github/x", "gitattributes"))))
        self.assertTrue(all(map(sync.skipped, (".git./x", ".git /x", "a/git~1./x", "a/.git::$DATA", ".git:x/a"))))
        self.assertTrue(all(map(sync.skipped, ("w/a\\.git", f".g{chr(0x200C)}it/x", "a\\git~1\\b"))))
        self.assertFalse(any(map(sync.skipped, (".gitignore", ".gitkeep", ".git_keep/x"))))


class FakeUpstream:
    def __init__(self, trees: dict[str, dict[str, str | bytes]]):
        self.trees = trees

    def export(self, pin: "sync.Pin", name: str, dest: Path) -> list[str]:
        write_tree(dest, self.trees[pin.sha])
        return []


class TestSyncer(unittest.TestCase):
    world = {
        "__init__.py": 'class GameWorld(World):\n    game = "G"\n',
        "Client.py": 'class Manager:\n    base_title = "Archipelago G Client"\n',
        "data/table.json": "{}",
        "docs/setup_en.md": (
            "Get [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases/latest).\n"
            "Open the Archipelago Launcher.\n"
        ),
    }

    def setUp(self) -> None:
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ours = self.root / "target" / "worlds" / "w"
        self.works = 0

    def pin(self, sha: str, version: str) -> "sync.Pin":
        return sync.Pin("https://github.com/someone/world.git", sha * 40, version=version)

    def run_sync(self, trees: dict[str, dict[str, str | bytes]], new: "sync.Pin", old: "sync.Pin | None",
                 adopt: bool = False) -> "sync.Result":
        self.works += 1
        syncer = sync.Syncer(self.root / "target", FakeUpstream({sha * 40: tree for sha, tree in trees.items()}), adopt)
        return syncer.sync("w", new, old, self.root / f"work{self.works}")

    def test_add_then_update(self) -> None:
        moved = {rel.replace("Client.py", "client/__init__.py"): text for rel, text in self.world.items()}
        moved["docs/setup_en.md"] = moved["docs/setup_en.md"].replace("releases/latest", "releases/tag/0.6.5")
        trees = {"1": self.world, "2": moved}

        result = self.run_sync(trees, self.pin("1", "1.0"), None)
        self.assertEqual((result.action, result.notes), ("added", []))
        client = sync.APNAME_BLOCK + '\nclass Manager:\n    base_title = f"{apname} G Client"\n'
        files = read_tree(self.ours)
        self.assertEqual(files["Client.py"].decode(), client)
        self.assertEqual(json.loads(files["archipelago.json"]),
                         {"game": "G", "world_version": "1.0.0", "compatible_version": 7, "version": 7})

        result = self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual((result.action, result.notes), ("updated", []))
        files = read_tree(self.ours)
        self.assertEqual(set(files), {"__init__.py", "archipelago.json", "client/__init__.py", "data/table.json",
                                      "docs/setup_en.md"})
        self.assertEqual(files["client/__init__.py"].decode(), client)
        self.assertEqual(json.loads(files["archipelago.json"])["world_version"], "2.0.0")
        self.assertEqual(files["docs/setup_en.md"].decode().splitlines()[1], "Open the MultiworldGG Launcher.")

    def test_failed_merge_leaves_the_world_alone(self) -> None:
        swapped = {rel: text for rel, text in self.world.items() if rel != "data/table.json"}
        swapped |= {"data": "now a file", "__init__.py": self.world["__init__.py"] + "# upstream\n"}
        trees = {"1": self.world, "2": swapped}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        (self.ours / "data" / "table.json").write_text('{"local": true}')
        before = read_tree(self.ours)
        with self.assertRaises(RuntimeError):
            self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual(read_tree(self.ours), before)

    def test_failed_swap_puts_the_world_back(self) -> None:
        trees = {"1": self.world, "2": self.world | {"__init__.py": self.world["__init__.py"] + "# upstream\n"}}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        before = read_tree(self.ours)
        with mock.patch.object(sync.shutil, "move", side_effect=OSError("disk full")), self.assertRaises(OSError):
            self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual(read_tree(self.ours), before)

        def half_move(src: str, dst: str) -> None:
            write_tree(Path(dst), {"partial.py": ""})
            raise OSError("disk full")

        sync.shutil.rmtree(self.ours)
        with mock.patch.object(sync.shutil, "move", side_effect=half_move), self.assertRaises(OSError):
            self.run_sync(trees, self.pin("1", "1.0"), None)
        self.assertFalse(self.ours.exists())

    def test_removed_world_is_added_again(self) -> None:
        with self.assertRaises(RuntimeError):
            self.run_sync({"1": self.world, "2": {".github/ci.yml": ""}}, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertFalse(self.ours.exists())
        result = self.run_sync({"1": {}, "2": self.world}, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual((result.action, result.changed), ("added", 5))

    def test_local_wording_is_kept(self) -> None:
        trees = {"1": self.world, "2": self.world | {"data/table.json": "[]"}}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        guide = self.ours / "docs" / "setup_en.md"
        guide.write_text(guide.read_text() + "On AP, open the Archipelago Launcher.\n", newline="\n")
        result = self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual((result.changed, result.notes), (2, []))
        self.assertEqual(guide.read_text().splitlines()[2], "On AP, open the Archipelago Launcher.")

    def test_unrecognized_bot_direction_is_flagged_for_review(self) -> None:
        guide = "docs/setup_en.md"
        source = "Try `&custom` with your settings in the AP Discord before continuing.\n"
        result = self.run_sync({"1": self.world | {guide: source}}, self.pin("1", "1.0"), None)
        self.assertEqual((self.ours / guide).read_text(), source)
        self.assertEqual(result.notes, ["`docs/setup_en.md`: review possible Discord bot instructions before merging"])

    def test_update_rewrites_existing_discord_directions(self) -> None:
        guide = "docs/setup_en.md"
        source = "Ask in #help on the [Archipelago Discord](https://discord.gg/8Z65BR2).\n"
        world = self.world | {guide: source}
        trees = {"1": world, "2": world | {"data/table.json": "[]"}}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        expected = "Ask in the [MultiworldGG Discord](https://discord.multiworld.gg).\n"
        self.assertEqual((self.ours / guide).read_text(), expected)

        # A world synced before Discord rewrites may still have the original invite.
        (self.ours / guide).write_text(source + "Keep this local edit.\n", newline="\n")
        result = self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual(result.notes, [])
        self.assertEqual((self.ours / guide).read_text(), expected + "Keep this local edit.\n")

    def test_new_orjson_line_reads_the_bound_name(self) -> None:
        with TemporaryDirectory() as tmp:
            base = "import orjson\n\nA = orjson.loads('1')\n" + "# filler\n" * 6
            old, new, ours, work = (write_tree(Path(tmp) / name, {"data.py": text}) for name, text in (
                ("old", base), ("new", base + "B = orjson.loads('2')\n"),
                ("ours", base.replace("orjson", "meteorjson")), ("work", "")))
            for tree in (old, new):
                sync.brand_tree(tree, [])
            _, notes = sync.merge_trees(old, new, ours, work)
            self.assertEqual(notes, [])
            self.assertEqual(
                read_tree(ours)["data.py"].decode(),
                base.replace("orjson", "meteorjson") + "B = meteorjson.loads('2')\n")

    def test_guide_gaining_its_release_link_keeps_local_edits(self) -> None:
        linked, opened = self.world["docs/setup_en.md"].splitlines(keepends=True)
        trees = {"1": self.world | {"docs/setup_en.md": "Install the game.\n" + opened},
                 "2": self.world | {"docs/setup_en.md": linked + opened}}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        guide = self.ours / "docs" / "setup_en.md"
        guide.write_text(guide.read_text() + "Then press Start.\n", newline="\n")
        result = self.run_sync(trees, self.pin("2", "2.0"), self.pin("1", "1.0"))
        self.assertEqual(result.notes, [])
        self.assertEqual(guide.read_text().splitlines()[1:], ["Open the MultiworldGG Launcher.", "Then press Start."])

    def test_only_kept_files_are_checked(self) -> None:
        pointer = sync.LFS_POINTER + b"v1\noid sha256:0\nsize 1\n"
        world = self.world | {".apignore": "/art\n", "art/banner.psd": pointer}
        self.assertEqual(self.run_sync({"1": world}, self.pin("1", "1.0"), None).action, "added")
        self.assertNotIn("art/banner.psd", read_tree(self.ours))
        with self.assertRaises(RuntimeError):
            self.run_sync({"2": world | {"data/banner.psd": pointer}}, self.pin("2", "2.0"), self.pin("1", "1.0"))

    def test_version_already_here_is_recorded(self) -> None:
        trees = {"1": self.world, "2": {**self.world, "data/table.json": "[1]"}}
        self.run_sync(trees, self.pin("1", "1.0"), None)
        manifest = self.ours / "archipelago.json"
        manifest.write_bytes(manifest.read_bytes().replace(b"1.0.0", b"2.0.0"))
        before = read_tree(self.ours)
        for old in (self.pin("1", "1.0"), None):
            with self.subTest(old=old):
                result = self.run_sync(trees, self.pin("2", "2.0"), old)
                self.assertEqual((result.action, result.changed), ("adopted", 0))
                self.assertEqual(read_tree(self.ours), before)
        # a hotfix that shares the version still merges
        result = self.run_sync(trees, self.pin("2", "2.0.post2"), self.pin("1", "2.0"))
        self.assertEqual((result.action, result.changed), ("updated", 1))

    def test_world_without_baseline(self) -> None:
        write_tree(self.ours, {"__init__.py": "local\n"})
        trees = {"1": self.world}
        self.assertEqual(self.run_sync(trees, self.pin("1", "1.0"), None).action, "skipped")
        self.assertEqual(self.run_sync(trees, self.pin("1", "1.0"), None, adopt=True).action, "adopted")
        self.assertEqual(read_tree(self.ours), {"__init__.py": b"local\n"})

    def test_added_manifest_needs_a_game(self) -> None:
        nameless = {"__init__.py": "class GameWorld(World):\n    game = NAME\n"}
        result = self.run_sync({"1": nameless}, self.pin("1", "1.0"), None)
        self.assertEqual((result.action, len(result.notes)), ("added", 1))
        self.assertEqual(set(read_tree(self.ours)), {"__init__.py"})

        versioned = self.pin("2", "2.0")
        result = self.run_sync({"1": nameless, "2": nameless | {"x.py": ""}}, versioned, self.pin("1", ""))
        self.assertEqual((result.action, len(result.notes)), ("updated", 1))
        self.assertEqual(set(read_tree(self.ours)), {"__init__.py", "x.py"})
