"""Runtime patches for the Ranger mission availability check."""

from dataclasses import dataclass
from struct import pack

from worlds.rac3.constants.instruction import RAC3INSTRUCTION
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.version import RAC3VERSION


RANGER_AVAILABILITY_BRANCH_OFFSET = 0x0C
RANGER_AVAILABILITY_BRANCH = 0x5443000F  # bnel v0,v1,availability + 0x4C
RANGER_AVAILABILITY_DELAY_SLOT = 0x90A30053  # lbu v1,0x53(a1)


RANGER_REPLAY_CALL_OFFSET = 0x44C
RANGER_REPLAY_PREREQUISITE_OFFSET = 0xE8
RANGER_REPLAY_DELAY_SLOT = 0x8E110068  # lw s1,0x68(s0) (mission pVars)
RANGER_REPLAY_HOOK_OFFSET = 0x40


@dataclass(frozen=True)
class RangerMissionPatch:
    code_address: int
    first_descriptor: int
    descriptor_mask: int
    availability_addresses: dict[str, int]

    def availability_address(self, game_id: str) -> int | None:
        version = RAC3VERSION.US_ID if game_id == RAC3VERSION.US_GH_ID else game_id
        return self.availability_addresses.get(version)

    def code_cave(self, availability_address: int) -> bytes:
        # The hook's delay slot loads the selected descriptor from the mission Moby's pVars.
        return pack(
            "<16I",
            0x240600FF,                                         # li a2,0xFF
            0x1066000C,                                         # beq v1,a2,vanilla_without_descriptor
            0x24640000 | ((-self.first_descriptor) & 0xFFFF),    # addiu a0,v1,-first_descriptor
            0x2C860000 | self.descriptor_mask.bit_length(),      # sltiu a2,a0,descriptor_count
            0x10C00007,                                         # beq a2,zero,vanilla_with_descriptor
            0x24060000 | self.descriptor_mask,                   # li a2,descriptor_mask
            0x00863006,                                         # srlv a2,a2,a0
            0x30C60001,                                         # andi a2,a2,1
            0x10C00003,                                         # beq a2,zero,vanilla_with_descriptor
            0x00000000,                                         # nop
            0x03E00008,                                         # jr ra
            0x24020001,                                         # li v0,1
            0x08000000 | ((availability_address + 0x4C) >> 2),   # vanilla_with_descriptor
            0x00000000,                                         # nop
            0x08000000 | ((availability_address + 0x14) >> 2),   # vanilla_without_descriptor
            0x00000000,                                         # nop
        ) + pack(
            # Return zero from the first replay prerequisite to take the menu's selectable path.
            # For other descriptors, tail-call the original prerequisite with a0 and ra intact.
            "<13I",
            0x92280053,                                         # lbu t0,0x53(s1) (descriptor)
            0x25080000 | ((-self.first_descriptor) & 0xFFFF),    # addiu t0,t0,-first_descriptor
            0x2D090000 | self.descriptor_mask.bit_length(),      # sltiu t1,t0,descriptor_count
            0x11200005,                                         # beq t1,zero,vanilla
            0x24090000 | self.descriptor_mask,                   # li t1,descriptor_mask
            0x01094806,                                         # srlv t1,t1,t0
            0x31290001,                                         # andi t1,t1,1
            0x15200003,                                         # bne t1,zero,return_selectable
            0x00000000,                                         # nop
            0x08000000 | ((availability_address + RANGER_REPLAY_PREREQUISITE_OFFSET) >> 2),
            0x00000000,                                         # nop
            0x03E00008,                                         # jr ra
            0x0000102D,                                         # move v0,zero
        )


RANGER_MISSION_PATCHES: dict[str, RangerMissionPatch] = {
    RAC3REGION.MARCADIA: RangerMissionPatch(
        # 0x01 is the Defense Facility travel row. 0x02 through 0x06 are the Ranger missions.
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS, 0x01, 0x3F,
        {RAC3VERSION.US_ID: 0x0032F518, RAC3VERSION.EU_ID: 0x0032FDF8, RAC3VERSION.JP_ID: 0x00339940},
    ),
    RAC3REGION.BLACKWATER_CITY: RangerMissionPatch(
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x0B, 0x07,
        {RAC3VERSION.US_ID: 0x0032A060, RAC3VERSION.EU_ID: 0x0032A5A8, RAC3VERSION.JP_ID: 0x00334460},
    ),
    RAC3REGION.ARIDIA: RangerMissionPatch(
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + 2 * RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x13, 0x1F,
        {RAC3VERSION.US_ID: 0x0032C3F0, RAC3VERSION.EU_ID: 0x0032C9D8, RAC3VERSION.JP_ID: 0x00336870},
    ),
    RAC3REGION.METROPOLIS_RANGERS: RangerMissionPatch(
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + 3 * RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x1C, 0x1F,
        {RAC3VERSION.US_ID: 0x00328538, RAC3VERSION.EU_ID: 0x00328B08, RAC3VERSION.JP_ID: 0x00332920},
    ),
    RAC3REGION.TYHRRANOSIS_RANGERS: RangerMissionPatch(
        # Descriptor 0x23 has no named mission and keeps its vanilla prerequisite.
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + 4 * RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x21, 0x1B,
        {RAC3VERSION.US_ID: 0x0032A550, RAC3VERSION.EU_ID: 0x0032AAE8, RAC3VERSION.JP_ID: 0x003349D0},
    ),
    RAC3REGION.TYHRRANOSIS: RangerMissionPatch(
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + 5 * RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x07, 0x0F,
        {RAC3VERSION.US_ID: 0x0032BB50, RAC3VERSION.EU_ID: 0x0032BEF8, RAC3VERSION.JP_ID: 0x00335E30},
    ),
    RAC3REGION.METROPOLIS: RangerMissionPatch(
        RAC3INSTRUCTION.RANGER_MISSION_HOOKS + 6 * RAC3INSTRUCTION.RANGER_MISSION_HOOK_SIZE, 0x0E, 0x1F,
        {RAC3VERSION.US_ID: 0x00336788, RAC3VERSION.EU_ID: 0x00336C60, RAC3VERSION.JP_ID: 0x00340B70},
    ),
}
