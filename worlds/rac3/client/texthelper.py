"""This module contains functions for processing the message displayed when sending items"""

from typing import TYPE_CHECKING

import unicodedata

from BaseClasses import ItemClassification
from NetUtils import NetworkItem
from worlds.rac3.constants.galactic_map import RAC3GALACTICMAP
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.messages.text_format import RAC3TEXTFORMATBYTE
from worlds.rac3.constants.messages.text_strings import RAC3TEXTFORMATSTRING

if TYPE_CHECKING:
    from worlds.rac3.client.client import Rac3Context


def colorize_item_name(item_name: str, item_flags: int) -> str:
    """Function to colorize the item name"""
    color = RAC3TEXTFORMATSTRING.WHITE  # Filler / Trap = White
    if item_flags & ItemClassification.progression:
        color = RAC3TEXTFORMATSTRING.MAGENTA  # Progression = Magenta
    elif item_flags & ItemClassification.useful:
        color = RAC3TEXTFORMATSTRING.BLUE  # Useful = Blue
    return f"{color}{item_name}{RAC3TEXTFORMATSTRING.NORMAL}"


def get_sent_item_message(ctx: "Rac3Context", net_item: NetworkItem, player_name_after: bool = False) -> str:
    """Returns the pop-up message to be displayed in game, given the item just collected"""
    item_name = colorize_item_name(ctx.item_names.lookup_in_slot(net_item.item, net_item.player), net_item.flags)
    location_name = ctx.location_names.lookup_in_slot(net_item.location, net_item.player)

    if ctx.slot == net_item.player:
        # Item is ours, no need to specify player name
        return f"Found {item_name} at {location_name}"
    # Item belongs to someone else, give their name
    player_name = ctx.player_names.get(net_item.player, "???")
    if player_name_after:
        return f"Sent {item_name} to {RAC3TEXTFORMATSTRING.GREEN}{player_name}"
    return f"Sent {player_name}'s {item_name}"


def normalize_game_text(text: str, extended: bool) -> str:
    """Keep supported characters, using ASCII equivalents or '?' for unsupported ones."""
    if text.isascii():
        return text

    return "".join(
        char if char.isascii() or (extended and char in EXTENDED_CHARACTER_SET)
        else unicodedata.normalize("NFKD", char).encode("ascii", "ignore").decode("ascii") or "?"
        for char in unicodedata.normalize("NFC", text)
    )


def format_planet_location_counts(checked: int, total: int, groups: list[tuple[str, int, int]],
                                  in_logic: int | None = None) -> tuple[str, float]:
    """Wrap counts at the panel width and scroll extra lines at a readable scale."""
    normal = chr(RAC3TEXTFORMATBYTE.NORMAL)
    green = chr(RAC3TEXTFORMATBYTE.GREEN)
    white = chr(RAC3TEXTFORMATBYTE.WHITE)
    parts = [f"{normal}Total: {green if checked == total else white}{checked}/{total}"]
    if in_logic is not None:
        parts.append(f"{normal}In Logic: {green if in_logic else white}{in_logic}")
    for name, collected, available in groups:
        if available:
            color = green if collected == available else white
            parts.append(f"{normal}{name}: {color}{collected}/{available}")
    widths = [sum(TEXT_BYTE_TO_EXPECTED_WIDTH[ord(char)] for char in part) for part in parts]
    space_width = TEXT_BYTE_TO_EXPECTED_WIDTH[ord(" ")]
    line_width = RAC3GALACTICMAP.TEXT_LINE_WIDTH
    # Keep whole categories together so the game never wraps a fraction at the slash.
    lines = []
    line = []
    width = 0
    for part, part_width in zip(parts, widths):
        if line and width + space_width + part_width > line_width:
            lines.append(" ".join(line))
            line = []
            width = 0
        if line:
            width += space_width
        line.append(part)
        width += part_width
    lines.append(" ".join(line))
    return "\x01".join(lines), min(1.0, line_width / max(widths))


