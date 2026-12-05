import io
import json
import pkgutil
import struct

import bsdiff4
import hashlib
import random
import time

from typing import TYPE_CHECKING, Dict, Tuple, Iterable
from BaseClasses import Location, ItemClassification
from worlds.Files import APProcedurePatch, APTokenMixin, APPatchExtension, AutoPatchExtensionRegister
from .Items import items_by_id, ItemData
from .Locations import LocationData, locationName_to_data, location_table, location_id_to_name
from .dol_symbols import dol_addr, dol_file_offset, VERSIONS, CLIENT_TABLE_OFFSET, client_table
from .Data import Rels, NEW_RELS, shop_items, item_prices, location_to_unit, shop_names, SEED_OBFUSCATION_KEY
from .TTYDPatcher import TTYDPatcher
from .Options import EnemyFormations, EnemyRandomizer, parse_mario_color

if TYPE_CHECKING:
    from . import TTYDWorld


_SHOP_LIMIT_INFINITE = 0
_SHOP_LIMIT_CONSUMABLES = 1
_SHOP_LIMIT_BADGES = 2
_SHOP_LIMIT_LIMITED = 3


def _is_infinitely_repurchasable(rom_id: int, limit_mode: int, progression) -> bool:
    # Mirrors ShopPurchaseLimit semantics: an item that the shop replenishes
    # infinitely must keep its real rom id under remote items (the server can
    # only deliver it once). Consumables + recipe items: 0x80-0xEB. Badges:
    # 0xF0-0x148.
    if limit_mode == _SHOP_LIMIT_LIMITED:
        return False
    if limit_mode == _SHOP_LIMIT_INFINITE:
        return progression != ItemClassification.progression
    if limit_mode == _SHOP_LIMIT_CONSUMABLES:
        return 0x80 <= rom_id <= 0xEB
    if limit_mode == _SHOP_LIMIT_BADGES:
        return 0xF0 <= rom_id <= 0x148
    return False


# main.dol rebuilt from the decomp with the mod linked in (ttyd-decomp, configure.py --ap-mod). Its layout
# is free: game code and data move (look them up through dol_symbols.json, dol_offset below); only the
# .init section, where the settings block and the fixed seed writes live, keeps its vanilla offsets.
# The disc's main.dol SHA-1 -> its release (dol_symbols.VERSIONS: each one's data directory)
DOL_SOURCE_SHA1 = {
    "bc62d5e4674d139fd50d6c05694b34f955e37039": "G8ME01",  # US
    "2957cb9264311e7ea81f655620784e0b1ed7a97c": "G8MP01",  # Europe
    "cf559d97fef1b3efb8788126250aee88f0491410": "G8MJ01",  # Japan
}
VERSION_NAMES = {"G8ME01": "USA", "G8MP01": "Europe", "G8MJ01": "Japan"}
UNIT_PACK_COUNT = 150  # data/units/pack000.rel.bsdiff4 .. pack149.rel.bsdiff4 (ttyd-decomp ship.py; EU's and JP's too)


def cost_seed_bytes(seed: int, player: int) -> bytes:
    """The 4 bytes at main.dol 0x244 (APSettings musicSeed) the mod seeds its badge BP / badge FP / partner FP cost
    randomizers and the music randomizer from: a hash of the seed and slot, so every patch of one seed gets the same
    costs. The website's browser patcher (static/js/ttyd_patch.js) computes the same bytes from options.json; it used
    to write random bytes, so players patching the same seed got different costs."""
    return hashlib.sha256(f"{seed}:{player}".encode("ascii")).digest()[:4]


def dol_offset(caller: "TTYDProcedurePatch", key: str, offset: int = 0) -> int:
    """File offset in the (patched) main.dol of a symbol plus offset (dol_symbols.py), in the disc's version."""
    return dol_file_offset(caller.patcher.dol.data, dol_addr(key, offset, caller.game_version))


def disc_paths(caller: "TTYDProcedurePatch", prefix: str) -> list:
    """The disc's file paths under prefix (e.g. "files/msg/")."""
    return [p for p in caller.patcher.iso.files_by_path if p.startswith(prefix)]


def jp_desc(desc: bytes) -> bytes:
    """desc.txt (written at generation in English, UTF-8) for the Japanese release: "<player>'s <item>" becomes
    "<player>の <item>", TTYD's own items get their Japanese names (data/jp_item_names.json), and characters the
    JP font can't draw (data/jp_font_chars.json) become "?"; encoded in cp932."""
    import re
    names = json.loads(pkgutil.get_data(__name__, "data/jp_item_names.json").decode("utf-8"))
    drawable = set(json.loads(pkgutil.get_data(__name__, "data/jp_font_chars.json").decode("utf-8")))
    nul = b"\x00"
    parts = desc.rstrip(nul).split(nul)
    out = bytearray()
    for i in range(0, len(parts) - 1, 2):
        key, text = parts[i], parts[i + 1].decode("utf-8", "replace")
        m = re.fullmatch(r"(.*)'s\n(<col [0-9a-fA-F]+>)(.*)(</col>)", text, re.S)
        if m:
            text = m.group(1) + "の\n" + m.group(2) + names.get(m.group(3), m.group(3)) + m.group(4)
        # tags (<col ...>) are the message parser's commands, not drawn: only the text between them is checked
        text = "".join(piece if piece.startswith("<") else
                       "".join(ch if ch in drawable or ch == "\n" else "?" for ch in piece)
                       for piece in re.split(r"(<[^>]*>)", text))
        out += key + nul + text.encode("cp932", "replace") + nul
    out += nul
    return bytes(out)


def msg_folders(caller: "TTYDProcedurePatch") -> list:
    """The message folders on the disc (files/msg/<folder>/global.txt)."""
    return sorted({p.split("/")[2] for p in disc_paths(caller, "files/msg/")
                   if p.count("/") == 3 and p.endswith("/global.txt")})


def version_data(caller: "TTYDProcedurePatch", name: str) -> bytes:
    """A file of the disc's version's data (data/ for US, data/<id>/ for the others)."""
    return pkgutil.get_data(__name__, f"{VERSIONS[caller.game_version]}/{name}")


