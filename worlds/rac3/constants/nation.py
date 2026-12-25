"""Challenge menu patches and cycling weapon ammo for Annihilation Nation."""

from dataclasses import dataclass
from struct import pack

from worlds.rac3.constants.data.item import non_prog_weapon_data
from worlds.rac3.constants.instruction import RAC3INSTRUCTION
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.version import RAC3VERSION

NATION_1_CHALLENGE_MASK = 0x00007FF3  # Heat Street, Practice, and rows 0x04-0x0E
NATION_2_CHALLENGE_MASK = 0x7FFF800C  # BBQ Boulevard, Scorpio, and rows 0x0F-0x1E


ARENA_CONTROLLER_UID = 0x96
ARENA_CONTROLLER_CLASS = 0x19D8
CYCLING_AMMO_ACTIVE = 0xBF  # Arena controller pVars. Set after backing up ammo, cleared after restoring it.
CYCLING_AMMO_BACKUP = {
    RAC3VERSION.US_ID: 0x001E0CD0,
    RAC3VERSION.US_GH_ID: 0x001E0CD0,
    RAC3VERSION.EU_ID: 0x001E0CD0,
    RAC3VERSION.JP_ID: 0x001EA070,
}

# The arena backs up 16 ammo counts in rotation table order, not weapon ID order.
CYCLING_AMMO_OFFSETS = {
    non_prog_weapon_data[RAC3ITEM.SHOCK_BLASTER].AMMO_ADDRESS: 0x00,
    non_prog_weapon_data[RAC3ITEM.NITRO_LAUNCHER].AMMO_ADDRESS: 0x04,
    non_prog_weapon_data[RAC3ITEM.N60_STORM].AMMO_ADDRESS: 0x08,
    non_prog_weapon_data[RAC3ITEM.PLASMA_WHIP].AMMO_ADDRESS: 0x0C,
    non_prog_weapon_data[RAC3ITEM.INFECTOR].AMMO_ADDRESS: 0x10,
    non_prog_weapon_data[RAC3ITEM.SPITTING_HYDRA].AMMO_ADDRESS: 0x14,
    non_prog_weapon_data[RAC3ITEM.AGENTS_OF_DOOM].AMMO_ADDRESS: 0x18,
    non_prog_weapon_data[RAC3ITEM.FLUX_RIFLE].AMMO_ADDRESS: 0x1C,
    non_prog_weapon_data[RAC3ITEM.ANNIHILATOR].AMMO_ADDRESS: 0x20,
    non_prog_weapon_data[RAC3ITEM.DISC_BLADE].AMMO_ADDRESS: 0x24,
    non_prog_weapon_data[RAC3ITEM.RIFT_INDUCER].AMMO_ADDRESS: 0x28,
    non_prog_weapon_data[RAC3ITEM.RY3N0].AMMO_ADDRESS: 0x2C,
    non_prog_weapon_data[RAC3ITEM.LAVA_GUN].AMMO_ADDRESS: 0x30,
    non_prog_weapon_data[RAC3ITEM.PLASMA_COIL].AMMO_ADDRESS: 0x34,
    non_prog_weapon_data[RAC3ITEM.BOUNCER].AMMO_ADDRESS: 0x38,
    non_prog_weapon_data[RAC3ITEM.MINI_TURRET].AMMO_ADDRESS: 0x3C,
}


