"""Scouted rewards in native mod/Clank/skyboard menus, with reversible text.

Menu storage is resolved from retail instructions, never from a previous overlay.
The text buffer starts at arena+0x100 in the vendor's reserved BSS.
"""
import struct

from ..constants import Rac5ClankChallenges as C, Rac5SkyboardChallenges as S
from ..locations import MOD_TO_LOCATION
from .menu import MenuStateValue
from .patches.asm import Patch, packed
from .patches.plan import Plan, supported_game_id
from .vendor import WEAPON_VENDOR_IDS

CLANK_TITLES = {}
for base, names in (
    (0x3F4, (C.METALIS_BUZZSAW, C.METALIS_CHARGE, C.METALIS_BOOGALOO, C.METALIS_SHOWDOWN, C.METALIS_REVENGE)),
    (0x400, (C.METALIS_LEAGUE, C.METALIS_BRACKET, C.METALIS_DIVISION, C.METALIS_PROFESSIONAL, C.METALIS_UBER)),
    (0x40E, (C.METALLIS_TEAM, C.METALIS_GAP, C.METALIS_TELEPORTERS, C.METALIS_BRAIN, C.METALIS_NIGHT)),
    (0x418, (C.DAYNI_MOON_WELCOME, C.DAYNI_MOON_ROUND, C.DAYNI_MOON_VARIETY, C.DAYNI_MOON_SAWYER,
             C.DAYNI_MOON_SMASHER)),
    (0x422, (C.DAYNI_MOON_CROWD, C.DAYNI_MOON_REVERSE, C.DAYNI_MOON_BRIDGE, C.DAYNI_MOON_LEAP, C.DAYNI_MOON_INFINITE)),
    (0x42C, (C.DAYNI_MOON_HAY, C.DAYNI_MOON_TOURNAMENT, C.DAYNI_MOON_AROUND, C.DAYNI_MOON_LINE, C.DAYNI_MOON_SHOWDOWN)),
):
    CLANK_TITLES.update((base + i, name) for i, name in enumerate(names))

SKY_DESCRIPTIONS = dict(zip(
    (0x298, 0x299, 0x29A, 0x29B, 0x29D, 0x29F, 0x2A1, 0x2A3),
    (S.KALIDON_LEARNER, S.KALIDON_TICKET, S.KALIDON_TRICKY, S.KALIDON_MASTER,
     S.OUTPOST_OMEGA_INTERIOR, S.OUTPOST_OMEGA_DANGER, S.OUTPOST_OMEGA_VORTEX, S.OUTPOST_OMEGA_VERTIGO),
    strict=True,
))
MOD_LOCATIONS = {(WEAPON_VENDOR_IDS[weapon], slot): name for (weapon, slot), name in MOD_TO_LOCATION.items()}
MOD_SLOTS = ("mod_slot_one", "mod_slot_two", "mod_slot_three")
MOD_SIGNATURE = (0x27BDFD80, None, 0xFFB10228, 0x3C04FFFF)
CLANK_SIGNATURE = (0x27BDFEA0, 0x3C05FFFF, 0xE7B40150, 0x2404002F)
SKY_SIGNATURE = (0x27BDFEA0, 0x24070110, 0xFFB00110, 0x3C08FF00)


KALIDON_RACE = 0x16


def skyboard_unlocks(pine, code_start, code):
    # Only change menu availability, never the race-completion query or save counters.
    signature = packed(*SKY_SIGNATURE)
    offset = code.find(signature)
    if offset < 0x33C or offset % 4 or code.count(signature) != 1:
        raise RuntimeError("Skyboard renderer signature changed")
    sky = code_start + offset
    signatures = ((-0x33C, (0x0002102B, 0x240500FF, 0xA26200CC)),
                  (-0x284, (0x0002102B, 0x24040003, 0xA26200CC)),
                  (-0xDC, (0x0002102B, 0x03A0282D, 0xA06200CC)))
    patches = []
    for offset, signature in signatures:
        address = sky + offset
        if code[address - code_start:address - code_start + 12] != packed(*signature):
            raise RuntimeError("Skyboard availability signature changed")
        patches.append(Patch(address, packed(signature[0]), packed(0x24020001)))
    return Plan(pine, patches, expected_game_id=supported_game_id(pine))


def prepare_race_text(pine, text, arena):
    # The track has no planet menu address. Redirect its four localization
    # entries together so the native menu picks the right one on each redraw.
    return RewardMenus(pine, text, arena + 0x100, None, None, None, None, KALIDON_RACE)