def tpl_append_images(target: bytes, source: bytes, first: int) -> bytes:
    """target (a TPL) with source's images from index first on appended (their headers and data copied; CMPR /
    direct-colour images without palettes, as the tracker markers are). Used for each language's win.tpl on discs
    with several: the markers are added to US's by data/win.bsdiff4, the others get the same images."""
    def entries(tpl):
        count, table = struct.unpack_from(">II", tpl, 4)
        return [struct.unpack_from(">II", tpl, table + 8 * i) for i in range(count)]
    tgt, src = entries(target), entries(source)
    if len(tgt) != first:
        raise Exception(f"win.tpl has {len(tgt)} images, expected {first}")
    out = bytearray(target)
    while len(out) % 32:
        out.append(0)
    new = []
    for img_off, pal_off in src[first:]:
        if pal_off:
            raise Exception("tpl_append_images: palette images aren't supported")
        height, width, fmt, data_off = struct.unpack_from(">HHII", source, img_off)
        header = bytearray(source[img_off:img_off + 0x24])
        # the image's data runs to the next image's data or header (whichever follows it), else to the file's end
        later = sorted(o for e in src for o in (e[0], struct.unpack_from(">I", source, e[0] + 8)[0]) if o > data_off)
        end = later[0] if later else len(source)
        data = source[data_off:end]
        while len(out) % 32:
            out.append(0)
        new_data = len(out)
        out += data
        while len(out) % 32:
            out.append(0)
        new_header = len(out)
        struct.pack_into(">I", header, 8, new_data)
        out += header
        new.append((new_header, 0))
    # the image table, rebuilt at the end with the new entries
    while len(out) % 32:
        out.append(0)
    table = len(out)
    for img_off, pal_off in tgt + new:
        out += struct.pack(">II", img_off, pal_off)
    struct.pack_into(">II", out, 4, len(tgt) + len(new), table)
    return bytes(out)


