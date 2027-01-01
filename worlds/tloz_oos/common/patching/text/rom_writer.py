import logging

from ..RomData import RomData
from ..Util import simple_hex
from ..z80asm.Assembler import GameboyAddress
from . import (
    text_addresses_limit_ages,
    text_addresses_limit_seasons,
    text_offset_1_table_address_ages,
    text_offset_1_table_address_seasons,
    text_offset_2_table_address_ages,
    text_offset_2_table_address_seasons,
    text_offset_split_index_ages,
    text_offset_split_index_seasons,
    text_table_eng_address_ages,
    text_table_eng_address_seasons,
)
from .encoding import build_compact_table, encode_text_data
from .encoding_without_dict import Encoder


def write_text_data_with_dict(rom: RomData, dictionary: dict[str, str], texts: dict[str, str], seasons: bool):
    if seasons:
        text_offset_split_index = text_offset_split_index_seasons
        text_offset_1 = GameboyAddress(
            rom.read_byte(text_offset_1_table_address_seasons), rom.read_word(text_offset_1_table_address_seasons + 1)
        )
        text_offset_2 = GameboyAddress(
            rom.read_byte(text_offset_2_table_address_seasons), rom.read_word(text_offset_2_table_address_seasons + 1)
        )
        text_table_eng_address = text_table_eng_address_seasons
        text_addresses_limit = text_addresses_limit_seasons
    else:
        text_offset_split_index = text_offset_split_index_ages
        text_offset_1 = GameboyAddress(
            rom.read_byte(text_offset_1_table_address_ages), rom.read_word(text_offset_1_table_address_ages + 1)
        )
        text_offset_2 = GameboyAddress(
            rom.read_byte(text_offset_2_table_address_ages), rom.read_word(text_offset_2_table_address_ages + 1)
        )
        text_table_eng_address = text_table_eng_address_ages
        text_addresses_limit = text_addresses_limit_ages

    dict1 = {}
    dict2 = {}
    for key, text in texts.items():
        if int(key[3:5], 16) < text_offset_split_index - 4:
            dict1[key] = text
        else:
            dict2[key] = text

    encoded_dict1 = encode_text_data(dict1, dictionary)
    encoded_dict1.update(encode_text_data(dictionary))
    encoded_dict2 = encode_text_data(dict2, dictionary)

    offset_table_length = (len(encoded_dict1) + len(encoded_dict2)) * 2
    text_offset_1_address = text_offset_1.address_in_rom()
    text_offset_2_address = text_offset_2.address_in_rom()
    text_table_current_address = text_table_eng_address
    tx_table_current_address = text_table_eng_address + 0x64 * 2
    text_offset_1_offset = text_table_eng_address + 0x64 * 2 + offset_table_length - text_offset_1_address
    assert text_offset_1_offset >= 0

    encoded_blob_1 = build_compact_table(encoded_dict1)
    rom.write_bytes(text_offset_1_address + text_offset_1_offset, encoded_blob_1.blob)

    for i in range(4):
        rom.write_word(text_table_current_address, tx_table_current_address - text_table_eng_address)
        text_table_current_address += 2
        for j in range(0, 0x100):
            entry_name = f"DICT{i}_{simple_hex(j)}"
            rom.write_word(tx_table_current_address, encoded_blob_1.index_table[entry_name] + text_offset_1_offset)
            tx_table_current_address += 2

    for i in range(text_offset_split_index - 4):
        start_address = tx_table_current_address
        subid = 0
        while True:
            tx = f"TX_{simple_hex(i)}{simple_hex(subid)}"
            if tx not in dict1:
                break
            subid += 1

            rom.write_word(tx_table_current_address, encoded_blob_1.index_table[tx] + text_offset_1_offset)
            tx_table_current_address += 2
        if subid > 0:
            rom.write_word(text_table_current_address, start_address - text_table_eng_address)
        else:
            rom.write_word(text_table_current_address, 0)
        text_table_current_address += 2

    if __debug__ and False:
        sorted_dict = sorted(list(encoded_dict1.items()) + list(encoded_dict2.items()), key=lambda kv: -len(kv[1]))
        for entry in sorted_dict:
            if entry[0] in dict1:
                logging.info(entry[0], dict1[entry[0]], len(entry[1]))
            elif entry[0] in dict2:
                logging.info(entry[0], dict2[entry[0]], len(entry[1]))
    text_offset_2_offset = max(
        0, text_offset_1_address + text_offset_1_offset + len(encoded_blob_1.blob) - text_offset_2_address
    )
    encoded_blob_2 = build_compact_table(encoded_dict2)
    assert text_offset_2_address + text_offset_2_offset + len(encoded_blob_2.blob) < text_addresses_limit, (
        "Text is too long ("
        f"{text_offset_2_address + text_offset_2_offset + len(encoded_blob_2.blob) - text_addresses_limit}"
        " too many bytes)"
    )
    logging.info(
        "Free text bytes: "
        f"{text_addresses_limit - text_offset_2_address - text_offset_2_offset - len(encoded_blob_2.blob)}"
    )
    rom.write_bytes(text_offset_2_address + text_offset_2_offset, encoded_blob_2.blob)

    for i in range(text_offset_split_index - 4, 0x60):
        start_address = tx_table_current_address
        subid = 0
        while True:
            tx = f"TX_{simple_hex(i)}{simple_hex(subid)}"
            if tx not in dict2:
                break
            subid += 1

            rom.write_word(tx_table_current_address, encoded_blob_2.index_table[tx] + text_offset_2_offset)
            tx_table_current_address += 2
        if subid > 0:
            rom.write_word(text_table_current_address, start_address - text_table_eng_address)
        else:
            rom.write_word(text_table_current_address, 0)
        text_table_current_address += 2


