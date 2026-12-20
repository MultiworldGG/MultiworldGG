"""Hold the resident MCP loop after relocation and before level-thread startup."""

import struct

from .asm import branch


class LoaderGate:
    SITE = 0x01E66414
    ORIGINAL = 0x24040005
    HELD = branch(SITE, 0x01E66A60)
    SIGNATURE_START = 0x01E66400
    SIGNATURE = (
        0x0C7993A8,
        0,
        0x2405FFFF,
        0x10450194,
        0x3C0201F5,
        ORIGINAL,
        0x2442A740,
        0xAE24DAB8,
        0x24030001,
        0xAC450004,
        0x0C799CE0,
        0xAC430018,
    )
    STATE = 0x01EDDAB8
    HANDLE = 0x01EDC7D0
    TARGET = 0x01EDDAE4
    LOAD_THREAD = 0x01EDDAE8
    MODULES = 0x01FBE750

    def __init__(self, pine, *, game_id="SCUS-97615"):
        if game_id not in ("SCUS-97615", "SCES-55019", "SCPS-15120"):
            raise ValueError("Unsupported loader region")
        self.pine = pine
        self.game_id = game_id
        if game_id == "SCES-55019":
            self.SITE = 0x01E6613C
            self.HELD = branch(self.SITE, 0x01E66788)
            self.SIGNATURE_START = 0x01E66128
            self.SIGNATURE = (
                0x0C7992F2, 0, 0x2405FFFF, 0x10450194,
                0x3C0201F5, self.ORIGINAL, 0x2442A740,
                0xAE24D8B8, 0x24030001, 0xAC450004,
                0x0C799C2A, 0xAC430018,
            )
            self.STATE = 0x01EDD8B8
            self.HANDLE = 0x01EDC5D0
            self.TARGET = 0x01EDD8E4
            self.LOAD_THREAD = 0x01EDD8E8
        elif game_id == "SCPS-15120":
            self.SITE = 0x01E6824C
            self.HELD = branch(self.SITE, 0x01E68898)
            self.SIGNATURE_START = 0x01E68238
            self.SIGNATURE = (
                0x0C799B36, 0, 0x2405FFFF, 0x10450194,
                0x3C0201F5, self.ORIGINAL, 0x2442A580,
                0xAE24F7D8, 0x24030001, 0xAC450004,
                0x0C79A46E, 0xAC430018,
            )
            self.STATE = 0x01EDF7D8
            self.HANDLE = 0x01EDE4F8
            self.TARGET = 0x01EDF804
            self.LOAD_THREAD = 0x01EDF808
            self.MODULES = 0x01FBE790
        self.armed = False
        self.resident = (self.ORIGINAL, self.SIGNATURE[6])
        self.hook_code = None

    def _foreign_hook(self, site, delay):
        # The standalone skins PNACH replaces SITE with `j entry; nop` and chains back itself.
        return site >> 26 == 2 and delay == 0

    def validate(self, *, patched=False):
        if self.pine.get_game_id() != self.game_id:
            raise RuntimeError(f"Loader gate requires {self.game_id}")
        expected = list(self.SIGNATURE)
        raw = self.pine.read_bytes(self.SIGNATURE_START, len(expected) * 4)
        actual = list(struct.unpack(f"<{len(expected)}I", raw))
        if patched:
            expected[5], expected[6] = self.HELD, self.resident[1]
        elif self._foreign_hook(actual[5], actual[6]):
            expected[5], expected[6] = actual[5], actual[6]
        if actual != expected:
            raise RuntimeError("Resident loader signature changed")
        return actual[5], actual[6]

    def arm(self):
        site, delay = self.validate(patched=self.armed)
        if not self.armed:
            self.resident = (site, delay)
            self.hook_code = self._hook_code(site) if site != self.ORIGINAL else None
            self.armed = True  # allows recovery after an uncertain write
            self.pine.write_int32(self.SITE, self.HELD)
            self.validate(patched=True)

    def _hook_code(self, site):
        return self.pine.read_bytes((site & 0x3FFFFFF) << 2, 16)

    def held_module(self):
        if not self.armed:
            return None
        self.validate(patched=True)
        p = self.pine
        before = (p.read_int32(self.STATE), p.read_int32(self.LOAD_THREAD))
        handle, target = p.read_int32(self.HANDLE), p.read_int32(self.TARGET)
        if before != (4, 0) or not 0 <= handle < 8 or not 0 <= target <= 24:
            return None
        entry = self.MODULES + handle * 0x418
        base, flags = p.read_int32(entry + 4), p.read_int32(entry + 8)
        if not flags & 1 or not 0x100000 <= base < 0x1E00000:
            return None
        if before != (p.read_int32(self.STATE), p.read_int32(self.LOAD_THREAD)):
            return None
        return target, base

    def release(self):
        if not self.armed:
            return
        self.validate(patched=True)
        site, delay = self.resident
        # Only hand the hook back if its code is still resident; otherwise fall back to stock.
        if site != self.ORIGINAL and self._hook_code(site) != self.hook_code:
            site, delay = self.ORIGINAL, self.SIGNATURE[6]
            self.pine.write_int32(self.SITE + 4, delay)
        self.pine.write_int32(self.SITE, site)
        self.validate()
        self.armed = False
        self.resident = (self.ORIGINAL, self.SIGNATURE[6])
        self.hook_code = None