@dataclass(frozen=True)
class NationMenuPatch:
    """Data class for the Annihilation Nation menu patch"""
    build_menu_call: int
    intro_start_call: int
    confirm_branch: int
    set_moby_state: int
    completion_flags: int
    challenge_table: int

    def instruction_patches(self) -> dict[int, tuple[int, int]]:
        """Return the instructions for the Annihilation Nation menu patch."""
        return {
            # The original routines follow these call sites at the same offsets in all builds.
            self.build_menu_call: (
                0x0C000000 | ((self.build_menu_call + 0x204) >> 2),
                0x0C000000 | (RAC3INSTRUCTION.NATION_BUILD_CHALLENGES >> 2),
            ),
            self.intro_start_call: (
                0x0C000000 | ((self.intro_start_call + 0x378) >> 2),
                0x0C000000 | (RAC3INSTRUCTION.NATION_AFTER_INTRO >> 2),
            ),
            self.confirm_branch: (0x10400022, 0x08000000 | (RAC3INSTRUCTION.NATION_CONFIRM_CHALLENGE >> 2)),
            # The low half of descriptor +0x04 is the automatic follow-up row. -1 ends the challenge.
            self.challenge_table + 0x04: (0x00000001, 0x0000FFFF),
            self.challenge_table + 0x4C: (0x00000003, 0x0000FFFF),
        }

    def code_cave(self) -> bytes:
        """Return the codecave data for the Annihilation Nation menu patch."""
        mask_hi = RAC3INSTRUCTION.NATION_ALLOWED_CHALLENGES >> 16
        mask_lo = RAC3INSTRUCTION.NATION_ALLOWED_CHALLENGES & 0xFFFF
        return pack(
            "<44I",
            # Build the completed and new row masks and counts from the real completion bytes.
            # a0/a1 registers are the masks, a2/a3 registers are their counts.
            0x3C080000 | mask_hi,  # lui t0, mask_hi
            0x8D080000 | mask_lo,  # lw t0, mask_lo(t0)
            0x3C090000 | (self.completion_flags >> 16),  # lui t1, completion_hi
            0x25290000 | (self.completion_flags & 0xFFFF),  # addiu t1, t1, completion_lo
            0x240A0001,  # addiu t2, zero, 1
            0x3C0B8000,  # lui t3, 0x8000 (loop limit)
            0x00006025,  # or t4, zero, zero (completed mask)
            0x00006825,  # or t5, zero, zero (completed count)
            0x00007025,  # or t6, zero, zero (new count)
            0x010A7824,  # row: and t7, t0, t2
            0x11E00007,  # beq t7, zero, next
            0x91220000,  # lbu v0, 0(t1)
            0x10400004,  # beq v0, zero, new
            0x00000000,  # nop
            0x018A6025,  # or t4, t4, t2
            0x10000002,  # b next
            0x25AD0001,  # addiu t5, t5, 1
            0x25CE0001,  # new: addiu t6, t6, 1
            0x000A5040,  # next: sll t2, t2, 1
            0x154BFFF5,  # bne t2, t3, row
            0x25290001,  # addiu t1, t1, 1
            0x010C4026,  # xor t0, t0, t4
            0xAC8C0000,  # sw t4, 0(a0)
            0xACA80000,  # sw t0, 0(a1)
            0xA0CD0000,  # sb t5, 0(a2)
            0x03E00008,  # jr ra
            0xA0EE0000,  # sb t6, 0(a3)
            0x00000000,  # align next entry to +0x70
            # After the first intro, let the controller open the regular challenge menu (state 2).
            0x24050002,  # addiu a1, zero, 2
            0x2406FFFF,  # addiu a2, zero, -1
            0x08000000 | (self.set_moby_state >> 2),  # j SetMobyState
            0xA4800096,  # sh zero, 0x96(a0) (state timer)
            # Preserve the Cross-button check and reject an empty or stale selection.
            0x10400009,  # beq v0, zero, skip
            0x92090038,  # lbu t1, 0x38(s0) (selected row)
            0x3C080000 | mask_hi,  # lui t0, mask_hi
            0x8D080000 | mask_lo,  # lw t0, mask_lo(t0)
            0x01284006,  # srlv t0, t0, t1
            0x31080001,  # andi t0, t0, 1
            0x11000003,  # beq t0, zero, skip
            0x00000000,  # nop
            0x08000000 | ((self.confirm_branch + 0x08) >> 2),  # j check equipment and enter challenge
            0x00000000,  # nop
            0x08000000 | ((self.confirm_branch + 0x8C) >> 2),  # skip: j normal menu update
            0x00000000,  # nop
        )


NATION_MENU_PATCHES: dict[str, NationMenuPatch] = {
    RAC3VERSION.US_ID: NationMenuPatch(0x003BF474, 0x003BF278, 0x003BFD10, 0x00442528, 0x0014276E, 0x002BC920),
    RAC3VERSION.EU_ID: NationMenuPatch(0x003C0DC4, 0x003C0BC8, 0x003C1660, 0x004455E0, 0x0014276E, 0x002BC920),
    RAC3VERSION.JP_ID: NationMenuPatch(0x003C9A3C, 0x003C9840, 0x003CA2D8, 0x0044C9E8, 0x001426EE, 0x002C5CA0),
}
NATION_MENU_PATCHES[RAC3VERSION.US_GH_ID] = NATION_MENU_PATCHES[RAC3VERSION.US_ID]