def prepare(pine, code_start, code, text, arena, planet):
    def read(address, size):
        offset = address - code_start
        if not 0 <= offset <= len(code) - size:
            raise RuntimeError("Reward menu instruction outside module")
        return code[offset:offset + size]

    def word(address):
        return struct.unpack("<I", read(address, 4))[0]

    def find(signature):
        anchor = packed(signature[0])
        hits, offset = [], 0
        while (offset := code.find(anchor, offset)) >= 0:
            if offset % 4 == 0 and offset + len(signature) * 4 <= len(code):
                if all(value is None or word(code_start + offset + i * 4) == value
                       for i, value in enumerate(signature)):
                    hits.append(code_start + offset)
            offset += 4
        if len(hits) != 1:
            raise RuntimeError("Reward menu renderer signature changed")
        return hits[0]

    def pair(upper, lower, hi, lo):
        a, b = word(upper), word(lower)
        if a & 0xFFFF0000 != hi or b & 0xFFFF0000 != lo:
            raise RuntimeError("Reward menu address signature changed")
        return text._pointer(((a & 65535) << 16) + struct.unpack("<h", packed(b)[:2])[0])

    mod, clank, sky = (find(sig) for sig in (MOD_SIGNATURE, CLANK_SIGNATURE, SKY_SIGNATURE))
    mod_header = pair(mod + 4, mod + 0x14, 0x3C020000, 0x24510000)
    call = word(mod + 0x144)
    if call >> 26 != 3:
        raise RuntimeError("Mod spec resolver changed")
    getter = (call & 0x3FFFFFF) << 2
    mod_specs = pair(getter + 0xC, getter + 0x1C, 0x3C020000, 0x24420000)
    clank_state = pair(clank + 0x11C, clank + 0x120, 0x3C030000, 0x24730000)
    sky_header = pair(sky + 0x17C, sky + 0x1BC, 0x3C100000, 0x26040000)
    result = RewardMenus(pine, text, arena + 0x100, mod_header, mod_specs, clank_state, sky_header, planet)
    if planet in (3, 6, 22, 23):
        result.unlock_plan = skyboard_unlocks(pine, code_start, code)
    return result


class RewardMenus:
    def __init__(self, pine, text, buffer, mod_header, mod_specs, clank_state, sky_header, planet):
        self.pine, self.text, self.buffer = pine, text, buffer
        self.mod_header, self.mod_specs = mod_header, mod_specs
        self.clank_state, self.sky_header, self.planet = clank_state, sky_header, planet
        self.changes, self.key = [], None
        self.unlock_plan = None

    def _selected(self, header, grid=False):
        raw = self.pine.read_bytes(header, 24)
        pointer, count = struct.unpack_from("<2I", raw)
        selected = struct.unpack_from("<I", raw, 12 if grid else 8)[0]
        if not count:
            return None
        if count > 64 or selected >= count:
            raise RuntimeError("Invalid reward menu selection")
        self.text._pointer(pointer, count * (64 if grid else 4))
        row = pointer + selected * 64 if grid else self.pine.read_int32(pointer + selected * 4)
        return self.text._pointer(row, 64 if grid else 0xE8)

    def _offer(self, menu, scouts):
        p = self.pine
        if self.planet == KALIDON_RACE:
            fields = [(desc, reward.challenge_description)
                      for desc in range(0x298, 0x29C)
                      if (reward := scouts.for_location(SKY_DESCRIPTIONS[desc])) is not None]
            return (tuple(fields), fields) if fields else None
        if menu == MenuStateValue.MOD_VENDOR:
            row = self._selected(self.mod_header, True)
            column = p.read_int32(self.mod_header + 0x14)
            if row is None or column > 2:
                return None
            weapon = p.read_int32(row + 0x24)
            mod = p.read_int32(row + 0x28 + column * 4)
            if not 0 < mod < 43:
                return None
            name = MOD_LOCATIONS.get((weapon, MOD_SLOTS[column]))
            reward = scouts.for_location(name)
            if reward is None:
                return None
            spec = self.text._pointer(p.read_int32(self.mod_specs + mod * 4), 16)
            title, desc = struct.unpack("<2I", p.read_bytes(spec + 8, 8))
            ids = (desc, 0x379) if desc == 0x37A else (desc,)
            return (row, column, reward), [(title, reward.title), *((id, reward.mod_description) for id in ids)]
        if menu == MenuStateValue.CLANK_CHALLENGES and self.planet in (4, 8):
            row = self._selected(self.clank_state + 0x20)
            if row is None:
                return None
            title = p.read_int32(row)
            name = CLANK_TITLES.get(title)
            desc = p.read_int32(self.clank_state + 4) + p.read_int32(row + 0xD0)
            if name is None or desc != title + 5:
                return None
        elif menu == MenuStateValue.SKYBOARD_MENU and self.planet in (3, 6, 22, 23):
            row = self._selected(self.sky_header)
            if row is None:
                return None
            desc = p.read_int32(row + 0xD0)
            name = SKY_DESCRIPTIONS.get(desc)
        else:
            return None
        reward = scouts.for_location(name)
        return ((row, desc, reward), [(desc, reward.challenge_description)]) if reward else None

    def tick(self, menu, scouts):
        self.text.validate()
        offer = self._offer(menu, scouts) if scouts is not None else None
        key = offer[0] if offer else None
        if key == self.key:
            return
        self.close()
        if offer is None:
            return
        if self.text.string_entries is None:
            self.text._strings()
        entries = self.text.string_entries
        if any(id not in entries for id, _ in offer[1]):
            return
        # Every coloured string and terminator must fit the reserved RAM; else keep native text.
        fields = offer[1]
        # The race module uses no vendor hooks. Its verified 0x800-byte
        # spare row storage has room for four 256-byte strings at +0x100.
        limit = 255 if self.planet == KALIDON_RACE else 256 // len(fields) - 1
        if any(len(value) > limit for _, value in fields):
            return
        payload = bytearray()
        redirects = []
        for id, value in fields:
            redirects.append((entries[id], self.buffer + len(payload)))
            payload.extend(value + b"\0")
        try:
            self.text._change(self.changes, self.buffer, bytes(payload))
            for entry, pointer in redirects:
                self.text._change(self.changes, entry, packed(pointer))
        except Exception:
            self.close()
            raise
        self.key = key

    def close(self):
        self.text.validate()
        self.text._restore(self.changes)
        self.key = None
