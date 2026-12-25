from dataclasses import dataclass


@dataclass
class RomPatchEntry:
    bank: int
    address: int
    data: list[int]
    # patch is skipped unless every entry's ROM bytes match (overrides apply after token writes)
    expected: list[int] | None = None

    @property
    def rom_offset(self) -> int:
        if self.bank == 0:
            return self.address
        return (self.bank * 0x4000) + (self.address - 0x4000)


@dataclass
class RomPatch:
    name: str
    entries: list[RomPatchEntry]


ROM_PATCHES: list[RomPatch] = [
    # Qwilfish swarm applied to every fishing spot instead of only Route 32, and outlived ENGINE_QWILFISH_SWARM
    RomPatch("Qwilfish swarm fishgroup and engine flag check", [
        # bank $24 free space: z if fishgroup is QWILFISH, ENGINE_QWILFISH_SWARM set and swarm flag QWILFISH
        RomPatchEntry(0x24, 0x7fcb, [
            0x7a,              # ld a, d
            0xfe, 0x0a,        # cp FISHGROUP_QWILFISH
            0xc0,              # ret nz
            0xfa, 0x5b, 0xdc,  # ld a, [wDailyFlags1]
            0x2f,              # cpl
            0xcb, 0x57,        # bit DAILYFLAGS1_FISH_SWARM_F, a
            0xc0,              # ret nz
            0xfa, 0xd4, 0xdf,  # ld a, [wFishingSwarmFlag]
            0xfe, 0x01,        # cp FISHSWARM_QWILFISH
            0xc9,              # ret
        ], expected=[0x00] * 17),
        # Fish: ld a, [wFishingSwarmFlag] / cp FISHSWARM_QWILFISH -> call $7fcb / nop / nop
        RomPatchEntry(0x24, 0x682f, [0xcd, 0xcb, 0x7f, 0x00, 0x00],
                      expected=[0xfa, 0xd4, 0xdf, 0xfe, 0x01]),
    ]),
    # swarms persist until the triggering trainer is called again
    RomPatch("Keep swarm flags across daily reset", [
        # ROM0 free space: clear daily flags except the swarm bits, return a = 0
        RomPatchEntry(0x00, 0x0082, [
            0x21, 0x5b, 0xdc,  # ld hl, wDailyFlags1
            0x7e,              # ld a, [hl]
            0xe6, 0x04,        # and 1 << DAILYFLAGS1_FISH_SWARM_F
            0x22,              # ld [hli], a
            0xaf,              # xor a
            0x22,              # ld [hli], a ; wDailyFlags2
            0x7e,              # ld a, [hl]
            0xe6, 0x0c,        # and (1 << SWARMFLAGS_DUNSPARCE_SWARM_F) | (1 << SWARMFLAGS_YANMA_SWARM_F)
            0x22,              # ld [hli], a ; wSwarmFlags
            0xaf,              # xor a
            0x77,              # ld [hl], a ; wSwarmFlags + 1
            0xc9,              # ret
        ], expected=[0x00] * 16),
        # CheckDailyResetTimer: xor a / ld hl, wDailyFlags1 / ld [hli], a x3 / ld [hl], a -> call $0082 / nop x5
        RomPatchEntry(0x04, 0x53db, [0xcd, 0x82, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
                      expected=[0xaf, 0x21, 0x5b, 0xdc, 0x22, 0x22, 0x22, 0x77]),
    ]),
    # simple mode incoming calls only start swarms; ending one requires calling the trainer
    RomPatch("Incoming calls don't end swarms", [
        # <Trainer>PhoneCallerScript.Simple: iffalse/sjump <Trainer>_ToggleSwarm -> .TryActivate
        RomPatchEntry(0x2f, 0x59f8, [0xe1, 0x59], expected=[0x0e, 0x5a]),  # Ralph
        RomPatchEntry(0x2f, 0x5a02, [0xe1, 0x59], expected=[0x0e, 0x5a]),
        RomPatchEntry(0x2f, 0x5bb6, [0x9f, 0x5b], expected=[0xcc, 0x5b]),  # Anthony
        RomPatchEntry(0x2f, 0x5bc0, [0x9f, 0x5b], expected=[0xcc, 0x5b]),
        RomPatchEntry(0x2f, 0x5e1d, [0x06, 0x5e], expected=[0x33, 0x5e]),  # Arnie
        RomPatchEntry(0x2f, 0x5e27, [0x06, 0x5e], expected=[0x33, 0x5e]),
    ]),
    # Elm only checked the trainer ID of the first party mon of the species
    RomPatch("Search whole party for species with player's trainer ID", [
        # bank $13 free space: nz if any party mon is species b with the player's trainer ID
        RomPatchEntry(0x13, 0x72d7, [
            0x11, 0xde, 0xdc,  # ld de, wPartySpecies
            0x21, 0xeb, 0xdc,  # ld hl, wPartyMon1ID
            0x1a,              # .loop: ld a, [de]
            0x13,              # inc de
            0xfe, 0xff,        # cp -1
            0xc8,              # ret z
            0xb8,              # cp b
            0x20, 0x0e,        # jr nz, .next
            0xfa, 0x81, 0xd4,  # ld a, [wPlayerID]
            0xbe,              # cp [hl]
            0x20, 0x08,        # jr nz, .next
            0x23,              # inc hl
            0xfa, 0x82, 0xd4,  # ld a, [wPlayerID + 1]
            0xbe,              # cp [hl]
            0x2b,              # dec hl
            0x28, 0x08,        # jr z, .found
            0xc5,              # .next: push bc
            0x01, 0x30, 0x00,  # ld bc, PARTYMON_STRUCT_LENGTH
            0x09,              # add hl, bc
            0xc1,              # pop bc
            0x18, 0xe2,        # jr .loop
            0x3e, 0x01,        # .found: ld a, 1
            0xa7,              # and a
            0xc9,              # ret
        ], expected=[0x00] * 40),
        # _FindPartyMonThatSpeciesYourTrainerID: ld hl, wPartyMon1Species -> jp $72d7
        RomPatchEntry(0x13, 0x5a7e, [0xc3, 0xd7, 0x72], expected=[0x21, 0xe5, 0xdc]),
    ]),
    # resetting statics cleared the got-egg flag but not EVENT_TOGEPI_HATCHED, so Elm refused the hatchling
    RomPatch("Static reset keeps got-egg flag", [
        # LinkReceptionistScript_TimeCapsule: clearevent EVENT_GOT_TOGEPI_EGG_FROM_ELMS_AIDE -> checkevent
        RomPatchEntry(0x64, 0x6094, [0x31], expected=[0x32, 0x2d, 0x00]),
    ]),
    # any hatch of the egg species set EVENT_TOGEPI_HATCHED; stamp the aide's egg instead (eggs have zero caught data)
    RomPatch("Only the aide's egg sets EVENT_TOGEPI_HATCHED", [
        # bank $1a free space: script called from the aide after giveegg
        RomPatchEntry(0x1a, 0x7c18, [
            0x0e, 0x1a, 0x1d, 0x7c,  # callasm MarkAideEgg
            0x91,                    # end
        ], expected=[0x00] * 5),
        # MarkAideEgg: stamp the last party mon's caught level byte
        RomPatchEntry(0x1a, 0x7c1d, [
            0xfa, 0xdd, 0xdc,  # ld a, [wPartyCount]
            0x3d,              # dec a
            0x21, 0x02, 0xdd,  # ld hl, wPartyMon1CaughtLevel
            0x01, 0x30, 0x00,  # ld bc, PARTYMON_STRUCT_LENGTH
            0xcd, 0x07, 0x31,  # call AddNTimes
            0x36, 0xff,        # ld [hl], $ff
            0xc9,              # ret
        ], expected=[0x00] * 16),
        # CheckAideEgg: set EVENT_TOGEPI_HATCHED if the hatching egg is stamped, then SetEggMonCaughtData
        RomPatchEntry(0x1a, 0x7c2d, [
            0xfa, 0x10, 0xd1,  # ld a, [wCurPartyMon]
            0x21, 0x02, 0xdd,  # ld hl, wPartyMon1CaughtLevel
            0x01, 0x30, 0x00,  # ld bc, PARTYMON_STRUCT_LENGTH
            0xcd, 0x07, 0x31,  # call AddNTimes
            0x7e,              # ld a, [hl]
            0xfe, 0xff,        # cp $ff
            0x20, 0x08,        # jr nz, .done
            0x11, 0x54, 0x00,  # ld de, EVENT_TOGEPI_HATCHED
            0x06, 0x01,        # ld b, SET_FLAG
            0xcd, 0x80, 0x2e,  # call EventFlagAction
            0x3e, 0x13,        # .done: ld a, BANK(SetEggMonCaughtData)
            0x21, 0x50, 0x5a,  # ld hl, SetEggMonCaughtData
            0xcf,              # rst FarCall
            0xc9,              # ret
        ], expected=[0x00] * 32),
        # VioletPokecenter1F_ElmsAideScript: clearevent EVENT_ELMS_AIDE_IN_LAB / clearevent EVENT_TOGEPI_HATCHED
        # -> scall $7c18 / clearevent EVENT_ELMS_AIDE_IN_LAB
        RomPatchEntry(0x1a, 0x5525, [0x00, 0x18, 0x7c, 0x32, 0xb5, 0x06],
                      expected=[0x32, 0xb5, 0x06, 0x32, 0x54, 0x00]),
        # HatchEggs: farcall SetEggMonCaughtData -> farcall CheckAideEgg
        RomPatchEntry(0x05, 0x7a94, [0x3e, 0x1a, 0x21, 0x2d, 0x7c, 0xcf],
                      expected=[0x3e, 0x13, 0x21, 0x50, 0x5a, 0xcf]),
        # HatchEggs species check: jr nz, .nottogepi -> jr .nottogepi
        RomPatchEntry(0x05, 0x7ab5, [0x18], expected=[0x20, 0x08]),
    ]),
    # Elm asked to see the hatchling without the got-egg flag that his check requires
    RomPatch("Elm's egg hint checks got-egg before hatched", [
        # ElmScript_EverstoneHint, falls through to .ThoughtEggHatched
        RomPatchEntry(0x1e, 0x4e9d, [
            0x31, 0x56, 0x00,  # checkevent EVENT_GOT_EVERSTONE_FROM_ELM
            0x09, 0xfb, 0x50,  # iftrue ElmScript_CallYou
            0x31, 0x2d, 0x00,  # checkevent EVENT_GOT_TOGEPI_EGG_FROM_ELMS_AIDE
            0x09, 0xb2, 0x4e,  # iftrue .has_egg
            0x31, 0x00, 0x03,  # checkevent EVENT_BEAT_FALKNER
            0x09, 0xc6, 0x50,  # iftrue ElmAideHasEggScript
            0x03, 0xfb, 0x50,  # sjump ElmScript_CallYou
            0x31, 0x54, 0x00,  # .has_egg: checkevent EVENT_TOGEPI_HATCHED
            0x08, 0xcc, 0x50,  # iffalse ElmWaitingEggHatchScript
        ], expected=[
            0x31, 0x56, 0x00, 0x09, 0xfb, 0x50, 0x31, 0x54, 0x00, 0x09, 0xb8, 0x4e, 0x31, 0x2d,
            0x00, 0x09, 0xcc, 0x50, 0x31, 0x00, 0x03, 0x09, 0xc6, 0x50, 0x03, 0xfb, 0x50,
        ]),
    ]),
    # Psywave's damage roll loops forever at level 1 (range is 1 to 1), hanging trainer AI scoring
    RomPatch("Psywave level 1 hang", [
        # bank $0d free space: b = max(level * 1.5, 2)
        RomPatchEntry(0x0d, 0x7ff3, [
            0x78,              # ld a, b
            0xcb, 0x3f,        # srl a
            0x80,              # add b
            0xfe, 0x02,        # cp 2
            0x30, 0x02,        # jr nc, .ok
            0x3e, 0x02,        # ld a, 2
            0x47,              # .ok: ld b, a
            0xc9,              # ret
        ], expected=[0x00] * 12),
        # BattleCommand_ConstantDamage.psywave: ld a, b / srl a / add b / ld b, a -> call $7ff3 / nop x2
        RomPatchEntry(0x0d, 0x5606, [0xcd, 0xf3, 0x7f, 0x00, 0x00],
                      expected=[0x78, 0xcb, 0x3f, 0x80, 0x47]),
    ]),
    # midpoint mischief accessed EVENT_MAGNET_TRAIN_MIDPOINT_SEEN in WRAM bank 5 instead of wEventFlags' bank 1
    RomPatch("Magnet train midpoint seen flag WRAM bank", [
        # bank $23 free space: nz if already seen; sets the flag either way
        RomPatchEntry(0x23, 0x7f7a, [
            0x3e, 0x01,        # ld a, BANK(wEventFlags)
            0xe0, 0x70,        # ldh [rSVBK], a
            0x11, 0x6a, 0x01,  # ld de, EVENT_MAGNET_TRAIN_MIDPOINT_SEEN
            0x06, 0x02,        # ld b, CHECK_FLAG
            0xcd, 0x80, 0x2e,  # call EventFlagAction
            0x79,              # ld a, c
            0xa7,              # and a
            0xf5,              # push af
            0x11, 0x6a, 0x01,  # ld de, EVENT_MAGNET_TRAIN_MIDPOINT_SEEN
            0x06, 0x01,        # ld b, SET_FLAG
            0xcd, 0x80, 0x2e,  # call EventFlagAction
            0x3e, 0x05,        # ld a, BANK(wMagnetTrain)
            0xe0, 0x70,        # ldh [rSVBK], a
            0xf1,              # pop af
            0xc9,              # ret
        ], expected=[0x00] * 29),
        # MagnetTrain_Jumptable.MidpointStep flag check/set -> call $7f7a / jr nz, .skip_midpoint / jr past old code
        RomPatchEntry(0x23, 0x4eaf, [0xcd, 0x7a, 0x7f, 0x20, 0x2b, 0x18, 0x0d], expected=[
            0x11, 0x6a, 0x01, 0x06, 0x02, 0xcd, 0x80, 0x2e, 0x79, 0xa7,
            0x20, 0x24, 0x11, 0x6a, 0x01, 0x06, 0x01, 0xcd, 0x80, 0x2e,
        ]),
    ]),
    # arriving on Bill's house trigger tile without stepping (fly, continue) skipped Misty's date
    RomPatch("Misty's date triggers on arrival at Bill's house", [
        # bank $67 free space: SCENE_ROUTE25_MISTYS_DATE scene script
        RomPatchEntry(0x67, 0x7d11, [
            0x0e, 0x67, 0x1c, 0x7d,  # callasm $7d1c
            0x08, 0x1b, 0x7d,        # iffalse .end
            0x8d, 0x64, 0x75,        # sdefer Route25MistyDate3Script
            0x91,                    # .end: end
        ], expected=[0x00] * 11),
        # wScriptVar = player is on (47, 6)
        RomPatchEntry(0x67, 0x7d1c, [
            0xaf,              # xor a
            0xea, 0xdd, 0xc2,  # ld [wScriptVar], a
            0xfa, 0xec, 0xd4,  # ld a, [wPlayerMapX]
            0xfe, 0x33,        # cp 47 + 4
            0xc0,              # ret nz
            0xfa, 0xed, 0xd4,  # ld a, [wPlayerMapY]
            0xfe, 0x0a,        # cp 6 + 4
            0xc0,              # ret nz
            0x3e, 0x01,        # ld a, TRUE
            0xea, 0xdd, 0xc2,  # ld [wScriptVar], a
            0xc9,              # ret
        ], expected=[0x00] * 22),
        # Route25_MapScripts: scene_script Route25Noop2Scene -> $7d11
        RomPatchEntry(0x67, 0x74b6, [0x11, 0x7d], expected=[0xdd, 0x74]),
    ]),
    # shoved NPCs respawned at their pre-slide position after going offscreen, unblocking the entrance
    RomPatch("Shoved NPCs keep their final position", [
        # free space in each map's script bank: writeobjectxy the NPC, then the displaced commands
        RomPatchEntry(0x17, 0x729a, [
            0x73, 0x08,        # writeobjectxy RADIOTOWER2F_BLACK_BELT1
            0x14, 0x00,        # setscene SCENE_RADIOTOWER2F_NOOP
            0x91,              # end
        ], expected=[0x00] * 5),
        RomPatchEntry(0x64, 0x6e20, [
            0x73, 0x04,        # writeobjectxy MAHOGANYTOWN_FISHER
            0x19, 0x5e, 0xda,  # readmem wShoveBlockerSceneID
            0x03, 0x86, 0x40,  # sjump back
        ], expected=[0x00] * 8),
        RomPatchEntry(0x66, 0x7dfb, [
            0x73, 0x0c,        # writeobjectxy AZALEATOWN_AZALEA_ROCKET3
            0x19, 0x5e, 0xda,  # readmem wShoveBlockerSceneID
            0x03, 0x70, 0x40,  # sjump back
        ], expected=[0x00] * 8),
        RomPatchEntry(0x69, 0x7859, [
            0x73, 0x02,        # writeobjectxy BLACKTHORNCITY_SUPER_NERD1
            0x14, 0x00,        # setscene SCENE_BLACKTHORNCITY_NOOP
            0x91,              # end
            0x73, 0x04,        # writeobjectxy BLACKTHORNCITY_GRAMPS1
            0x14, 0x00,        # setscene SCENE_BLACKTHORNCITY_NOOP
            0x91,              # end
        ], expected=[0x00] * 10),
        RomPatchEntry(0x6b, 0x6be9, [
            0x73, 0x02,        # writeobjectxy ROUTE5_POKEFAN_M / ROUTE6_POKEFAN_M1
            0x14, 0x00,        # setscene SCENE_ROUTE5_NOOP / SCENE_ROUTE6_NOOP
            0x91,              # end
        ], expected=[0x00] * 5),
        # <Map>Shove<NPC>Script: command after the slide back applymovement -> sjump to the above
        RomPatchEntry(0x17, 0x5825, [0x69, 0x08, 0x2e, 0x58, 0x03, 0x9a, 0x72],  # Radio Tower 2F
                      expected=[0x69, 0x08, 0x2e, 0x58, 0x14, 0x00, 0x91]),
        RomPatchEntry(0x64, 0x407f, [0x69, 0x04, 0x90, 0x40, 0x03, 0x20, 0x6e],  # Mahogany Town
                      expected=[0x69, 0x04, 0x90, 0x40, 0x19, 0x5e, 0xda]),
        RomPatchEntry(0x66, 0x4069, [0x69, 0x0c, 0x7a, 0x40, 0x03, 0xfb, 0x7d],  # Azalea Town
                      expected=[0x69, 0x0c, 0x7a, 0x40, 0x19, 0x5e, 0xda]),
        RomPatchEntry(0x69, 0x47df, [0x69, 0x02, 0xf3, 0x47, 0x03, 0x59, 0x78],  # Blackthorn City (gym)
                      expected=[0x69, 0x02, 0xf3, 0x47, 0x14, 0x00, 0x91]),
        RomPatchEntry(0x69, 0x47ea, [0x69, 0x04, 0xf8, 0x47, 0x03, 0x5e, 0x78],  # Blackthorn City (Dragon's Den)
                      expected=[0x69, 0x04, 0xf8, 0x47, 0x14, 0x00, 0x91]),
        RomPatchEntry(0x6b, 0x5c35, [0x69, 0x02, 0x3e, 0x5c, 0x03, 0xe9, 0x6b],  # Route 6
                      expected=[0x69, 0x02, 0x3e, 0x5c, 0x14, 0x00, 0x91]),
        RomPatchEntry(0x6b, 0x5e98, [0x69, 0x02, 0xa2, 0x5e, 0x03, 0xe9, 0x6b],  # Route 5
                      expected=[0x69, 0x02, 0xa2, 0x5e, 0x14, 0x00, 0x91]),
    ]),
    # elevators identified the current floor by map only, mixing up floors whose doors lead to the same map
    RomPatch("Elevator floor lookup matches the door", [
        # bank $77 free space: b = floor with the closest door at or before wBackupWarpNumber (double doors store one warp)
        RomPatchEntry(0x77, 0x7300, [
            0xcd, 0x61, 0x63,  # call FindCurrentElevatorFloor.SetupFloorPointer ; c = floor count, hl = first floor
            0xf0, 0x95,        # ldh a, [hMapEntryMethod]
            0xa7,              # and a
            0x28, 0x15,        # jr z, .panel
            0xf0, 0x70,        # ldh a, [rSVBK]
            0x47,              # ld b, a
            0x3e, 0x04,        # ld a, BANK(wStagedLastWarpID)
            0xe0, 0x70,        # ldh [rSVBK], a
            0xfa, 0x9f, 0xd5,  # ld a, [wStagedLastWarpID + 1]
            0x57,              # ld d, a
            0x78,              # ld a, b
            0xe0, 0x70,        # ldh [rSVBK], a
            0xcb, 0x72,        # bit 6, d ; DIG_WARP_ID_BASE, set when ejected from a map
            0x20, 0x03,        # jr nz, .panel
            0x23,              # inc hl ; entering the elevator: match entry doors
            0x23,              # inc hl
            0x23,              # inc hl
            0x23,              # .panel: inc hl ; using the panel or ejected: match exit doors
            0x06, 0x00,        # ld b, 0 ; floor
            0x11, 0xff, 0x00,  # ld de, $00ff ; d = best warp, e = best floor
            0xe5,              # .loop: push hl
            0x23,              # inc hl
            0xcd, 0x60, 0x73,  # call .get
            0xe5,              # push hl
            0x21, 0xb6, 0xdc,  # ld hl, wBackupMapGroup
            0xbe,              # cp [hl]
            0xe1,              # pop hl
            0x20, 0x08,        # jr nz, .no_match
            0x23,              # inc hl
            0xcd, 0x60, 0x73,  # call .get
            0x21, 0xb7, 0xdc,  # ld hl, wBackupMapNumber
            0xbe,              # cp [hl]
            0xe1,              # .no_match: pop hl
            0x20, 0x12,        # jr nz, .next
            0xcd, 0x60, 0x73,  # call .get
            0xe5,              # push hl
            0x21, 0xb5, 0xdc,  # ld hl, wBackupWarpNumber
            0xbe,              # cp [hl]
            0xe1,              # pop hl
            0x28, 0x02,        # jr z, .candidate
            0x30, 0x05,        # jr nc, .next
            0xba,              # .candidate: cp d
            0x38, 0x02,        # jr c, .next
            0x57,              # ld d, a
            0x58,              # ld e, b
            0x04,              # .next: inc b
            0xc5,              # push bc
            0x01, 0x07, 0x00,  # ld bc, ELEVFLOOR_ENTRY_SIZE
            0x09,              # add hl, bc
            0xc1,              # pop bc
            0x0d,              # dec c
            0x20, 0xcc,        # jr nz, .loop
            0x43,              # ld b, e
            0x1c,              # inc e
            0xc0,              # ret nz
            0xfa, 0xb6, 0xdc,  # ld a, [wBackupMapGroup]
            0xc3, 0xf7, 0x62,  # jp FindCurrentElevatorFloor + 3 ; no door matched, match by map only
            0xfa, 0x3e, 0xd0,  # .get: ld a, [wElevatorPointerBank]
            0xc3, 0x66, 0x30,  # jp GetFarByte
        ], expected=[0x00] * 102),
        # FindCurrentElevatorFloor: ld a, [wBackupMapGroup] -> jp $7300
        RomPatchEntry(0x77, 0x62f4, [0xc3, 0x00, 0x73], expected=[0xfa, 0xb6, 0xdc]),
    ]),
    # the lift was the only Celadon Dept. Store map that blocked Dig and Escape Rope
    RomPatch("Celadon Dept. Store elevator is escapable", [
        # map header: environment INDOOR -> INDOOR_ESCAPABLE (followed by the attributes pointer)
        RomPatchEntry(0x25, 0x4b01, [0x05], expected=[0x03, 0xad, 0x63]),
    ]),
]
