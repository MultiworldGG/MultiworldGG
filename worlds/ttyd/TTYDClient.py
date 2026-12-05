from . import TTYDPatcher
TTYDPatcher.setup_dme_path()
import dolphin_memory_engine_ttyd as dolphin
TTYDPatcher.dolphin = dolphin

import asyncio
import struct
import subprocess
import traceback
import typing
import re
import settings
import Patch
import Utils
from CommonClient import ClientCommandProcessor, get_base_parser, gui_enabled, logger, server_loop
from NetUtils import NetworkItem, ClientStatus
from . import Ghosts
from .Data import location_gsw_info, location_to_unit, GSWType, INGREDIENT_UNLOCK_FLAGS, SEED_OBFUSCATION_KEY
from .Items import items_by_id
from .dol_symbols import (dol_addr, set_version, current_version, VERSIONS, set_disc_table, disc_table_in_use,
                          CLIENT_TABLE_OFFSET, CLIENT_TABLE_SIZE)

from .ttyd_runtime import (
    _on_ghost_disconnect,
    _on_inbound_hit,
    _vlink_on_bounce,
    _vlink_send_part,
    vlink_force_presence,
    ttyd_ghost_sync_task,
)

apname = getattr(Utils, "instance_name", None) or "Archipelago"


RECEIVED_INDEX = dol_addr("marioSt", 0xC78)  # mod protocol >= 1 (vanilla layout: 0x803DB890)
RECEIVED_INDEX_LEGACY = 0x803DB860  # ISOs patched before the index move (pre-protocol)
RECEIVED_ITEM_ARRAY = 0x80001000
RECEIVED_LENGTH = 0x80000FFC
MOD_PROTOCOL = 0x800031F8  # u32 written by Rom.py at patch time; 0 on old ISOs
SEED = 0x80003210
# GSW 1696: dirty-reason bitmask (see mod OWR.cpp / verification.py). The mod also sets
# 0x08/0x10 itself whenever the flag ring or item array delivers anything.
RUN_DIRTY_FLAG = dol_addr("marioSt", 0x578) + 1696
DIRTY_DEBUG_COMMAND = 0x08
DIRTY_ITEM_REPLAY = 0x10
GP_BASE = dol_addr("marioSt")
GSWF_BASE = 0x178
GSW0 = 0x174
GSW_BASE = 0x578

# Ever-obtained ledger (mirrors rel/include/tracker.h): GSWF 6600+rom for
# singles, GSW byte counters for consumables logic requires in multiples.
EVER_OBTAINED_FLAG_BASE = 6600
EVER_OBTAINED_COUNTERS = {
    125: 1801,  # Star Piece
    38: 1802,   # Palace Key (Tower)
    12: 1803,   # Castle Key
    46: 1804,   # Palace Key
    73: 1805,   # Wedding Ring
}
ROOM = dol_addr("psnd", 0x40)
GAME_ID_ADDRESS = 0x80000000
# The supported releases' disc ids (dol_symbols.VERSIONS): the running game's picks the symbol table
SUPPORTED_GAME_IDS = {gid.encode(): gid for gid in VERSIONS}


def _resolve_addresses() -> None:
    """The main.dol addresses for the running game's version (set_version); ttyd_runtime's too."""
    global RECEIVED_INDEX, RUN_DIRTY_FLAG, GP_BASE, ROOM
    RECEIVED_INDEX = dol_addr("marioSt", 0xC78)
    RUN_DIRTY_FLAG = dol_addr("marioSt", 0x578) + 1696
    GP_BASE = dol_addr("marioSt")
    ROOM = dol_addr("psnd", 0x40)
    from . import ttyd_runtime
    ttyd_runtime.resolve_addresses()

RECV_FLAG_RING = 0x80004600
SENDER_NAME_RING = 0x80004700  # protocol 3: 16 slots x 16 bytes, sender names for the item feed
RECV_FLAG_HEAD = RECV_FLAG_RING + 0x0
RECV_FLAG_TAIL = RECV_FLAG_RING + 0x2
RECV_FLAG_EVENTS = RECV_FLAG_RING + 0x4
RECV_FLAG_CAPACITY = 64

def _check_universal_tracker_version() -> bool:
    import re
    if tracker_loaded:
        match = re.search(r"v\d+.(\d+).(\d+)", UT_VERSION)
        if len(match.groups()) < 2:
            return False
        if int(match.groups()[0]) < 2:
            return False
        if int(match.groups()[1]) < 12:
            return False
        return True
    return False