def write_text_data_without_dict(rom: RomData, texts: dict[str, str], seasons: bool):
    if seasons:
        text_offset_split_index = text_offset_split_index_seasons
        text_offset_1 = GameboyAddress(
            rom.read_byte(text_offset_1_table_address_seasons), rom.read_word(text_offset_1_table_address_seasons + 1)
        )
        text_offset_2 = GameboyAddress(
            rom.read_byte(text_offset_2_table_address_seasons), rom.read_word(text_offset_2_table_address_seasons + 1)
        )
        text_table_eng_address = text_table_eng_address_seasons
        text_addresses_limit = text_addresses_limit_seasons
    else:
        text_offset_split_index = text_offset_split_index_ages
        text_offset_1 = GameboyAddress(
            rom.read_byte(text_offset_1_table_address_ages), rom.read_word(text_offset_1_table_address_ages + 1)
        )
        text_offset_2 = GameboyAddress(
            rom.read_byte(text_offset_2_table_address_ages), rom.read_word(text_offset_2_table_address_ages + 1)
        )
        text_table_eng_address = text_table_eng_address_ages
        text_addresses_limit = text_addresses_limit_ages

    dict1 = {}
    dict2 = {}
    for key, text in texts.items():
        if int(key[3:5], 16) < text_offset_split_index - 4:
            dict1[key] = text
        else:
            dict2[key] = text

    encoded_text_data1, encoded_text_data2 = Encoder(dict1, dict2).encode_text()

    offset_table_length = (len(encoded_text_data1.index_table) + len(encoded_text_data2.index_table)) * 2
    text_offset_1_address = text_offset_1.address_in_rom()
    text_offset_2_address = text_offset_2.address_in_rom()
    text_table_current_address = text_table_eng_address
    tx_table_current_address = text_table_eng_address + 0x64 * 2
    text_offset_1_offset = text_table_eng_address + 0x64 * 2 + offset_table_length - text_offset_1_address
    assert text_offset_1_offset >= 0

    rom.write_bytes(text_offset_1_address + text_offset_1_offset, encoded_text_data1.blob)

    for i in range(4):
        rom.write_word(text_table_current_address, tx_table_current_address - text_table_eng_address)
        text_table_current_address += 2
        for j in range(0, 0x100):
            entry_name = f"DICT{i}_{simple_hex(j)}"
            rom.write_word(tx_table_current_address, encoded_text_data1.index_table[entry_name] + text_offset_1_offset)
            tx_table_current_address += 2

    for i in range(text_offset_split_index - 4):
        start_address = tx_table_current_address
        subid = 0
        while True:
            tx = f"TX_{simple_hex(i)}{simple_hex(subid)}"
            if tx not in dict1:
                break
            subid += 1

            rom.write_word(tx_table_current_address, encoded_text_data1.index_table[tx] + text_offset_1_offset)
            tx_table_current_address += 2
        if subid > 0:
            rom.write_word(text_table_current_address, start_address - text_table_eng_address)
        else:
            rom.write_word(text_table_current_address, 0)
        text_table_current_address += 2

    if __debug__ and False:
        sorted_dict = sorted(
            list(encoded_text_data1.index_table.items()) + list(encoded_text_data2.index_table.items()),
            key=lambda kv: -len(kv[1]),
        )
        for entry in sorted_dict:
            if entry[0] in dict1:
                logging.info(entry[0], dict1[entry[0]], len(entry[1]))
            elif entry[0] in dict2:
                logging.info(entry[0], dict2[entry[0]], len(entry[1]))
    text_offset_2_offset = max(
        0, text_offset_1_address + text_offset_1_offset + len(encoded_text_data1.blob) - text_offset_2_address
    )
    assert text_offset_2_address + text_offset_2_offset + len(encoded_text_data2.blob) < text_addresses_limit, (
        "Text is too long ("
        f"{text_offset_2_address + text_offset_2_offset + len(encoded_text_data2.blob) - text_addresses_limit}"
        " too many bytes)"
    )
    logging.info(
        f"Free text bytes: "
        f"{text_addresses_limit - text_offset_2_address - text_offset_2_offset - len(encoded_text_data2.blob)}"
    )
    rom.write_bytes(text_offset_2_address + text_offset_2_offset, encoded_text_data2.blob)

    for i in range(text_offset_split_index - 4, 0x60):
        start_address = tx_table_current_address
        subid = 0
        while True:
            tx = f"TX_{simple_hex(i)}{simple_hex(subid)}"
            if tx not in dict2:
                break
            subid += 1

            rom.write_word(tx_table_current_address, encoded_text_data2.index_table[tx] + text_offset_2_offset)
            tx_table_current_address += 2
        if subid > 0:
            rom.write_word(text_table_current_address, start_address - text_table_eng_address)
        else:
            rom.write_word(text_table_current_address, 0)
        text_table_current_address += 2