# Font 1 base glyph advances at scale 1.0. Use NTSC-U/PAL values where NTSC-J differs.
TEXT_BYTE_TO_EXPECTED_WIDTH = {
    0x00: 0,  # Null terminator
    0x01: 0,  # Newline
    0x02: 0,  # Carriage return
    0x03: 0,  # Tab
    0x04: 0,  # Backspace
    0x05: 0,  # Form feed
    0x06: 0,  # Vertical tab
    0x07: 0,  # Bell
    0x08: 0,  # Default Text Color Byte
    0x09: 0,  # Blue Color Byte
    0x0A: 0,  # Green Color Byte
    0x0B: 0,  # Magenta Color Byte
    0x0C: 0,  # White Color Byte
    0x0D: 0,  # Black Color Byte
    0x0E: 0,  # Unused Color Byte 1
    0x0F: 0,  # Unused Color Byte 2
    0x10: 16,  # Cross
    0x11: 16,  # Circle
    0x12: 16,  # Triangle
    0x13: 16,  # Square
    0x14: 32,  # L1
    0x15: 32,  # R1
    0x16: 32,  # L2
    0x17: 32,  # R2
    0x18: 32,  # L3
    0x19: 32,  # R3
    0x1A: 32,  # Select
    0x1B: 0,  # Nothing
    0x1C: 0,  # Nothing
    0x1D: 0,  # Nothing
    0x1E: 0,  # Nothing
    0x1F: 0,  # Nothing
    0x20: 4,  # Space
    0x21: 3,  # ! (thin)
    0x22: 6,  # "
    0x23: 9,  # #
    0x24: 10,  # $
    0x25: 13,  # %
    0x26: 11,  # &
    0x27: 3,  # ' (thin)
    0x28: 4,  # (
    0x29: 4,  # )
    0x2A: 7,  # *
    0x2B: 8,  # +
    0x2C: 3,  # , (thin)
    0x2D: 5,  # -
    0x2E: 3,  # . (thin)
    0x2F: 10,  # /
    0x30: 10,  # 0 (monospace)
    0x31: 10,  # 1 (monospace)
    0x32: 10,  # 2 (monospace)
    0x33: 10,  # 3 (monospace)
    0x34: 10,  # 4 (monospace)
    0x35: 10,  # 5 (monospace)
    0x36: 10,  # 6 (monospace)
    0x37: 10,  # 7 (monospace)
    0x38: 10,  # 8 (monospace)
    0x39: 10,  # 9 (monospace)
    0x3A: 3,  # : (thin)
    0x3B: 3,  # ; (thin)
    0x3C: 8,  # <
    0x3D: 8,  # =
    0x3E: 8,  # >
    0x3F: 8,  # ?
    0x40: 12,  # @ (wide)
    0x41: 11,  # A
    0x42: 9,  # B
    0x43: 9,  # C
    0x44: 10,  # D
    0x45: 8,  # E
    0x46: 8,  # F
    0x47: 10,  # G
    0x48: 9,  # H
    0x49: 3,  # I (thin)
    0x4A: 8,  # J
    0x4B: 10,  # K
    0x4C: 8,  # L
    0x4D: 13,  # M (wide)
    0x4E: 10,  # N
    0x4F: 10,  # O (wide)
    0x50: 9,  # P
    0x51: 11,  # Q (wide)
    0x52: 9,  # R
    0x53: 9,  # S
    0x54: 9,  # T
    0x55: 9,  # U
    0x56: 11,  # V
    0x57: 16,  # W (wide)
    0x58: 11,  # X
    0x59: 11,  # Y
    0x5A: 9,  # Z
    0x5B: 4,  # [
    0x5C: 6,  # \
    0x5D: 4,  # ]
    0x5E: 8,  # ^
    0x5F: 8,  # _
    0x60: 4,  # ` (thin)
    0x61: 8,  # a
    0x62: 8,  # b
    0x63: 8,  # c
    0x64: 8,  # d
    0x65: 8,  # e
    0x66: 6,  # f (thin)
    0x67: 8,  # g
    0x68: 8,  # h
    0x69: 3,  # i (thin)
    0x6A: 4,  # j (thin)
    0x6B: 8,  # k
    0x6C: 3,  # l (thin)
    0x6D: 12,  # m (wide)
    0x6E: 8,  # n
    0x6F: 8,  # o
    0x70: 8,  # p
    0x71: 8,  # q
    0x72: 7,  # r (thin)
    0x73: 8,  # s
    0x74: 7,  # t (thin)
    0x75: 8,  # u
    0x76: 8,  # v
    0x77: 12,  # w (wide)
    0x78: 8,  # x
    0x79: 8,  # y
    0x7A: 7,  # z
    0x7B: 5,  # {
    0x7C: 3,  # | (thin)
    0x7D: 5,  # }
    0x7E: 8,  # ~
    0x7F: 0,  # DEL
}
EXTENDED_CHARACTER_SET: dict[str, tuple[int, int]] = {
    "¡": (0x02, 3), "©": (0x03, 11), "«": (0x05, 7), "®": (0x06, 11), "»": (0x09, 7), "¿": (0x0A, 8),
    "À": (0x0B, 11), "Á": (0x0C, 11), "Â": (0x0D, 11), "Ä": (0x0E, 11), "Ç": (0x0F, 9),
    "È": (0x10, 8), "É": (0x11, 8), "Ê": (0x12, 8),
    "Ì": (0x13, 4), "Í": (0x14, 4), "Î": (0x15, 6), "Ï": (0x16, 6), "Ñ": (0x17, 10),
    "Ó": (0x18, 10), "Ô": (0x19, 10), "Ö": (0x1A, 10),
    "Ù": (0x1B, 9), "Ú": (0x1C, 9), "Û": (0x1D, 9), "Ü": (0x1E, 9), "ß": (0x1F, 8),
    "à": (0x20, 8), "á": (0x21, 8), "â": (0x22, 8), "ä": (0x23, 8), "ç": (0x24, 8),
    "è": (0x26, 8), "é": (0x27, 8), "ê": (0x28, 8), "ë": (0x29, 8),
    "ì": (0x2A, 4), "í": (0x2B, 4), "î": (0x2C, 6), "ï": (0x2D, 6), "ñ": (0x2E, 8),
    "ò": (0x2F, 8), "ó": (0x30, 8), "ô": (0x31, 8), "ö": (0x32, 8),
    "ù": (0x33, 8), "ú": (0x34, 8), "û": (0x35, 8), "ü": (0x36, 8),
    "Œ": (0x37, 15), "œ": (0x38, 13), "–": (0x39, 8), "‘": (0x3A, 3), "’": (0x3B, 3),
    "“": (0x3C, 6), "”": (0x3D, 6), "…": (0x3E, 12),
}

