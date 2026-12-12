"""This module contains the Webpage World class for Ratchet and Clank 3"""
from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.rac3options import rac3_option_groups


class RaC3Web(WebWorld):
    display_name = "Ratchet & Clank 3"
    theme = "ocean"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        f"A guide to setting up {RAC3OPTION.GAME_TITLE_FULL}: Up Your Arsenal for MultiworldGG. "
        "This guide covers single-player, multiworld, and related software.",
        "English",
        "setup_en.md",
        "setup/en",
        ["TheBreadstick", "Taoshi", "Myth197"]
    ), Tutorial(
        "マルチワールド セットアップガイド",
        "『ラチェット＆クランク3』をMultiworldGGで遊ぶための日本語ガイドです。ソロプレイとマルチワールドに対応しています。",
        "日本語",
        "setup_ja.md",
        "setup/ja",
        ["Taoshi"]
    )]
    bug_report_page = "https://github.com/Taoshix/Archipelago-RaC3/issues"
    rich_text_options_doc = True
    option_groups = rac3_option_groups
