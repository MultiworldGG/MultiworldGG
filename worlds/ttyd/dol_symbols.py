"""Addresses of main.dol symbols, for the patcher and the client.

main.dol is rebuilt from the decomp with the mod linked in, so code and data can sit at other
addresses than in the vanilla game (dead-stripping, other versions). Rom.py and the client use these
symbols plus offsets instead of fixed numbers. data/dol_symbols.json is generated from the build's
MarioSt.elf by ttyd-decomp ap/tools/dol_symbols.py (keys in ttyd-decomp ap/dol_symbols.keys).
"""

import json
import pkgutil
import struct
from typing import Union
import io

# Supported releases: game id -> its data directory (US's is data/ itself). ttyd-decomp ap/tools/ship.py --version
# writes each one's main.dol patch, REL patches, unit packs and symbols.
VERSIONS = {"G8ME01": "data", "G8MP01": "data/G8MP01", "G8MJ01": "data/G8MJ01"}
_TABLES = {}
_current = "G8ME01"

# The client's symbols, written into the patched main.dol right after APSettings (file offset 0x2A4, RAM 0x800032A4,
# zeros up to .init's code at 0x354): CLIENT_TABLE_MAGIC, then each key's u32 address in this order. The layout of
# main.dol moves with every build, so an installed apworld's own table only fits discs it patched itself; the
# client reads the disc's table instead (set_disc_table) and falls back to its own on discs patched before it.
CLIENT_TABLE_OFFSET = 0x2A4
CLIENT_TABLE_MAGIC = b"APSY"
CLIENT_TABLE_KEYS = ("marioSt", "psnd", "mario:mp", "animdrv:work")
CLIENT_TABLE_SIZE = 4 + 4 * len(CLIENT_TABLE_KEYS)
_disc_table = None


def client_table(version: str) -> bytes:
    """The bytes Rom.py writes at CLIENT_TABLE_OFFSET for version."""
    return CLIENT_TABLE_MAGIC + b"".join(struct.pack(">I", dol_addr(k, 0, version)) for k in CLIENT_TABLE_KEYS)


def set_disc_table(raw) -> bool:
    """Use the running disc's table (CLIENT_TABLE_SIZE bytes read from RAM 0x800032A4) for the current version;
    None or bytes without the magic: back to the installed table. True when the table in use changed."""
    global _disc_table
    table = None
    if raw and len(raw) >= CLIENT_TABLE_SIZE and raw[:4] == CLIENT_TABLE_MAGIC:
        values = struct.unpack(f">{len(CLIENT_TABLE_KEYS)}I", raw[4:CLIENT_TABLE_SIZE])
        if all(0x80000000 <= v < 0x81800000 for v in values):
            table = dict(zip(CLIENT_TABLE_KEYS, values))
    changed = table != _disc_table
    _disc_table = table
    return changed


def disc_table_in_use() -> bool:
    return _disc_table is not None


def _table(version: str) -> dict:
    if version not in _TABLES:
        raw = json.loads(pkgutil.get_data(__name__, f"{VERSIONS[version]}/dol_symbols.json").decode("utf-8"))
        _TABLES[version] = {key: int(value, 16) for key, value in raw["symbols"].items()}
    return _TABLES[version]


def set_version(version: str) -> None:
    """The release dol_addr answers for by default (the client sets it from the running game's id)."""
    global _current
    if version not in VERSIONS:
        raise ValueError(f"unsupported game version {version}")
    _current = version


def current_version() -> str:
    return _current


def dol_addr(key: str, offset: int = 0, version: str = None) -> int:
    """RAM address of a main.dol symbol ("name" for globals, "source:name" for statics) plus offset, in version
    (default: set_version's, US unless set). With no version given, the running disc's table (set_disc_table)
    wins for the keys it has."""
    if version is None and _disc_table is not None and key in _disc_table:
        return _disc_table[key] + offset
    return _table(version or _current)[key] + offset


def dol_file_offset(dol: Union[bytes, io.BytesIO], address: int) -> int:
    """File offset of a RAM address in a DOL image, from its section table."""
    if isinstance(dol, io.BytesIO):
        pos = dol.tell()
        dol.seek(0)
        header = dol.read(0x100)
        dol.seek(pos)
    else:
        header = dol[:0x100]
    offsets = struct.unpack_from(">18I", header, 0)
    addresses = struct.unpack_from(">18I", header, 0x48)
    sizes = struct.unpack_from(">18I", header, 0x90)
    for off, addr, size in zip(offsets, addresses, sizes):
        if size and addr <= address < addr + size:
            return off + address - addr
    raise ValueError(f"0x{address:08X} is in no section of main.dol")
