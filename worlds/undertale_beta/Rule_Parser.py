from typing import Tuple, Union, Set, List, Dict, TYPE_CHECKING
import string
import pkgutil
import json
from BaseClasses import Item, Location, Region
import platformdirs
from .Rules import _undertale_is_route, _undertale_exp_available, _undertale_return_reachable_level, _undertale_can_get_inf_gold, _undertale_has_keys, _undertale_return_reachable_atk, _undertale_return_reachable_def, _undertale_return_reachable_hp, _undertale_return_reachable_inv_tier, _undertale_return_reachable_atk_equipment, _undertale_return_reachable_def_equipment
import os
from rule_builder.options import OptionFilter
from rule_builder.field_resolvers import FromOption
from rule_builder.rules import Has, CanReachLocation, CanReachRegion, Rule, True_, False_
from typing import Dict
from rule_builder.rules import CanReachLocation, CanReachRegion

if TYPE_CHECKING:
    from . import UndertaleWorld

regions_list = []

temp_temping = json.loads(pkgutil.get_data(__name__, "data/location_rules.json").decode())
json_info_data = temp_temping["regions"]
room_names: List[str] = json_info_data.keys()
    

class UndertaleItem(Item):
    game: str = "Undertale"


class UndertaleLocation(Location):
    game: str = "Undertale"


def create_regions(world: "UndertaleWorld"):
    regions: Dict[str, Region] = {}
    for room, info in json_info_data.items():
        regions[room] = Region(room, world.player, world.multiworld)
        if "locations" in info.keys():
            for loc, loc_info in info["locations"].items():
                can_add = True
                if "req" in loc_info.keys():
                    if "extra_checks" in loc_info["req"]:
                        if not world.options.bonus_locations:
                            can_add = False
                if can_add:
                    location = UndertaleLocation(world.player, loc, loc_info["id"], regions[room])
                    regions[room].locations.append(location)

    for region in regions.values():
        world.multiworld.regions.append(region)
    for room, info in json_info_data.items():
        if "connections" in info.keys():
            for conn in info["connections"]:
                world.get_region(room).add_exits([conn["destination"]], rules={conn["destination"]: parse_rule_string(conn["rule"], world)})
        

def create_rules(world: "UndertaleWorld"):
    for room, info in json_info_data.items():
        if "locations" in info.keys():
            for loc, loc_info in info["locations"].items():
                world.set_rule(world.get_location(loc),
                     parse_rule_string(loc_info["rule"], world)
                   )
        

def parse_rule_string(rule_string: str, world: "UndertaleWorld") -> Rule[any]:
    parsing = ""
    final_rule: Rule[any] = True_()
    working_rule: Dict[int,Rule[any]] = {}
    working_rule.__setitem__(0, True_())
    working_join: Dict[str] = {}
    working_join.__setitem__(0, "and")
    working_steps = 0
    amount_needs = 1
    last_join_type = "and"
    for character in rule_string:
        if character == "(":
            working_steps += 1
            working_rule[working_steps] = True_()
            parsing = ""
        elif character == ")":
            working_steps -= 1
            if working_join[working_steps] == "and":
                working_rule[working_steps] = working_rule[working_steps] & (working_rule[working_steps+1])
            parsing = ""
        elif character == "&":
            working_join[working_steps] = "and"
            parsing = ""
        elif character == "[":
            parsing = ""
        elif character == "{":
            parsing = ""
        elif character == "]":
            if len(parsing) > 0:
                if working_join[working_steps] == "and":
                    working_rule[working_steps] = working_rule[working_steps] & CanReachRegion(parsing)
            parsing = ""
        elif character == "}":
            if len(parsing) > 0:
                if working_join[working_steps] == "and":
                    working_rule[working_steps] = working_rule[working_steps] & CanReachLocation(parsing)
            parsing = ""
        elif character == "$":
            if len(parsing) > 0:
                if parsing == "can_pay":
                    if working_join[working_steps] == "and":
                        working_rule[working_steps] = working_rule[working_steps] & _undertale_can_get_inf_gold()
            parsing = ""
        elif character == "|":
            if len(parsing) > 0:
                if working_join[working_steps] == "and":
                    working_rule[working_steps] = working_rule[working_steps] & Has(parsing, amount_needs)
            parsing = ""
            amount_needs = 1
        elif character == ";":
            if len(parsing) > 0:
                amount_needs = int(parsing)
            parsing = ""
        elif character != " " or parsing != "":
            parsing += character
    return working_rule[0]