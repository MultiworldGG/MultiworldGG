from random import Random
from typing import List, Dict, Tuple

from . import FlipwitchOptions
from .data.locations import all_locations, gacha_locations, FlipwitchLocation, coin_locations, shop_locations, quest_locations, \
    sex_experience_locations, \
    stat_locations, warp_locations, base_locations, pot_locations
from .strings.items import Coin
from .strings.locations import WitchyWoods, GhostCastle, ClubDemon, AngelicHallway, SlimeCitadel, UmiUmi

location_table = all_locations
locations_by_name: Dict[str, FlipwitchLocation] = {location.name: location for location in location_table}


def create_locations(random: Random, options: FlipwitchOptions) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    locations = []
    locations_to_event = {}
    create_base_locations(options, locations, locations_to_event)
    create_shop_locations(options, locations, locations_to_event)
    create_gacha_locations(options, random, locations, locations_to_event)
    create_quest_locations(options, locations, locations_to_event)
    create_stat_locations(options, locations, locations_to_event)
    create_warp_locations(options, locations, locations_to_event)
    create_pot_locations(options, locations, locations_to_event)
    return locations, locations_to_event


def create_base_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                          locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    for location in base_locations:
        if location.name in [WitchyWoods.goblin_queen_chaos, GhostCastle.ghost_chaos, ClubDemon.demon_boss_chaos,
                             AngelicHallway.angelica_chaos, SlimeCitadel.slimy_princess_chaos, UmiUmi.frog_boss_chaos] and not options.shuffle_chaos_pieces:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
            continue
        locations.append(location)
    return locations, locations_to_event


def create_shop_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                          locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    if not options.shopsanity:
        for location in shop_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
        return locations, locations_to_event
    for location in shop_locations:
        locations.append(location)
    return locations, locations_to_event


def create_gacha_locations(options: FlipwitchOptions, random: Random, locations: List[FlipwitchLocation],
                           locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    if options.gachapon_shuffle != options.gachapon_shuffle.option_all:
        for location in gacha_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
    else:
        for location in gacha_locations:
            locations.append(location)
    if options.gachapon_shuffle == options.gachapon_shuffle.option_off:
        coins = [coin for coin in Coin.lucky_coins * 10 if coin != Coin.promotional_coin]
        coins.append(Coin.promotional_coin)
        chosen_coins = random.sample(Coin.lucky_coins, 3)
        coins.extend(chosen_coins)
        random.shuffle(coins)
        for location in coin_locations:
            chosen_coin = coins.pop()
            new_coin_location = FlipwitchLocation(location.location_id, location.name, location.region, chosen_coin)
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [new_coin_location]
            else:
                locations_to_event[location.region].append(new_coin_location)
    else:
        for location in coin_locations:
            locations.append(location)
    return locations, locations_to_event


def create_quest_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                           locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    quest_setting = options.quest_for_sex
    if quest_setting == options.quest_for_sex.option_off or quest_setting == options.quest_for_sex.option_sensei:
        for location in quest_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
    else:
        for location in quest_locations:
            locations.append(location)
    if quest_setting == options.quest_for_sex.option_off:
        for location in sex_experience_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
    else:
        for location in sex_experience_locations:
            locations.append(location)
    return locations, locations_to_event


def create_stat_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                           locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    if not options.stat_shuffle:
        for location in stat_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
    else:
        for location in stat_locations:
            locations.append(location)
    return locations, locations_to_event


def create_warp_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                           locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    if options.crystal_teleports == options.crystal_teleports.option_off:
        for location in warp_locations:
            if location.region not in locations_to_event:
                locations_to_event[location.region] = [location]
            else:
                locations_to_event[location.region].append(location)
    else:
        for location in warp_locations:
            locations.append(location)
    return locations, locations_to_event


def create_pot_locations(options: FlipwitchOptions, locations: List[FlipwitchLocation],
                           locations_to_event: Dict[str, List[FlipwitchLocation]]) -> Tuple[List[FlipwitchLocation], Dict[str, List[FlipwitchLocation]]]:
    if not options.pottery_lottery:
        return locations, locations_to_event
    for location in pot_locations:
        locations.append(location)
    return locations, locations_to_event