tracker_loaded = False
try:
    from worlds.tracker.TrackerClient import TrackerGameContext as cmmCtx, UT_VERSION
    tracker_loaded = True
except ModuleNotFoundError:
    from CommonClient import CommonContext as cmmCtx
    tracker_loaded = False

_warned_no_disc_table = False


def validate_connection() -> bool:
    """Verify DME is hooked to TTYD by checking the GameCube disc Game ID in memory."""
    try:
        game_id = dolphin.read_bytes(GAME_ID_ADDRESS, 6)
        version = SUPPORTED_GAME_IDS.get(game_id)
        if version is None:
            return False
        changed = version != current_version()  # a release other than the last one: its addresses
        if changed:
            set_version(version)
        # The disc's own symbol table (written by the apworld that patched it): main.dol's layout moves with every
        # build, so this install's table only fits discs it patched itself
        raw = dolphin.read_bytes(0x80003000 + CLIENT_TABLE_OFFSET, CLIENT_TABLE_SIZE)  # file offset -> RAM
        if set_disc_table(raw) or changed:
            _resolve_addresses()
        global _warned_no_disc_table
        if not disc_table_in_use() and not _warned_no_disc_table:
            _warned_no_disc_table = True
            logger.warning("This disc was patched by an older apworld than the client's. If the client reports "
                           "errors reading the game, patch the disc again with this apworld.")
        return True
    except Exception:
        return False

def read_string(address: int, length: int):
    try:
        return dolphin.read_bytes(address, length).decode().strip("\0")
    except Exception as e:
        logger.error(f"Error reading string from address {hex(address)}: {e}")
        return ""

def dirty_run(reason_bit: int):
    try:
        current = dolphin.read_bytes(RUN_DIRTY_FLAG, 1)[0]
        dolphin.write_bytes(RUN_DIRTY_FLAG, bytes([current | reason_bit]))
    except Exception:
        pass  # not hooked; nothing was affected in-game

def get_rom_item_id(item: NetworkItem):
    return items_by_id[item.item].rom_id

def _get_bit_address(bit_number: int) -> tuple:
    word_index = bit_number >> 5
    bit_position = bit_number & 0x1F
    word_address = GP_BASE + (word_index * 4) + GSWF_BASE
    byte_within_word = 3 - (bit_position >> 3)
    byte_address = word_address + byte_within_word
    bit = bit_position & 0x7
    return byte_address, bit

def gswf_set(bit_number: int):
    result = _get_bit_address(bit_number)
    if not result: return False
    byte_address, bit = result
    current_byte = dolphin.read_byte(byte_address)
    bit_mask = 1 << bit
    new_byte = current_byte | bit_mask
    dolphin.write_byte(byte_address, new_byte)
    return result

def gswf_check(bit_number: int) -> bool:
    result = _get_bit_address(bit_number)
    if not result: return False
    byte_address, bit = result
    current_byte = dolphin.read_byte(byte_address)
    bit_mask = 1 << bit
    return bool(current_byte & bit_mask)

def gswf_clear(bit_number: int):
    """Clear a single GSWF bit (set to 0). Sibling to gswf_set."""
    result = _get_bit_address(bit_number)
    if not result: return False
    byte_address, bit = result
    current_byte = dolphin.read_byte(byte_address)
    bit_mask = 1 << bit
    new_byte = current_byte & ~bit_mask & 0xFF
    dolphin.write_byte(byte_address, new_byte)
    return result

def gsw_set(index, value):
    dolphin.write_word(GP_BASE + GSW0, value) if index == 0 else dolphin.write_byte(GP_BASE + index + GSW_BASE, value)

def gsw_check(index):
    return dolphin.read_word(GP_BASE + GSW0) if index == 0 else dolphin.read_byte(GP_BASE + index + GSW_BASE)


