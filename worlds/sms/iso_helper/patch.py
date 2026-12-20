import random
from importlib.resources import read_binary

from gclib.gcm import GCM
from gclib.dol import DOL, DOLSection

from ..Helper_Functions import StringByteFunction as sbf
from ..addresses import SLOT_NAME_OFF
from ..constants import SMS_PLAYER_NAME_BYTE_LENGTH, CUSTOM_CODE_OFFSET_START


def update_dol_offsets(gcm: GCM, dol: DOL, seed: str, slot_name: str, starting_nozzle: int, level_access: bool,
    coin_shines: bool, blue_rando: int, all_shines_selectable: int) -> (GCM, DOL):

    random.seed(seed)

    dol_data = gcm.read_file_data("sys/main.dol")
    dol.read(dol_data)

    change_nozzle_values = "481ad8a4"
    fmv_values1 = "38600001"
    fmv_values2 = "38600001"
    blue_visual_fix_values = "4e800020"
    skip_blue_save_values = "60000000"
    nozzle_rando_value1 = "481c7ecc"
    nozzle_rando_value2 = "481aeaa4"
    nozzle_rando_value3 = "481aeae0"
    nozzle_rando_value4 = "4814e6cc"
    plaza_darkness1_value = "4800006C"
    plaza_darkness2_value = "4E800020"
    all_episodes_unlocked_value = "38000008"

    # Changing Game ID and Game Name from boot.bin
    bin_data = gcm.read_file_data("sys/boot.bin")
    bin_data.seek(0x04)
    bin_data.write("AP".encode("utf-8"))
    bin_data.seek(0x34)
    bin_data.write(" Archipelago".encode("utf-8"))
    gcm.changed_files["sys/boot.bin"] = bin_data

    # Change Nozzle offset to check if we own the nozzles
    change_nozzle_offset = dol.convert_address_to_offset(0x8026a164)

    dol.data.seek(change_nozzle_offset)
    dol.data.write(bytes.fromhex(change_nozzle_values))

    # FMV Offset patching to skip cutscenes in game
    fmv_offset1 = dol.convert_address_to_offset(0x802B5EF4)
    fmv_offset2 = dol.convert_address_to_offset(0x802B5E8C)

    dol.data.seek(fmv_offset1)
    dol.data.write(bytes.fromhex(fmv_values1))
    dol.data.seek(fmv_offset2)
    dol.data.write(bytes.fromhex(fmv_values2))

    # Blue Coin Visual Bug Fix (No HUD Glitches upon picking up blue coins)
    blue_visual_fix_offset = dol.convert_address_to_offset(0x8014757c)
    dol.data.seek(blue_visual_fix_offset)
    dol.data.write(bytes.fromhex(blue_visual_fix_values))

    # Skip Blue Coin Save Prompt
    skip_blue_save_offset = dol.convert_address_to_offset(0x8029A73C)
    dol.data.seek(skip_blue_save_offset)
    dol.data.write(bytes.fromhex(skip_blue_save_values))

    # Replace section two with our own custom section, which is about 1000 hex bytes long.
    new_dol_size = 0x2048
    new_dol_sect = DOLSection(CUSTOM_CODE_OFFSET_START, 0x80417800, new_dol_size)
    dol.sections[2] = new_dol_sect

    # Append the extra bytes we expect, to ensure we can write to them in memory.
    dol.data.seek(len(dol.data.getvalue()))
    blank_data = b"\x00" * new_dol_size
    dol.data.write(blank_data)

    custom_dol_code = read_binary(__name__, "SMS_custom_code.smsco")
    dol.data.seek(CUSTOM_CODE_OFFSET_START)
    dol.data.write(custom_dol_code)

    # Fludd Nozzle Rando Codes
    fludd1_offset = dol.convert_address_to_offset(0x8024F934)
    dol.data.seek(fludd1_offset)
    dol.data.write(bytes.fromhex(nozzle_rando_value1))

    fludd2_offset = dol.convert_address_to_offset(0x80268DD4)
    dol.data.seek(fludd2_offset)
    dol.data.write(bytes.fromhex(nozzle_rando_value2))

    fludd3_offset = dol.convert_address_to_offset(0x80268E18)
    dol.data.seek(fludd3_offset)
    dol.data.write(bytes.fromhex(nozzle_rando_value3))

    fludd4_offset = dol.convert_address_to_offset(0x802C924C)
    dol.data.seek(fludd4_offset)
    dol.data.write(bytes.fromhex(nozzle_rando_value4))

    # Offset and branch rewrite for Nozzle Enforcement in TWaterGun::init()
    twatergun_init_offset = dol.convert_address_to_offset(0x8026aa44)
    dol.data.seek(twatergun_init_offset)
    dol.data.write(bytes.fromhex("481ad03c"))

    # Offset to change Yoshi Egg Spawn Flag
    delfino_yoshi_egg_offset = dol.convert_address_to_offset(0x801bbf84)
    dol.data.seek(delfino_yoshi_egg_offset)
    dol.data.write(bytes.fromhex("4825bb65"))

    others_yoshi_egg_offset = dol.convert_address_to_offset(0x801bbfb0)
    dol.data.seek(others_yoshi_egg_offset)
    dol.data.write(bytes.fromhex("4825bb39"))

    # Player Slot Name Writing
    slot_name_offset = dol.convert_address_to_offset(SLOT_NAME_OFF)

    dol.data.seek(slot_name_offset)
    dol.data.write(sbf.string_to_bytes(slot_name, SMS_PLAYER_NAME_BYTE_LENGTH))

    # Removes plaza darkness so game won't go full dark mode above 120 shines
    plaza_darkness1_offset = dol.convert_address_to_offset(0x8017D1E0)
    dol.data.seek(plaza_darkness1_offset)
    dol.data.write(bytes.fromhex(plaza_darkness1_value))
    
    plaza_darkness2_offset = dol.convert_address_to_offset(0x8027C67C)
    dol.data.seek(plaza_darkness2_offset)
    dol.data.write(bytes.fromhex(plaza_darkness2_value))

    # Unlocks all episodes in Shine Select screen
    if all_shines_selectable:
        # Changes branch to jump to 0x80174E74 so all Shines are loaded on Episode Select properly
        all_episodes_unlocked_offset1 = dol.convert_address_to_offset(0x80174e60)
        dol.data.seek(all_episodes_unlocked_offset1)
        dol.data.write(bytes.fromhex("41820015"))

        all_episodes_unlocked_offset2 = dol.convert_address_to_offset(0x80174e74)
        dol.data.seek(all_episodes_unlocked_offset2)
        dol.data.write(bytes.fromhex(all_episodes_unlocked_value))

    # If Ticketed mode, set Noki requirement to 0 so it opens whenever ticket is acquired
    if level_access:
        noki_entrance_requirement = dol.convert_address_to_offset(0x802b79e3)
        dol.data.seek(noki_entrance_requirement)
        dol.data.write(bytes.fromhex("00"))

        # Update decideNextScenario to check the following scenarios in order:
        #   flag (0x3AE), aka Corona Ticket is acquired, scenario 2
        #   All Seven Shadow Mario Shines got, scenario 9
        #   flag (0x389), scenario 8 (default)
        # Forces the check to always return scenario 8 as true if first two fail.
        default_scenario_offset = dol.convert_address_to_offset(0x80299688)
        dol.data.seek(default_scenario_offset)
        dol.data.write(bytes.fromhex("38600001"))


    # If starting Fluddless or ticket access is on, changes flags 
    #   to skip Airstrip and start in post-statue plaza
    if starting_nozzle == 2 or level_access:
        boot_to_plaza_offset = dol.convert_address_to_offset(0x80164E32)
        dol.data.seek(boot_to_plaza_offset)
        dol.data.write(bytes.fromhex("020838A0"))

        # Patch that Game Over's with 0 shines you get sent to correct plaza state
        # and skip airstrip . Similar patch to level_access
        game_over_plaza_offset1 = dol.convert_address_to_offset(0x802992F0)
        dol.data.seek(game_over_plaza_offset1)
        dol.data.write(bytes.fromhex("38800108")) # Force Stage 1, Ep 8

        game_over_plaza_offset2 = dol.convert_address_to_offset(0x802992F8)
        dol.data.seek(game_over_plaza_offset2)
        dol.data.write(bytes.fromhex("B0830012"))
        
        game_over_plaza_offset3 = dol.convert_address_to_offset(0x802992FC)
        dol.data.seek(game_over_plaza_offset3)
        dol.data.write(bytes.fromhex("38000000"))
        
        game_over_plaza_offset4 = dol.convert_address_to_offset(0x80299300)
        dol.data.seek(game_over_plaza_offset4)
        dol.data.write(bytes.fromhex("B0030014"))

    # TODO QOL shines no longer boot out of stage

    dol.save_changes()
    gcm.changed_files["sys/main.dol"] = dol.data

    return gcm, dol