VENDOR_ITEM_NAME_TEXT_IDS: dict[str, int] = {
    RAC3ITEM.SHOCK_BLASTER: 0x0AA0,
    RAC3ITEM.NITRO_LAUNCHER: 0x00B9,
    RAC3ITEM.PLASMA_WHIP: 0x0AA2,
    RAC3ITEM.N60_STORM: 0x00B8,
    RAC3ITEM.INFECTOR: 0x0AA1,
    RAC3ITEM.SUCK_CANNON: 0x00C7,
    RAC3ITEM.SPITTING_HYDRA: 0x00C4,
    RAC3ITEM.AGENTS_OF_DOOM: 0x00C6,
    RAC3ITEM.FLUX_RIFLE: 0x0AA3,
    RAC3ITEM.LAVA_GUN: 0x0038,
    RAC3ITEM.MINI_TURRET: 0x003A,
    RAC3ITEM.ANNIHILATOR: 0x0AA8,
    RAC3ITEM.HOLO_SHIELD: 0x00C3,
    RAC3ITEM.DISC_BLADE: 0x00BA,
    RAC3ITEM.RIFT_INDUCER: 0x00C1,
    RAC3ITEM.QWACK_O_RAY: 0x00BF,
    RAC3ITEM.BOUNCER: 0x0060,
    RAC3ITEM.PLASMA_COIL: 0x0045,
    RAC3ITEM.SHIELD_CHARGER: 0x0049,
    RAC3ITEM.RY3N0: 0x00C0,
    RAC3ITEM.MAGNAPLATE: 0x13ED,
    RAC3ITEM.ADAMANTINE: 0x13EE,
    RAC3ITEM.AEGIS: 0x13EF,
    RAC3ITEM.INFERNOX: 0x13F0,
}

MEGA_VENDOR_NAME_TEXT_IDS: dict[str, int] = {
    RAC3ITEM.SHOCK_BLASTER: 0x0DB7,
    RAC3ITEM.NITRO_LAUNCHER: 0x0DBA,
    RAC3ITEM.N60_STORM: 0x0DBD,
    RAC3ITEM.PLASMA_WHIP: 0x0DC0,
    RAC3ITEM.INFECTOR: 0x0DC3,
    RAC3ITEM.SUCK_CANNON: 0x0DC6,
    RAC3ITEM.SPITTING_HYDRA: 0x0DC9,
    RAC3ITEM.AGENTS_OF_DOOM: 0x0DCC,
    RAC3ITEM.FLUX_RIFLE: 0x0DCF,
    RAC3ITEM.ANNIHILATOR: 0x0DD2,
    RAC3ITEM.HOLO_SHIELD: 0x0DD5,
    RAC3ITEM.DISC_BLADE: 0x0DD8,
    RAC3ITEM.RIFT_INDUCER: 0x0DDB,
    RAC3ITEM.QWACK_O_RAY: 0x0DDE,
    RAC3ITEM.MINI_TURRET: 0x0DE4,
    RAC3ITEM.LAVA_GUN: 0x0DE7,
    RAC3ITEM.SHIELD_CHARGER: 0x0DEA,
    RAC3ITEM.BOUNCER: 0x0DED,
    RAC3ITEM.PLASMA_COIL: 0x0DF0,
}