class TTYDCommandProcessor(ClientCommandProcessor):
    def __init__(self, ctx):
        super().__init__(ctx)

    def _cmd_ghost(self, *args):
        """Manage ghost peer settings.

        Subcommands:
          /ghost names [on|off|toggle]     - hide/show your name tag
          /ghost name [text]               - set your ghost display name (blank to clear)
        """
        if not args:
            logger.info("ghost: subcommands - names, name")
            return
        sub = args[0].strip().lower()
        rest = args[1:]
        if sub == "names":
            self._ghost_names(*rest)
        elif sub == "name":
            self._ghost_name(*rest)
        else:
            logger.info(f"ghost: unknown subcommand '{sub}'. Use names, name.")



    def _cmd_gswf(self, *args):
        """Manipulate GSWF (global state word flag) bits. Debug only.

        Subcommands:
          /gswf set <bit_number>
          /gswf check <bit_number>
        """
        if not args:
            logger.info("gswf: subcommands - set / check")
            return
        dirty_run(DIRTY_DEBUG_COMMAND)
        sub = args[0].strip().lower()
        rest = args[1:]
        if sub == "set":
            if not rest:
                logger.info("gswf: usage: /gswf set <bit_number>")
                return
            self._gswf_set(rest[0])
        elif sub == "check":
            if not rest:
                logger.info("gswf: usage: /gswf check <bit_number>")
                return
            self._gswf_check(rest[0])
        else:
            logger.info(f"gswf: unknown subcommand '{sub}'. Use set/check.")

    def _cmd_gsw(self, *args):
        """Manipulate GSW (global state word) values. Debug only.

        Subcommands:
          /gsw set <index> <value>
          /gsw check <index>
        """
        if not args:
            logger.info("gsw: subcommands - set / check")
            return
        dirty_run(DIRTY_DEBUG_COMMAND)
        sub = args[0].strip().lower()
        rest = args[1:]
        if sub == "set":
            if len(rest) < 2:
                logger.info("gsw: usage: /gsw set <index> <value>")
                return
            self._gsw_set(rest[0], rest[1])
        elif sub == "check":
            if not rest:
                logger.info("gsw: usage: /gsw check <index>")
                return
            self._gsw_check(rest[0])
        else:
            logger.info(f"gsw: unknown subcommand '{sub}'. Use set/check.")


    def _gswf_set(self, bit_number: int):
        """Used to manually set a GSWF bit."""
        byte_address, bit = gswf_set(int(bit_number))
        logger.info(f"Bit {bit} written at {byte_address}")

    def _gswf_check(self, bit_number: int):
        """Used to manually check a GSWF bit."""
        result = gswf_check(int(bit_number))
        logger.info(f"GSWF Check: 0x{format(result, 'x')}")

    def _gsw_set(self, gsw: int, value: int):
        """Used to manually set a GSW flag."""
        gsw_set(int(gsw), int(value))

    def _gsw_check(self, gsw: int):
        """Used to manually check a GSW flag."""
        result = gsw_check(int(gsw))
        logger.info(f"GSWF Check: {result}")

    def _ghost_names(self, mode: str = "toggle"):
        """Toggle ghost name tags. Affects both what you see (other
        players' name tags above their ghosts) and what others see of
        you (your name tag above your ghost on their screens). Defaults
        ON each session; not persisted across reconnect.

        Usage: /ghost_names         - toggle current state
               /ghost_names on      - force on
               /ghost_names off     - force off
        """
        ctx = self.ctx
        m = (mode or "toggle").strip().lower()
        cur_hidden = getattr(ctx, "_ghost_names_hidden", False)
        if m in ("on", "show", "1", "true"):
            new_hidden = False
        elif m in ("off", "hide", "0", "false"):
            new_hidden = True
        elif m in ("toggle", "t", ""):
            new_hidden = not cur_hidden
        else:
            logger.info(f"ghost_names: unknown mode '{mode}'. Use on/off/toggle.")
            return

        ctx._ghost_names_hidden = new_hidden

        try:
            vlink_force_presence(ctx)
        except Exception:
            pass

        logger.info(f"Ghost name tags {'OFF' if new_hidden else 'ON'} "
                    f"(both your view and peers' view of you).")

    def _ghost_name(self, *parts):
        """Set the display name shown above your ghost on other players'
        screens. Useful when two clients share one AP slot (co-op) so
        peers can tell them apart. Blank clears the override and falls
        back to the AP slot name. Not persisted across reconnect.

        Usage: /ghost name Luigi     - set display name to "Luigi"
               /ghost name           - clear override (use slot name)
        """
        ctx = self.ctx
        name = " ".join(parts).strip()[:16]
        ctx._ghost_display_name = name or None
        try:
            vlink_force_presence(ctx)
        except Exception:
            pass
        if name:
            logger.info(f"Ghost display name set to '{name}'.")
        else:
            logger.info("Ghost display name cleared (using slot name).")