class TTYDPatchExtension(APPatchExtension):
    game = "Paper Mario: The Thousand-Year Door"

    @staticmethod
    def patch_dol(caller: "TTYDProcedurePatch") -> None:
        caller.patcher.dol.data.seek(0)
        original = caller.patcher.dol.data.read()
        version = DOL_SOURCE_SHA1.get(hashlib.sha1(original).hexdigest())
        if version is None:
            raise Exception("sys/main.dol is not an original Paper Mario: The Thousand-Year Door file; "
                            f"patch a clean {' or '.join(VERSION_NAMES.values())} image.")
        caller.game_version = version  # every later step uses this version's data
        patch = version_data(caller, "main.dol.bsdiff4")
        caller.patcher.dol.data = io.BytesIO(bsdiff4.patch(original, patch))

    @staticmethod
    def patch_mod(caller: "TTYDProcedurePatch") -> None:
        seed_options = json.loads(caller.get_file("options.json").decode("utf-8"))

        name_length = min(len(seed_options["player_name"]), 0x10)
        random.seed(seed_options["seed"] + seed_options["player"])
        # Mod protocol version (RAM 0x800031F8, vanilla-zero): lets the client detect
        # ISOs patched by older apworlds. 1 = received-item index at 0x803DB890
        # (older builds used 0x803DB860, which overlapped trouble GSW vars).
        # 2 = seed name at 0x210 stored XOR'd with SEED_OBFUSCATION_KEY.
        # 3 = received-item mailbox entries carry feed/classification bits
        # (rom id bits 0-8, sender-name ring slot bits 9-12, announce bit 13,
        # AP classification bits 14-15; names ring at RAM 0x80004700).
        # (protocol 3 at 0x1F8, apEnabled and the yoshiName pointer are in the build: ttyd-decomp
        # __exception.s, the mod's block in the TRK vector table)
        caller.patcher.dol.data.seek(0x1FF)
        caller.patcher.dol.data.write(name_length.to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x200)
        caller.patcher.dol.data.write(seed_options["player_name"].encode("utf-8")[0:name_length])
        # Seed name, XOR-obfuscated so it can't be read out of RAM until the mod
        # reveals it on the credits (protocol 2; key shared with the mod and client)
        seed_bytes = seed_options["seed_name"].encode("utf-8")[0:16].ljust(16, b"\x00")
        caller.patcher.dol.data.seek(0x210)
        caller.patcher.dol.data.write(bytes(b ^ k for b, k in zip(seed_bytes, SEED_OBFUSCATION_KEY)))
        caller.patcher.dol.data.seek(0x220)
        caller.patcher.dol.data.write(seed_options.get("palace_stars", 7).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x221)
        caller.patcher.dol.data.write(seed_options.get("starting_partner", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x222)
        caller.patcher.dol.data.write(seed_options.get("yoshi_color", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x229)
        caller.patcher.dol.data.write(seed_options.get("palace_skip", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22A)
        caller.patcher.dol.data.write(seed_options.get("westside", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22B)
        caller.patcher.dol.data.write(seed_options.get("peekaboo", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22C)
        caller.patcher.dol.data.write(seed_options.get("intermissions", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22D)
        caller.patcher.dol.data.write(seed_options.get("starting_hp", 10).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22E)
        caller.patcher.dol.data.write(seed_options.get("starting_fp", 5).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x22F)
        caller.patcher.dol.data.write(seed_options.get("starting_bp", 3).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x230)
        caller.patcher.dol.data.write(seed_options.get("full_run_bar", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x231)
        for star in seed_options.get("required_chapters", []):
            caller.patcher.dol.data.write(star.to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x238)
        caller.patcher.dol.data.write(seed_options.get("tattlesanity", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x239)
        caller.patcher.dol.data.write(seed_options.get("fast_travel", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x23A)
        caller.patcher.dol.data.write(seed_options.get("succeed_conditions", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x23C)
        caller.patcher.dol.data.write(seed_options.get("cutscene_skip", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x23D)
        caller.patcher.dol.data.write(seed_options.get("remote_items", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x23E)
        caller.patcher.dol.data.write(seed_options.get("starting_level", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x241)
        caller.patcher.dol.data.write(seed_options.get("music", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x242)
        caller.patcher.dol.data.write(seed_options.get("block_visibility", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x243)
        caller.patcher.dol.data.write(seed_options.get("first_attack", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x244)
        caller.patcher.dol.data.write(cost_seed_bytes(seed_options["seed"], seed_options["player"]))
        caller.patcher.dol.data.seek(0x248)
        caller.patcher.dol.data.write(seed_options.get("goal_stars", 7).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x249)
        caller.patcher.dol.data.write(seed_options.get("goal", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x24A)
        caller.patcher.dol.data.write(seed_options.get("star_shuffle", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x24B)
        caller.patcher.dol.data.write(seed_options.get("dazzle_rewards", 3).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x24D)
        caller.patcher.dol.data.write(seed_options.get("shop_purchase_limit", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x24E)
        caller.patcher.dol.data.write(seed_options.get("grubba_bribe_direction", 2).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x24F)
        caller.patcher.dol.data.write(seed_options.get("grubba_bribe_cost", 20).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x250)
        caller.patcher.dol.data.write(seed_options.get("blue_pipe_toggle", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x251)
        caller.patcher.dol.data.write(seed_options.get("enemy_randomizer", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x252)
        caller.patcher.dol.data.write(seed_options.get("enemy_stat_scaling", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x258)
        caller.patcher.dol.data.write(seed_options.get("badge_bp", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x259)
        caller.patcher.dol.data.write(seed_options.get("badge_fp", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x25A)
        caller.patcher.dol.data.write(seed_options.get("partner_fp", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x25B)
        caller.patcher.dol.data.write(seed_options.get("boss_randomizer", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x280)
        caller.patcher.dol.data.write(seed_options.get("boss_stat_scaling", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x282)
        caller.patcher.dol.data.write(seed_options.get("moon_speed", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x283)
        caller.patcher.dol.data.write(seed_options.get("troubles", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x284)
        caller.patcher.dol.data.write(seed_options.get("boss_scaling_nerfs", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x285)
        caller.patcher.dol.data.write(seed_options.get("cooksanity", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x286)
        caller.patcher.dol.data.write(seed_options.get("goal_recipes_range", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x287)
        caller.patcher.dol.data.write(seed_options.get("epilogue_skip", 0).to_bytes(1, "big"))
        # Generation time in GC-epoch seconds (since 2000-01-01 UTC): the mod dirties any run
        # whose RTC reads earlier than this, catching Custom RTC set to the past and clock
        # rollback. Falls back to patch time for options.json files from older generators.
        generation_time = seed_options.get("generation_time", int(time.time()))
        caller.patcher.dol.data.seek(0x288)
        caller.patcher.dol.data.write(max(0, generation_time - 946684800).to_bytes(4, "big"))
        # Mod-side gate for the RTA timer + credits results display (deliberately not a
        # yaml option; flip the options_dict value to control it per generation)
        caller.patcher.dol.data.seek(0x28C)
        caller.patcher.dol.data.write(seed_options.get("rta_timer", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x28D)
        caller.patcher.dol.data.write(seed_options.get("in_game_tracker", 1).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x28E)
        caller.patcher.dol.data.write(seed_options.get("mirror_mode", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x28F)
        caller.patcher.dol.data.write(seed_options.get("panel_hints", 0).to_bytes(1, "big"))
        caller.patcher.dol.data.seek(0x290)
        caller.patcher.dol.data.write(seed_options.get("experience_multiplier", 1).to_bytes(2, "big"))
        # Mario's hat and pants colours (APSettings 0x74 hat RGB, 0x77 pants RGB, 0x7A flags: 1 hat, 2 pants)
        hat, pants = seed_options.get("mario_hat_color"), seed_options.get("mario_pants_color")
        caller.patcher.dol.data.seek(0x294)
        caller.patcher.dol.data.write(bytes(hat or (0, 0, 0)) + bytes(pants or (0, 0, 0))
                                      + bytes(((1 if hat else 0) | (2 if pants else 0),)))
        # APSettings 0x7C-0x80 (appended after the colours): tattle keeps the turn, no coins dropped after fleeing,
        # Bump/First Attack in the Pit, Tube Mode without Paper Mode, faster Mario
        caller.patcher.dol.data.seek(0x29C)
        caller.patcher.dol.data.write(bytes((seed_options.get("tattle_keeps_turn", 0),
                                             seed_options.get("keep_coins_when_fleeing", 0),
                                             seed_options.get("pit_bump_attack", 0),
                                             seed_options.get("tube_without_paper", 0),
                                             seed_options.get("faster_mario", 0))))
        # After APSettings (0x84 bytes from 0x220): the client's main.dol symbols as this build placed them, so a
        # client from another apworld build still finds them on this disc (dol_symbols.client_table)
        caller.patcher.dol.data.seek(CLIENT_TABLE_OFFSET)
        caller.patcher.dol.data.write(client_table(caller.game_version))
        caller.patcher.dol.data.seek(0x260)
        caller.patcher.dol.data.write(yoshi_name_bytes(seed_options.get("yoshi_name", "Yoshi"), caller.game_version)
                                      + b"\x00")
        caller.patcher.dol.data.seek(0x292)  # APSettings.startingCoins (stg0_00_init reads it)
        caller.patcher.dol.data.write(int.to_bytes(seed_options.get("starting_coins", 100), 2, "big"))
        # No REL loader (US.bin at 0x1888 + branch at 0x6CE38) any more: the mod is part of main.dol
        # and marioStInit calls it directly (patch_dol).
        # Heap sizes: the decomp's size_table (memory.c, AP_MOD), for the console's 24 MB. Dolphin runs
        # with its memory override off (TTYDClient applies the game settings).
        # Keep every AP-priced shop item's SELL price under its shop buy price
        # (vanilla dishes sell for up to 150, and consumables/badges can be
        # infinitely repurchasable depending on shop_purchase_limit). Same curve
        # the badges use in vanilla: sell = buy // 2 — and never RAISE a vanilla
        # sell price, so cheap items keep their vanilla values.
        item_table_offset = dol_offset(caller, "itemDataTable")  # itemDataTable, 339 x 0x28
        rom_buy_prices = {}
        for ap_id, buy_price in item_prices.items():
            data = items_by_id.get(ap_id)
            if data is None:
                continue
            if not (0x80 <= data.rom_id <= 0x148):  # sellable range: consumables/recipes/badges
                continue
            rom_buy_prices[data.rom_id] = min(buy_price, rom_buy_prices.get(data.rom_id, buy_price))
        for rom_id, buy_price in rom_buy_prices.items():
            sell_offset = item_table_offset + rom_id * 0x28 + 0x1A
            caller.patcher.dol.data.seek(sell_offset)
            vanilla_sell = int.from_bytes(caller.patcher.dol.data.read(2), "big")
            new_sell = max(1, min(vanilla_sell, buy_price // 2))
            if new_sell < vanilla_sell:
                caller.patcher.dol.data.seek(sell_offset)
                caller.patcher.dol.data.write(new_sell.to_bytes(2, "big"))
        caller.patcher.iso.add_new_directory("files/mod")
        # The mod is in main.dol and its changes to each area are built into the area RELs
        # (data/rel_patches); the unit packs below are the only RELs it loads itself.
        # Battle units: one small REL per unit family (and per area variant), built from the decomp
        # (ttyd-decomp ap/tools/unit_packs.py). Every battle's units come from them: the area RELs no
        # longer carry their own. The mod loads a battle's packs when it starts and frees them after.
        # Each pack ships as a bsdiff4 patch against the disc REL of its area (data/units/index.json:
        # pack -> {"base": <area>, "sha1": <that disc REL's SHA-1>}), rebuilt here from the player's disc.
        caller.patcher.iso.add_new_directory("files/mod/units")
        unit_index = json.loads(version_data(caller, "units/index.json"))
        bases = {}
        for index in range(UNIT_PACK_COUNT):
            name = f"pack{index:03d}.rel"
            entry = unit_index[name]
            base = entry["base"]
            if base not in bases:  # read_file_data reads the disc itself, not the patched RELs
                stream = caller.patcher.iso.read_file_data(f"files/rel/{base}.rel")
                stream.seek(0)
                bases[base] = stream.read()
                if hashlib.sha1(bases[base]).hexdigest() != entry["sha1"]:
                    raise Exception(f"files/rel/{base}.rel is not the original "
                                    f"{VERSION_NAMES[caller.game_version]} file; patch a clean Paper Mario: "
                                    f"The Thousand-Year Door ({VERSION_NAMES[caller.game_version]}) image.")
            pack = bsdiff4.patch(bases[base], version_data(caller, f"units/{name}.bsdiff4"))
            caller.patcher.iso.add_new_file(f"files/mod/units/{name}", io.BytesIO(pack))
        caller.patcher.iso.add_new_file("files/mod/enemies.bin", io.BytesIO(caller.get_file("enemies.bin")))
        caller.patcher.iso.add_new_file("files/mod/bosses.bin", io.BytesIO(caller.get_file("bosses.bin")))
        caller.patcher.iso.add_new_file("files/mod/tracker.bin", io.BytesIO(caller.get_file("tracker.bin")))
        def pad32(data: bytes) -> bytes:
            # msgLoad reads these off disc with 32-byte DVD granularity.
            return data + b'\x00' * (-len(data) % 32)

        # every language's message folder (US: msg/US; Europe: msg/US, DE, FR, SP, IT): the game reads the mod's
        # tables from the folder of the language it's set to. English text in each until there are translations
        if caller.game_version == "G8MJ01":
            # Japan: one flat msg/ folder, the Japanese text (data/mod_jp.txt, cp932) and the descriptions converted
            caller.patcher.iso.add_new_file("files/msg/mod.txt",
                                            io.BytesIO(pad32(pkgutil.get_data(__name__, "data/mod_jp.txt"))))
            caller.patcher.iso.add_new_file("files/msg/desc.txt",
                                            io.BytesIO(pad32(jp_desc(caller.get_file("desc.txt")))))
        else:
            mod_txt = pad32(pkgutil.get_data(__name__, f"data/mod.txt"))
            desc_txt = pad32(caller.get_file("desc.txt"))
            for folder in msg_folders(caller):
                caller.patcher.iso.add_new_file(f"files/msg/{folder}/mod.txt", io.BytesIO(mod_txt))
                caller.patcher.iso.add_new_file(f"files/msg/{folder}/desc.txt", io.BytesIO(desc_txt))



    @staticmethod
    def close_iso(caller: "TTYDProcedurePatch") -> None:
        for rel in caller.patcher.rels.keys():
            if rel in NEW_RELS:
                caller.patcher.iso.add_new_file(get_rel_path(rel), caller.patcher.rels[rel])
            else:
                caller.patcher.iso.changed_files[get_rel_path(rel)] = caller.patcher.rels[rel]
        caller.patcher.iso.changed_files["sys/main.dol"] = caller.patcher.dol.data
        for _,_ in caller.patcher.iso.export_disc_to_iso_with_changed_files(caller.file_path):
            continue

    @staticmethod
    def patch_icon(caller: "TTYDProcedurePatch") -> None:
        # Japan's icon files have fewer icons than US's (and Europe's, the same files) and its disc has only w/jp/win.tpl:
        # data/G8MJ01 has its own patches (the same AP icons and tracker markers appended)
        own = caller.game_version == "G8MJ01"
        icon_patch = version_data(caller, "icon.bsdiff4") if own else pkgutil.get_data(__name__, "data/icon.bsdiff4")
        bin_patch = version_data(caller, "icon_bin.bsdiff4") if own else pkgutil.get_data(__name__, "data/icon_bin.bsdiff4")
        icon_file = caller.patcher.iso.read_file_data("files/icon.tpl")
        bin_file = caller.patcher.iso.read_file_data("files/icon.bin")
        icon_file.seek(0)
        original_icon_data = icon_file.read()
        bin_file.seek(0)
        original_bin_data = bin_file.read()
        patched_icon_data = bsdiff4.patch(original_icon_data, icon_patch)
        patched_bin_data = bsdiff4.patch(original_bin_data, bin_patch)
        new_icon_file = io.BytesIO(patched_icon_data)
        new_bin_file = io.BytesIO(patched_bin_data)
        caller.patcher.iso.changed_files["files/icon.tpl"] = new_icon_file
        caller.patcher.iso.changed_files["files/icon.bin"] = new_bin_file

        # win.tpl: append tracker map-marker recolors (193 blink-red, 194 node-red,
        # 195 blink-green, 196 node-green). The mod's mapGX patches index these.
        if own:
            win_file = caller.patcher.iso.read_file_data("files/w/jp/win.tpl")
            win_file.seek(0)
            caller.patcher.iso.changed_files["files/w/jp/win.tpl"] = io.BytesIO(
                bsdiff4.patch(win_file.read(), version_data(caller, "win.bsdiff4")))
            return
        win_patch = pkgutil.get_data(__name__, f"data/win.bsdiff4")
        win_file = caller.patcher.iso.read_file_data("files/w/us/win.tpl")
        win_file.seek(0)
        vanilla_us = win_file.read()
        patched_win_data = bsdiff4.patch(vanilla_us, win_patch)
        caller.patcher.iso.changed_files["files/w/us/win.tpl"] = io.BytesIO(patched_win_data)
        # the other languages' win.tpl (Europe: w/fr, ge, it, sp, jp): the same marker images appended to their own
        first = struct.unpack_from(">I", vanilla_us, 4)[0]
        for path in disc_paths(caller, "files/w/"):
            if path.endswith("/win.tpl") and path != "files/w/us/win.tpl":
                lang = caller.patcher.iso.read_file_data(path)
                lang.seek(0)
                caller.patcher.iso.changed_files[path] = io.BytesIO(
                    tpl_append_images(lang.read(), patched_win_data, first))


    # Area RELs rebuilt from the decomp (ttyd-decomp, branch ap-mod; the subrels' script patches are
    # ported into the area sources) ship as bsdiff4 patches against the disc's files;
    # json/locations.json holds the item offsets of the rebuilt RELs, so this runs before
    # patch_items. data/rel_patches/index.json: area -> SHA-1 of the original US file the patch
    # applies to; a REL the build adds (NEW_RELS, an area split in two) maps to {"base": <disc
    # REL it's patched from>, "sha1": ...} and is added to the ISO.
    @staticmethod
    def patch_rels(caller: "TTYDProcedurePatch") -> None:
        index = json.loads(version_data(caller, "rel_patches/index.json"))
        originals = {}
        for rel, stream in caller.patcher.rels.items():
            stream.seek(0)
            originals[rel.value] = stream.read()
        known = {r.value for r in Rels}
        for name, entry in index.items():
            base = entry["base"] if isinstance(entry, dict) else name
            vanilla_sha1 = entry["sha1"] if isinstance(entry, dict) else entry
            if base not in originals:  # a disc REL Rels doesn't list (Europe's dig, qiz, tst)
                stream = caller.patcher.iso.read_file_data(f"files/rel/{base}.rel")
                stream.seek(0)
                originals[base] = stream.read()
            original = originals[base]
            if hashlib.sha1(original).hexdigest() != vanilla_sha1:
                raise Exception(f"files/rel/{base}.rel is not the original {VERSION_NAMES[caller.game_version]} file; "
                                f"patch a clean Paper Mario: The Thousand-Year Door ({VERSION_NAMES[caller.game_version]}) "
                                f"image.")
            patched = io.BytesIO(bsdiff4.patch(original, version_data(caller, f"rel_patches/{name}.rel.bsdiff4")))
            if name in known:
                caller.patcher.rels[Rels(name)] = patched
            else:  # every REL addresses the rebuilt main.dol: these must be the rebuilt ones too
                caller.patcher.iso.changed_files[f"files/rel/{name}.rel"] = patched

    @staticmethod
    def patch_items(caller: "TTYDProcedurePatch") -> None:
        from CommonClient import logger
        locations: Dict[str, Tuple] = json.loads(caller.get_file(f"locations.json").decode("utf-8"))
        seed_options = json.loads(caller.get_file("options.json").decode("utf-8"))
        written = set()
        # the disc's version's item offsets (names, ids and logic are every version's)
        locationName_to_data = version_locations(caller.game_version)

        def write_item(rel: Rels, data: LocationData, index: int, offset: int, rom_id: int) -> None:
            # The offsets come from the build (ttyd-decomp ap/tools/item_anchors.py), with the word the
            # unpatched file holds there: a mismatch means json/locations.json and data/rel_patches are
            # from different builds, and writing would corrupt a script, so stop instead.
            stream = caller.patcher.rels[rel]
            expect = data.expect[index] if index < len(data.expect) else None
            if expect is not None and (rel, offset) not in written:
                stream.seek(offset)
                found = int.from_bytes(stream.read(4), "big")
                if found != expect:
                    raise Exception(f"{data.name}: {get_rel_path(rel)} holds 0x{found:08X} at 0x{offset:X}, not the "
                                    f"expected 0x{expect:08X}; json/locations.json does not match data/rel_patches "
                                    f"(regenerate it with ttyd-decomp ap/tools/item_anchors.py resolve)")
            written.add((rel, offset))
            stream.seek(offset)
            stream.write(rom_id.to_bytes(4, "big"))

        for location_name, (item_id, player, shop_price) in locations.items():
            data = locationName_to_data.get(location_name, None)
            if data is None:
                continue
            if data.offset or "Tattle" in location_name:
                if player != caller.player:
                    item_data = ItemData(id=0, item_name="", progression="filler", rom_id=0x71)
                    rom_id = item_data.rom_id
                else:
                    item_data = items_by_id.get(item_id, ItemData(id=0, item_name="", progression="filler", rom_id=0x0))
                    rom_id = item_data.rom_id
                    if seed_options.get("remote_items", 0) == 1 and rom_id != 0:
                        is_shop = data.id in shop_items
                        repurchasable = is_shop and _is_infinitely_repurchasable(
                            rom_id,
                            seed_options.get("shop_purchase_limit", _SHOP_LIMIT_CONSUMABLES),
                            item_data.progression)
                        if not repurchasable:
                            rom_id = 0x71
                if rom_id == 0:
                    logger.error(f"Item {item_data.item_name} not found in item_type_dict")
                if data.rel == Rels.dol:
                    if "Tattle" in location_name:
                        for unit_id in location_to_unit[location_table[location_name]]:
                            logger.info(f"Writing Tattle item {item_data.item_name} to unit {unit_id}")
                            caller.patcher.dol.data.seek(0xB00 + ((unit_id - 1) * 2))
                            caller.patcher.dol.data.write(rom_id.to_bytes(2, "big"))
                        continue
                    if "Dazzle" in location_name or "Battle Trunks" in location_name or ": Cook " in location_name:
                        caller.patcher.dol.data.seek(data.offset[0])
                        caller.patcher.dol.data.write(rom_id.to_bytes(2, "big"))
                else:
                    for i, offset in enumerate(data.offset):
                        # each offset in its own file (locations.json "files"), else all in data.rel
                        rel = data.files[i] if data.files else data.rel
                        if not data.files and "30 Coins" in data.name and i == 1:
                            rel = Rels.pik
                        write_item(rel, data, i, offset, rom_id)
                        if data.id in shop_items:
                            caller.patcher.rels[rel].seek(offset + 4)
                            if rom_id == 0x71:
                                caller.patcher.rels[rel].write(int.to_bytes(20, 4, "big"))
                            else:
                                caller.patcher.rels[rel].write(int.to_bytes(shop_price, 4, "big"))

        try:
            fallback_locations: Dict[str, int] = json.loads(caller.get_file("fallback_locations.json").decode("utf-8"))
        except KeyError:
            fallback_locations = {}
        for location_name, item_id in fallback_locations.items():
            data = locationName_to_data.get(location_name, None)
            if data is None or not data.offset:
                continue
            item_data = items_by_id.get(item_id)
            if item_data is None:
                continue
            rom_id = item_data.rom_id
            if data.rel == Rels.dol:
                if "Dazzle" in location_name or "Battle Trunks" in location_name or ": Cook " in location_name:
                    caller.patcher.dol.data.seek(data.offset[0])
                    caller.patcher.dol.data.write(rom_id.to_bytes(2, "big"))
            else:
                for i, offset in enumerate(data.offset):
                    rel = data.files[i] if data.files else (Rels.pik if "30 Coins" in data.name and i == 1 else data.rel)
                    write_item(rel, data, i, offset, rom_id)

_VERSION_LOCATIONS: Dict[str, Dict[str, LocationData]] = {}


def version_locations(version: str) -> Dict[str, LocationData]:
    """Location name -> LocationData with version's offsets (json/locations.json for US,
    json/locations_<id>.json for the others). The locations with no file offsets (json/tattles.json, whose items
    go to the table at main.dol 0xB00, and the Shadow Queen) are the same on every release and come from the
    shared table; without them EU and JP got no tattle items at all."""
    shared = globals()["locationName_to_data"]
    if version == "G8ME01":
        return shared
    if version not in _VERSION_LOCATIONS:
        raw = json.loads(pkgutil.get_data(__name__, f"json/locations_{version}.json").decode("utf-8"))
        table = {d["name"]: LocationData(**d) for d in raw}
        for name, data in shared.items():
            if name not in table and not data.offset:
                table[name] = data
        _VERSION_LOCATIONS[version] = table
    return _VERSION_LOCATIONS[version]


def get_rel_path(rel: Rels):
    return f'files/rel/{rel.value}.rel'


class TTYDProcedurePatch(APProcedurePatch, APTokenMixin):
    game = "Paper Mario: The Thousand-Year Door"
    hash = "4b1a5897d89d9e74ec7f630eefdfd435"
    patch_file_ending = ".apttyd"
    result_file_ending = ".iso"
    file_path: str = ""
    patcher: "TTYDPatcher"
    game_version: str = "G8ME01"  # the disc's release, set by patch_dol from its main.dol (not "version": the container's)

    procedure = [
        ("patch_dol", []),
        ("patch_mod", []),
        ("patch_icon", []),
        ("patch_rels", []),
        ("patch_items", []),
        ("close_iso", [])
    ]

    def patch(self, target) -> None:
        self.patcher = TTYDPatcher()
        self.file_path = target
        self.read()
        patch_extender = AutoPatchExtensionRegister.get_handler(self.game)
        assert not isinstance(self.procedure, str), f"{type(self)} must define procedures"
        for step, args in self.procedure:
            if isinstance(patch_extender, list):
                extension = next((item for item in [getattr(extender, step, None) for extender in patch_extender]
                                  if item is not None), None)
            else:
                extension = getattr(patch_extender, step, None)
            if extension is not None:
                extension(self, *args)

def write_files(world: "TTYDWorld", patch: TTYDProcedurePatch) -> None:
    manifest_data = pkgutil.get_data(__name__, "archipelago.json")
    if manifest_data is None:
        raise Exception("TTYD APWorld is missing manifest file (archipelago.json)")
    manifest = json.loads(manifest_data.decode("utf-8"))
    world_version = manifest.get("world_version")
    if world_version is None:
        raise Exception("TTYD APWorld manifest is missing world_version")

    options_dict = {
        "world_version": world_version,
        "seed": world.multiworld.seed,
        "seed_name": world.multiworld.seed_name,
        # Recorded at GENERATION time (not patch time, which runs on the player's machine
        # and could be forged by pre-setting the clock): the mod dirties runs whose RTC
        # reads earlier than this.
        "generation_time": int(time.time()),
        # RTA timer + credits results display gate (mod-side, intentionally not a yaml option).
        # Off for normal seeds; the website's daily/weekly/monthly race seeds enable it by
        # rewriting options.json inside the patch file it serves.
        "rta_timer": 0,
        "player": world.player,
        "player_name": world.multiworld.player_name[world.player],
        "yoshi_name": world.options.yoshi_name.value,
        "yoshi_color": world.options.yoshi_color.value,
        "mario_hat_color": parse_mario_color(world.options.mario_hat_color.value, world.random),
        "mario_pants_color": parse_mario_color(world.options.mario_pants_color.value, world.random),
        "starting_partner": world.options.starting_partner.value,
        "palace_stars": world.options.palace_stars.value,
        "goal_stars": world.options.goal_stars.value,
        "starting_coins": world.options.starting_coins.value,
        "palace_skip": world.options.palace_skip.value,
        "westside": world.options.open_westside.value,
        "peekaboo": world.options.permanent_peekaboo.value,
        "intermissions": world.options.disable_intermissions.value,
        "starting_hp": world.options.starting_hp.value,
        "starting_fp": world.options.starting_fp.value,
        "starting_bp": world.options.starting_bp.value,
        "full_run_bar": world.options.full_run_bar.value,
        "required_chapters": world.required_chapters,
        "tattlesanity": world.options.tattlesanity.value,
        "fast_travel": world.options.fast_travel.value,
        "in_game_tracker": world.options.in_game_tracker.value,
        "panel_hints": world.options.panel_hints.value,
        "mirror_mode": world.options.mirror_mode.value,
        "succeed_conditions": world.options.succeed_conditions.value,
        "cutscene_skip": world.options.cutscene_skip.value,
        # Patch-file key kept as-is so existing patches and the browser patcher still read it
        "experience_multiplier": world.options.experience_percentage.value,
        "starting_level": world.options.starting_level.value,
        "first_attack": world.options.first_attack.value,
        "music": world.options.music_settings.value,
        "block_visibility": world.options.block_visibility.value,
        "goal": world.options.goal.value,
        "star_shuffle": world.options.star_shuffle.value,
        "dazzle_rewards": world.options.dazzle_rewards.value,
        "shop_purchase_limit": world.options.shop_purchase_limit.value,
        "grubba_bribe_direction": world.options.grubba_bribe_direction.value,
        "grubba_bribe_cost": world.options.grubba_bribe_cost.value,
        "blue_pipe_toggle": world.options.blue_pipe_toggle.value,
        "enemy_randomizer": world.options.enemy_randomizer.value,
        "enemy_formations": world.options.enemy_formations.value,
        "boss_randomizer": world.options.boss_randomizer.value,
        "boss_stat_scaling": world.options.boss_stat_scaling.value,
        "boss_scaling_nerfs": world.options.boss_scaling_nerfs.value,
        "cooksanity": world.options.cooksanity.value,
        "goal_recipes_range": world.options.goal_recipes_range.value,
        "epilogue_skip": world.options.epilogue_skip.value,
        "enemy_stat_scaling": world.options.enemy_stat_scaling.value,
        "badge_bp": world.options.badge_bp.value,
        "badge_fp": world.options.badge_fp.value,
        "partner_fp": world.options.partner_fp.value,
        "remote_items": world.options.remote_items.value,
        "moon_speed": world.options.moon_speed.value,
        "troubles": world.options.troublesanity.value,
        "tattle_keeps_turn": world.options.tattle_keeps_turn.value,
        "keep_coins_when_fleeing": world.options.keep_coins_when_fleeing.value,
        "pit_bump_attack": world.options.pit_bump_attack.value,
        "tube_without_paper": world.options.tube_without_paper.value,
        "faster_mario": world.options.faster_mario.value,
    }

    buffer = io.BytesIO()
    if world.options.shopsanity:
        for i in range(len(shop_items)):
            location = world.get_location(location_id_to_name[shop_items[i]])
            player_name = sanitize_string(world.multiworld.player_name[location.item.player]) if location.item is not None else "Unknown Player"
            item_name = sanitize_string(location.item.name)
            buffer.write(f"ap_{shop_names[i // 6]}_{i % 6}".encode('utf-8'))
            buffer.write(b'\x00')
            buffer.write(f"{player_name}'s\n<col {classification_to_color(location.item.classification)}ff>{item_name}</col>".encode('utf-8'))
            buffer.write(b'\x00')
    buffer.write(b'\x00')  # null terminator for the end of the table

    enemy_buffer = io.BytesIO()
    encounters = world.encounters
    enemy_buffer.write(struct.pack(">H", len(encounters)))
    for entry in encounters:
        ids = entry.enemy_ids
        enemy_buffer.write(struct.pack("B", len(ids)))
        for eid in ids:
            enemy_buffer.write(struct.pack("B", eid))

    if (world.options.enemy_formations == EnemyFormations.option_singular
            and world.options.enemy_randomizer != EnemyRandomizer.option_vanilla):
        # Optional trailer: vanilla stat-template source for each formation.
        # Keeping the original lineup table intact preserves older mod readers.
        first_formations = {(entry.rel, entry.formation_group): index
                            for index, entry in enumerate(encounters) if entry.formation == 1}
        enemy_buffer.write(b"EFM1")
        for entry in encounters:
            source = first_formations[(entry.rel, entry.formation_group)]
            enemy_buffer.write(struct.pack(">H", source))

    boss_buffer = io.BytesIO()
    bosses = world.bosses
    boss_buffer.write(struct.pack(">H", len(bosses)))
    for entry in bosses:
        ids = entry.enemy_ids
        boss_buffer.write(struct.pack("B", len(ids)))
        for eid in ids:
            boss_buffer.write(struct.pack("B", eid))

    # Grow in 0x1000 steps: fixed-size padding went negative past 0x1000 and
    # silently wrote the file unaligned (msgLoad/DVDRead needs 32-byte lengths).
    desc_data = buffer.getvalue()
    padded_size = max(0x1000, -(-len(desc_data) // 0x1000) * 0x1000)
    patch.write_file("desc.txt", desc_data + b'\x00' * (padded_size - len(desc_data)))

    # The mod loads these with DVDRead, whose length is rounded up to the 32-byte
    # DVD granularity. Unpadded (bosses.bin is ~50 bytes) the read runs past the
    # end of the file — and past the end of the ISO for the last files placed —
    # failing the read in Dolphin ("The disc could not be read").
    def pad_dvd(data: bytes, align: int = 32) -> bytes:
        return data + b'\x00' * (-len(data) % align)

    patch.write_file("options.json", json.dumps(options_dict).encode("UTF-8"))
    patch.write_file(f"locations.json", json.dumps(locations_to_dict(world.multiworld.get_locations(world.player))).encode("UTF-8"))
    # Every disabled location falls back to its vanilla item in the ROM;
    # explicit rom_fallback_locations entries take precedence.
    fallback_locations = dict(world.rom_fallback_locations)
    for location_name in world.disabled_locations:
        if location_name in fallback_locations:
            continue
        data = locationName_to_data.get(location_name)
        if data is None or not data.offset or not data.vanilla_item:
            continue
        fallback_locations[location_name] = data.vanilla_item
    patch.write_file("fallback_locations.json", json.dumps(fallback_locations).encode("UTF-8"))
    patch.write_file("enemies.bin", pad_dvd(enemy_buffer.getvalue()))
    patch.write_file("bosses.bin", pad_dvd(boss_buffer.getvalue()))

    from .Tracker import build_tracker_bin
    patch.write_file("tracker.bin", pad_dvd(build_tracker_bin(world)))

def classification_to_color(classification: ItemClassification = ItemClassification.filler) -> str:
    if classification & ItemClassification.progression:
        return "6838c6"
    elif classification & ItemClassification.trap:
        return "b1130f"
    elif classification & ItemClassification.useful:
        return "3d4f84"
    else:
        return "005858"


def locations_to_dict(locations: Iterable[Location]) -> Dict[str, Tuple]:
    result = {}
    for location in locations:
        if location.address is None:
            continue
        if location.item is not None:
            item_code = location.item.code
            item_player = location.item.player
            # Add shop price if this location is a shop item
            is_shop = locationName_to_data[location.name].id in shop_items
            shop_price = item_prices.get(item_code, 10) if is_shop else 10
            result[location.name] = (item_code, item_player, shop_price)
        else:
            result[location.name] = (0, 0, 0)
    return result

# Yoshi's name is drawn with the game's message font, so a '<' starts a message command: one with no closing '>'
# (a "<3") makes msgGetCommand return NULL and FontGetMessageWidth crash on the party menu. The font has no '<' or
# '>' glyphs anyway. The name lives in a 16-byte pouch field (pouchSetYoshiName's strcpy).
YOSHI_NAME_MAX_CHARS = 8
YOSHI_NAME_MAX_BYTES = 15
# US/EU font (papermarioset_US/EU.bfn, CP-1252 positions): ASCII without '<' '>', and the accented letters and
# punctuation it draws as CP-1252 does. Its symbols sit on other CP-1252 slots: 0xD0 heart, 0xD8 note, 0xDE star.
_YOSHI_LATIN = set(" !\"#$%&'()*+,-./0123456789:;=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"
                   "‚„Œ‘’“”œ¡«»¿ÀÁÂÄÇÈÉÊËÌÍÎÏÑÒÓÔÖ×ÙÚÛÜßàáâäçèéêëìíîïñòóôöùúûü")
_YOSHI_LATIN_SYMBOLS = {"heart": b"\xD0", "note": b"\xD8", "star": b"\xDE"}
# JP font (papermarioset_JPN.bfn, Shift-JIS): no heart, so a heart becomes its note
_YOSHI_JP_SYMBOLS = {"heart": "♪".encode("shift_jis"), "note": "♪".encode("shift_jis"),
                     "star": "☆".encode("shift_jis")}
_YOSHI_JP_KANA = set(chr(c) for c in list(range(0x3041, 0x3094)) + list(range(0x30A1, 0x30F5)) + [0x30FC]) \
    - set("ゎゐゑヮヰヱ")
_YOSHI_SYMBOL_CHARS = {"♥": "heart", "♡": "heart", "❤": "heart", "💕": "heart", "💖": "heart", "💗": "heart",
                       "♪": "note", "♫": "note", "☆": "star", "★": "star"}


def yoshi_name_bytes(name: str, game_version: str) -> bytes:
    """Yoshi's name as the game's font draws it (without the terminator): "<3" and heart characters become the
    font's heart, characters it can't draw are dropped, and an empty result falls back to "Yoshi"."""
    jp = game_version == "G8MJ01"
    symbols = _YOSHI_JP_SYMBOLS if jp else _YOSHI_LATIN_SYMBOLS
    out = []
    i = 0
    while i < len(name):
        if name.startswith("<3", i):
            out.append(symbols["heart"])
            i += 2
            continue
        ch = name[i]
        i += 1
        if ch in _YOSHI_SYMBOL_CHARS:
            out.append(symbols[_YOSHI_SYMBOL_CHARS[ch]])
        elif jp and (ch.isascii() and ch in _YOSHI_LATIN or ch in _YOSHI_JP_KANA):
            out.append(ch.encode("shift_jis"))
        elif not jp and ch in _YOSHI_LATIN:
            out.append(ch.encode("cp1252"))
    result = b""
    for chars, piece in enumerate(out):
        if chars >= YOSHI_NAME_MAX_CHARS or len(result) + len(piece) > YOSHI_NAME_MAX_BYTES:
            break
        result += piece
    if not result.strip(b" "):
        return b"Yoshi"
    return result


def sanitize_string(input_string) -> str:
    input_string = input_string.replace('\\', '\\\\') # Use the built in heart symbol and make sure escape sequences don't happen
    allowed_chars = ' !"#$%&\'()=~|-^\\[]P{};:+*/?_,.@`abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789‘’‚“”„Œœ¡¤ª«²³º»¼½¾¿ÀÁÂÄÇÈÉÊËÌÍÎÏÐÑÒÓÔÖ×ØÙÚÛÜÞßàáâäçèéêëìíîïñòóôöùúûü'
    filtered_chars = [char for char in input_string if char in allowed_chars]
    return "".join(filtered_chars)
