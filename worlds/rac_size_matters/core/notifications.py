"""Native 0x90 colour codes for every in-game text that names an AP item or player."""

ITEM_COLOUR = 0x0D
TRAP_COLOUR = 0x03
PLAYER_COLOUR = 0x0B
_WHITE = b"\x90\x01"


def _clean(value, limit):
    value = "".join(c if 32 <= ord(c) < 127 else "?" for c in str(value))
    return value if len(value) <= limit else value[:limit - 3] + "..."


def item_text(item, trap=False, limit=32):
    return bytes((0x90, TRAP_COLOUR if trap else ITEM_COLOUR)) + _clean(item, limit).encode("ascii") + _WHITE


def player_text(player, limit=30):
    return bytes((0x90, PLAYER_COLOUR)) + _clean(player, limit).encode("ascii") + _WHITE


def receipt_text(item, sender, trap=False):
    return b"Received " + item_text(item, trap) + b"\nfrom " + player_text(sender) + b"\0"


def sent_text(item, receiver, trap=False):
    return b"Sent " + item_text(item, trap) + b"\nto " + player_text(receiver) + b"\0"