class TTYDContext(cmmCtx):
    command_processor = TTYDCommandProcessor
    game = "Paper Mario: The Thousand-Year Door"
    tags = {"AP", Ghosts.VLINK_TAG}
    dolphin_connected: bool = False
    seed_verified: bool = False
    received_index_addr: int = RECEIVED_INDEX
    slot_data: dict | None = {}
    checked_locations = set()
    previous_room = None
    death_sent: bool = False

    _ghost_subscribed: bool = False
    _ghost_peers: dict = {}

    _ghost_addrs: typing.Optional[dict] = None

    patch_server_address: typing.Optional[str] = None

    @property
    def suggested_address(self) -> str:
        if self.server_address:
            return self.server_address
        if self.patch_server_address:
            return self.patch_server_address
        return super().suggested_address

    def __init__(self, server_address, password):
        super().__init__(server_address, password)
        self.items_handling = 0b101
        self._pushed_recv_flags = set()

    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super(TTYDContext, self).server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def on_package(self, cmd: str, args: dict):
        super().on_package(cmd, args)
        if cmd in {"Connected"}:
            self.slot = args["slot"]
            self.slot_data = args["slot_data"]
            self.team = args["team"]
            self._ghost_multiplayer = bool(self.slot_data.get("multiplayer", 1))
            if not self._ghost_multiplayer:
                if Ghosts.VLINK_TAG in self.tags:
                    self.tags = set(self.tags) - {Ghosts.VLINK_TAG}
                    Utils.async_start(self.send_msgs([{"cmd": "ConnectUpdate", "tags": list(self.tags)}]))
            if "remote_items" not in self.slot_data:
                logger.warning("slot_data has no 'remote_items' key - seed was generated "
                               "with an older apworld; remote items will not work until regenerated.")
            items_handling = 0b101 | (0b010 if self.slot_data.get("remote_items") else 0)
            if items_handling != self.items_handling:
                self.items_handling = items_handling
                Utils.async_start(self.send_msgs([{"cmd": "ConnectUpdate", "items_handling": items_handling}]))
            if "death_link" in args["slot_data"]:
                Utils.async_start(self.update_death_link(bool(args["slot_data"]["death_link"])))
        elif cmd == "RoomInfo":
            self.seed_name = args["seed_name"]
        elif cmd == "Bounced":
            data = args.get("data") or {}
            if data.get("ttyd_hit") is True:
                _on_inbound_hit(self, data)
            elif data.get(Ghosts.VLINK_KIND) is not None:
                _vlink_on_bounce(self, data)

    def on_deathlink(self, data: typing.Dict[str, typing.Any]) -> None:
        super().on_deathlink(data)
        trigger_death(self)

    async def disconnect(self, allow_autoreconnect: bool = False):
        try:
            await _vlink_send_part(self)
        except Exception:
            pass
        await super().disconnect()
        self.slot = None
        self.slot_data = None
        self.team = None
        self.checked_locations = set()
        self.seed_name = None
        self.seed_verified = False
        self._pushed_recv_flags = set()
        _on_ghost_disconnect(self)

    def make_gui(self) -> "type[kvui.GameManager]":
        from kvui import GameManager
        class TTYDManager(GameManager):
            logging_pairs = [("Client", "Archipelago")]
            base_title = f"{apname} TTYD Client"
        if not _check_universal_tracker_version():
            return TTYDManager
        class TrackerManager(super().make_gui()):
            logging_pairs = [("Client", "Archipelago")]
            base_title = f"{apname} TTYD Client with {UT_VERSION}"
        return TrackerManager

    async def receive_items(self):
        current_length = dolphin.read_word(RECEIVED_LENGTH)
        index = dolphin.read_word(self.received_index_addr)
        if current_length != 0:
            return
        if index > len(self.items_received):
            return
        items = min(len(self.items_received) - index, 15)
        if items <= 0:
            return

        dirty_run(DIRTY_ITEM_REPLAY)
        if dolphin.read_word(MOD_PROTOCOL) >= 3:
            batch_slots: dict = {}
            item_ids = []
            for i in range(index, index + items):
                net_item = self.items_received[i]
                packed = get_rom_item_id(net_item) & 0x1FF
                cls = 3 if net_item.flags & 0b100 else 2 if net_item.flags & 0b001 \
                    else 1 if net_item.flags & 0b010 else 0
                packed |= cls << 14
                if net_item.player != self.slot:
                    name = self.player_names.get(net_item.player, "")
                    if name not in batch_slots:
                        slot = len(batch_slots)
                        batch_slots[name] = slot
                        # The game parses angle brackets as message commands.
                        # Filter before truncation so a name cannot leave an
                        # unterminated command in the received-item feed.
                        safe_name = "".join(
                            "(" if c == "<" else ")" if c == ">" else
                            c if " " <= c < "\x7f" else "?" for c in name)
                        raw = safe_name.encode("ascii")[:15].ljust(16, b"\x00")
                        dolphin.write_bytes(SENDER_NAME_RING + slot * 16, raw)
                    packed |= 0x2000 | (batch_slots[name] << 9)
                elif net_item.location >= -1:
                    # Own-slot items announce with ring slot 15 = "no sender";
                    # starting inventory (location -2) stays silent.
                    packed |= 0x2000 | (15 << 9)
                item_ids.append(packed)
        else:
            item_ids = [get_rom_item_id(self.items_received[i]) for i in range(index, index + items)]
        packed_data = struct.pack(f'>{len(item_ids)}H', *item_ids)
        dolphin.write_bytes(RECEIVED_ITEM_ARRAY, packed_data)
        dolphin.write_word(RECEIVED_LENGTH, items)

    def _push_recv_flag(self, flag: int) -> bool:
        try:
            head = struct.unpack(">H", dolphin.read_bytes(RECV_FLAG_HEAD, 2))[0]
            tail = struct.unpack(">H", dolphin.read_bytes(RECV_FLAG_TAIL, 2))[0]
            next_head = (head + 1) & 0xFFFF
            if ((head - tail) & 0xFFFF) >= RECV_FLAG_CAPACITY:
                return False  # ring full
            slot = head % RECV_FLAG_CAPACITY
            dolphin.write_bytes(RECV_FLAG_EVENTS + slot * 2, struct.pack(">H", flag & 0xFFFF))
            dolphin.write_bytes(RECV_FLAG_HEAD, struct.pack(">H", next_head))
            return True
        except Exception:
            logger.error(traceback.format_exc())
            return False

    async def set_received_item_flags(self):
        if not self.slot_data.get("remote_items"):
            return

        if not self.save_loaded():
            return

        for location in self.checked_locations:
            info = location_gsw_info.get(location)
            if info is None or info[0] != GSWType.GSWF:
                continue
            flag = info[1]

            if 78780850 <= location <= 78780973:
                flag = 0x117A + location_to_unit[location][0]
            if flag <= 0:
                continue
            if flag in self._pushed_recv_flags:
                continue
            if gswf_check(flag):
                self._pushed_recv_flags.add(flag)
                continue
            if self._push_recv_flag(flag):
                self._pushed_recv_flags.add(flag)
            else:
                break

    def _applied_received_items(self):
        # The mod advances the index before clearing the batch length. Wait
        # for that acknowledgement before backfilling ownership or counters.
        if dolphin.read_word(RECEIVED_LENGTH) != 0:
            return []
        index = dolphin.read_word(self.received_index_addr)
        return self.items_received[:min(index, len(self.items_received))]

    async def set_ingredient_unlock_flags(self):
        if not self.save_loaded():
            return

        for item in self._applied_received_items():
            flag = INGREDIENT_UNLOCK_FLAGS.get(get_rom_item_id(item))
            if flag is None or flag in self._pushed_recv_flags:
                continue
            if gswf_check(flag):
                self._pushed_recv_flags.add(flag)
                continue
            if self._push_recv_flag(flag):
                self._pushed_recv_flags.add(flag)
            else:
                break

    async def set_ever_obtained_flags(self):
        # Backfill only delivered items; the mod records pending items when
        # granting them, so counting those here would count them twice.
        if not self.save_loaded():
            return

        counts = {}
        for item in self._applied_received_items():
            rom = get_rom_item_id(item)
            if rom < 1 or rom > 255:
                continue
            counts[rom] = counts.get(rom, 0) + 1
            flag = EVER_OBTAINED_FLAG_BASE + rom
            if flag in self._pushed_recv_flags:
                continue
            if gswf_check(flag):
                self._pushed_recv_flags.add(flag)
                continue
            if self._push_recv_flag(flag):
                self._pushed_recv_flags.add(flag)

        for rom, gsw in EVER_OBTAINED_COUNTERS.items():
            received = min(counts.get(rom, 0), 255)
            if received > gsw_check(gsw):
                gsw_set(gsw, received)

    async def check_ttyd_locations(self):
        locations_to_send = set()
        try:
            for location, gsw_info in location_gsw_info.items():
                gsw_type, offset, value = gsw_info
                if offset == 0:
                    continue
                if 78780850 <= location <= 78780973:
                    if any(gswf_check(0x117A + unit) for unit in location_to_unit[location]):
                        locations_to_send.add(location)
                    continue
                if gsw_type.value == 0:
                    if gsw_check(offset) >= value:
                        locations_to_send.add(location)
                elif gsw_type.value == 1:
                    if gswf_check(offset):
                        locations_to_send.add(location)
            if len(locations_to_send) > 0:
                self.checked_locations &= locations_to_send
                await self.check_locations(locations_to_send)
        except Exception as e:
            logger.error(traceback.format_exc())

    async def check_death(self):
        death_byte = dolphin.read_byte(0x80003240)
        if death_byte > 1:
            return
        if death_byte == 1:
            dolphin.write_byte(0x80003240, 0)
            if not self.death_sent:
                await self.send_death(self.player_names[self.slot] + " had no life shrooms.")
            self.death_sent = False

    def save_loaded(self) -> bool:
        value = dolphin.read_byte(0x80003228)
        if value > 1:
            return False
        return value > 0


def _dolphin_sys_gamesettings_dir(dolphin_path: str) -> str:
    import os
    import sys

    exe_dir = os.path.dirname(os.path.abspath(dolphin_path))

    if sys.platform == "darwin":
        # dolphin_path may be the .app bundle itself or the inner binary.
        app = os.path.abspath(dolphin_path)
        while app and not app.endswith(".app"):
            parent = os.path.dirname(app)
            if parent == app:
                app = ""
                break
            app = parent
        if app:
            return os.path.join(app, "Contents", "Resources", "Sys", "GameSettings")
        # Fall through to exe-relative if not a bundle.

    return os.path.join(exe_dir, "Sys", "GameSettings")



def _apply_dolphin_game_settings(dolphin_path: str) -> None:
    import os

    # the console's own 24 MB of main RAM: Dolphin's memory override off (the game's heaps are sized for it,
    # ttyd-decomp memory.c)
    ram_override = "False"
    mem1_size = "25165824"  # 0x01800000 = 24 MB (the default; ignored while the override is off)

    # MMU: not needed to run the game, but with it Dolphin raises DSI exceptions on bad pointers, so a crash shows
    # the game's own crash screen (registers, stack trace) for bug reports instead of a Dolphin panic
    core_settings = {
        "MMU": "True",
        "RAMOverrideEnable": ram_override,
        "MEM1Size": mem1_size,
    }
    try:
        for game_id in VERSIONS:  # every supported release's GameSettings file
            ini_path = os.path.join(_dolphin_sys_gamesettings_dir(dolphin_path), f"{game_id}.ini")
            os.makedirs(os.path.dirname(ini_path), exist_ok=True)

            lines = []
            if os.path.isfile(ini_path):
                with open(ini_path, "r", encoding="utf-8") as f:
                    lines = f.read().splitlines()

            core_start = -1
            core_end = -1   # index of the line after [Core]'s last entry
            key_idx = {}    # lower-cased [Core] key -> line index
            current = None
            for idx, line in enumerate(lines):
                s = line.strip()
                if s.startswith("[") and s.endswith("]"):
                    if current == "core":
                        core_end = idx
                    current = s[1:-1].strip().lower()
                    if current == "core":
                        core_start = idx
                elif current == "core" and "=" in s:
                    key_idx[s.split("=", 1)[0].strip().lower()] = idx
            if core_start != -1 and core_end == -1:
                core_end = len(lines)

            if core_start == -1:
                if lines and lines[-1].strip():
                    lines.append("")
                lines.append("[Core]")
                for k, v in core_settings.items():
                    lines.append(f"{k} = {v}")
            else:
                for k, v in core_settings.items():
                    existing = key_idx.get(k.lower(), -1)
                    if existing != -1:
                        lines[existing] = f"{k} = {v}"
                    else:
                        lines.insert(core_end, f"{k} = {v}")
                        core_end += 1

            with open(ini_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            logger.info(f"Applied {game_id} Dolphin settings (MMU, 24 MB: memory override off) in {ini_path}")
    except Exception:
        logger.warning("Could not auto-apply Dolphin game settings (MMU, memory override off). "
                       "Set them manually: right-click the game in Dolphin > Properties > Advanced "
                       "(Enable MMU, and turn the memory size override off).",
                       exc_info=True)


async def _run_game(rom: str):
    import os
    import sys
    auto_start = settings.get_settings().ttyd_options.rom_start

    if auto_start is True:
        dolphin_path = settings.get_settings().ttyd_options.dolphin_path
        exec_arg = f"--exec={os.path.realpath(rom)}"

        if sys.platform == "darwin" and dolphin_path.endswith(".app"):
            inner = os.path.join(dolphin_path, "Contents", "MacOS", "Dolphin")
            if os.path.isfile(inner):
                cmd = [inner, exec_arg]
            else:
                cmd = ["open", "-a", dolphin_path, "--args", exec_arg]
        else:
            cmd = [dolphin_path, exec_arg]

        subprocess.Popen(
            cmd,
            cwd=Utils.local_path("."),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
async def _patch_and_run_game(patch_file: str):
    metadata, output_file = Patch.create_rom_file(patch_file)
    Utils.async_start(_run_game(output_file))
    return metadata

def _installed_world_version():
    """world_version of the apworld currently running this client."""
    import pkgutil
    import json
    try:
        data = pkgutil.get_data(__name__, "archipelago.json")
        if data is None:
            return None
        return json.loads(data.decode("utf-8")).get("world_version")
    except Exception:
        return None


def _patch_world_version(patch_file: str):
    """world_version that was baked into the patch's options.json at generation.
    The .apttyd is a zip archive; read the member directly without patching."""
    import zipfile
    import json
    try:
        with zipfile.ZipFile(patch_file) as zf:
            with zf.open("options.json") as f:
                return json.loads(f.read().decode("utf-8")).get("world_version")
    except Exception:
        return None


async def ttyd_sync_task(ctx: TTYDContext):
    if getattr(ctx, "patch_provided", False):
        patch_version = getattr(ctx, "patch_world_version", None)
        current_version = _installed_world_version()
        if patch_version is None:
            logger.warning("This patch is missing a world version - it was generated with an "
                           "older apworld. The client will still connect, but behavior may be "
                           "incorrect; regenerate with a matching apworld if you hit issues.")
        elif current_version is not None and patch_version != current_version:
            logger.warning(f"Patch world version ({patch_version}) does not match the installed "
                           f"apworld version ({current_version}). The client will still connect, "
                           f"but behavior may be incorrect; use the matching apworld version or "
                           f"regenerate your patch if you hit issues.")
    logger.info("Starting Dolphin connector...")
    while not ctx.exit_event.is_set():
        try:
            hooked = dolphin.is_hooked()
        except Exception:
            logger.error(traceback.format_exc())
            logger.info("Dolphin memory engine unavailable; retrying...")
            ctx.dolphin_connected = False
            await asyncio.sleep(3)
            continue
        if hooked and ctx.dolphin_connected:
            if ctx.slot:
                try:
                    if not validate_connection():
                        logger.info("TTYD is no longer running. Disconnecting from Dolphin.")
                        dolphin.un_hook()
                        ctx.dolphin_connected = False
                        ctx.seed_verified = False
                        await ctx.disconnect()
                        await asyncio.sleep(3)
                        continue
                    if not ctx.seed_verified:
                        logger.info("Checking ROM seed...")
                        if dolphin.read_word(MOD_PROTOCOL) >= 2:
                            # Protocol 2+: seed is stored XOR-obfuscated (revealed in-game on the credits)
                            raw = dolphin.read_bytes(SEED, 0x10)
                            seed = bytes(b ^ k for b, k in zip(raw, SEED_OBFUSCATION_KEY)).rstrip(b"\x00").decode(
                                "utf-8", errors="replace")
                        else:
                            seed = read_string(SEED, 0x10)
                        if seed not in ctx.seed_name:
                            logger.info(ctx.seed_name)
                            await ctx.disconnect()
                            logger.info("ROM Seed does not match Room seed. Please make sure you are using the correct patch.")
                            dolphin.un_hook()
                            await asyncio.sleep(3)
                            continue
                        ctx.seed_verified = True
                        logger.info("ROM Seed verified successfully.")
                        # ISOs patched by pre-protocol apworlds keep the old
                        # received-item index address; reading the new one there
                        # would replay the whole item list forever.
                        if dolphin.read_word(MOD_PROTOCOL) >= 1:
                            ctx.received_index_addr = RECEIVED_INDEX
                        else:
                            ctx.received_index_addr = RECEIVED_INDEX_LEGACY
                    if "DeathLink" in ctx.tags:
                        await ctx.check_death()
                    if not ctx.save_loaded():
                        await asyncio.sleep(0.5)
                        continue
                    current_room = read_string(ROOM, 6)
                    if ctx.previous_room != current_room:
                        ctx.previous_room = current_room
                        await ctx.send_msgs([{
                            "cmd": "Set",
                            "key": f"ttyd_room_{ctx.team}_{ctx.slot}",
                            "default": 0,
                            "want_reply": False,
                            "operations": [{"operation": "replace", "value": current_room}]
                        }])
                    await ctx.set_received_item_flags()
                    await ctx.set_ingredient_unlock_flags()
                    await ctx.set_ever_obtained_flags()
                    await ctx.receive_items()
                    await ctx.check_ttyd_locations()
                    goal = ctx.slot_data.get("goal", 0)
                    if goal == 1: # Shadow Queen
                        if not ctx.finished_game and gsw_check(1708) >= 18:
                            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                    elif goal == 2: # Crystal Stars
                        star_count = dolphin.read_byte(0x8000323B)
                        if not ctx.finished_game and star_count <= 7 and star_count >= ctx.slot_data["goal_stars"]:
                            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                    elif goal == 4: # Recipes
                        if not ctx.finished_game:
                            recipes_cooked = sum(1 for i in range(57) if gswf_check(6400 + i))
                            if recipes_cooked >= ctx.slot_data.get("goal_recipes_range", 57):
                                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                    else:
                        if not ctx.finished_game and gswf_check(5085):
                            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                    await asyncio.sleep(.5)
                except Exception as e:
                    logger.info(traceback.format_exc())
                    dolphin.un_hook()
                    ctx.dolphin_connected = False
                    await asyncio.sleep(1)
            else:
                await asyncio.sleep(1)
        else:
            try:
                logger.info("Attempting to connect to Dolphin...")
                dolphin.hook()
                if not dolphin.is_hooked():
                    logger.info("Connection to Dolphin failed... Attempting again")
                    ctx.dolphin_connected = False
                    await ctx.disconnect()
                    await asyncio.sleep(3)
                    continue
                if not validate_connection():
                    logger.info("Dolphin hooked but TTYD is not running. "
                                "Please load Paper Mario: The Thousand-Year Door.")
                    dolphin.un_hook()
                    ctx.dolphin_connected = False
                    await asyncio.sleep(5)
                    continue
                logger.info("Dolphin connected successfully.")
                ctx.dolphin_connected = True
            except Exception as e:
                dolphin.un_hook()
                logger.info("Connection to Dolphin failed... Attempting again")
                logger.error(traceback.format_exc())
                ctx.dolphin_connected = False
                await ctx.disconnect()
                await asyncio.sleep(3)
                continue


def trigger_death(ctx):
    try:
        if ctx.slot is not None and dolphin.is_hooked() and ctx.dolphin_connected and validate_connection():
            ctx.death_sent = True
            dolphin.write_byte(0x8000323F, 1)
    except Exception:
        logger.exception("trigger_death: write failed")


def launch(*args):
    async def main(args):
        try:
            _apply_dolphin_game_settings(settings.get_settings().ttyd_options.dolphin_path)
        except Exception:
            pass
        patch_server = None
        if args.patch_file:
            metadata = await _patch_and_run_game(args.patch_file)
            if metadata and metadata.get("server"):
                patch_server = metadata["server"]
        ctx = TTYDContext(args.connect, args.password)
        ctx.patch_server_address = patch_server
        ctx.patch_world_version = None
        ctx.patch_provided = bool(args.patch_file)
        if args.patch_file:
            ctx.patch_world_version = _patch_world_version(args.patch_file)
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="ServerLoop")
        if gui_enabled:
            if tracker_loaded:
                ctx.run_generator()
            ctx.run_gui()
        ctx.run_cli()
        ctx.gl_sync_task = asyncio.create_task(ttyd_sync_task(ctx), name="TTYD Sync Task")
        ctx.ghost_sync_task = asyncio.create_task(
            ttyd_ghost_sync_task(ctx), name="GhostSync")

        await ctx.exit_event.wait()
        ctx.server_address = None

        await ctx.shutdown()

    parser = get_base_parser()
    parser.add_argument("patch_file", default="", type=str, nargs="?", help="Path to an APTTYD file")
    args = parser.parse_args(args)

    import colorama

    colorama.just_fix_windows_console()
    asyncio.run(main(args))
    colorama.deinit()
