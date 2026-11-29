from BaseClasses import Item, Location
from .Locations import grinch_locations_to_id, grinch_locations, GrinchLocation, get_location_names_per_category, GrinchLocationData
from .Items import (grinch_items_to_id, GrinchItem, ALL_ITEMS_TABLE, MISC_ITEMS_TABLE, get_item_names_per_category,
                    TRAPS_TABLE, MOVES_TABLE, USEFUL_ITEMS_TABLE, EVENT_TABLE, SUPADOW_TABLE)
from .Regions import connect_regions
from .Rules import set_location_rules

from .Client import *
from typing import ClassVar

from worlds.AutoWorld import World
from Options import OptionError

from .GrinchOptions import GrinchOptions, GrinchWeb


class GrinchWorld(World):
    """
    The Grinch is a 2000 platform video game loosely based on the film How the Grinch Stole Christmas. As the Grinch, 
    the player can jump, ground pound, and use his smelly breath to guide his way through various obstacles in the game.
    """
    game: ClassVar[str] = "The Grinch"
    options_dataclass = GrinchOptions
    options: GrinchOptions
    topology_present = True # not an open world game, very linear, allows "Paths" in spoiler log
    item_name_to_id: ClassVar[dict[str, int]] = grinch_items_to_id()
    location_name_to_id: ClassVar[dict[str, int]] = grinch_locations_to_id()
    # required_client_version = (0, 6, 7) # Unused atm, replaced by ap.json
    item_name_groups = get_item_names_per_category()
    location_name_groups = get_location_names_per_category()
    web = GrinchWeb()
    glitches_item_name = grinch_items.events.GLITCHED_LOGIC_ITEM
    using_ut: bool  # so we can check if we're using UT only once
    songs_chosen: dict

    ut_can_gen_without_yaml = True  # class var that tells it to ignore the player YAML

    def __init__(self, *args, **kwargs):  # Pulls __init__ function and takes control from there in BaseClasses.py
        self.origin_region_name: str = "Mount Crumpit"
        super(GrinchWorld, self).__init__(*args, **kwargs)
        self.songs_chosen = {}

    def generate_early(self) -> None:  # Special conditions changed before generation occurs
        from CommonClient import logger
        if self.options.ring_link == 1 and self.options.unlimited_eggs == 1:
            raise OptionError("Cannot enable both unlimited rotten eggs and ring links. You can only enable one of " +
                f"these at a time. The following player's YAML needs to be fixed: {self.player_name}")

        # if self.options.randomize_sleigh_parts and "Submarine World" in self.options.exclude_environments:
        #     self.multiworld.push_precollected(self.create_item("Twin-End Tuba"))
        #     raise logger.warning(f"Player {self.player_name} is not randomizing sleigh parts." +
        #         "But excluded the Submarine World environment. Giving the player Twin-End Tuba.")

        # Total available weight sum of filler items.
        # If this is 0, it means no filler was provided by the user, which will cause generation errors as there will
        #   be not enough items for all defined locations. Later this can be changed to default item and this get removed.
        total_fillerweights = sum(self.options.filler_weight[filler] for filler in self.options.filler_weight.keys())
        if total_fillerweights <= 0:
            logger.warning(f"Player {self.player_name} has all filler weights set to 0. Using Presents instead for filler.")

        total_trapweights = sum(self.options.trap_weight[trap] for trap in self.options.trap_weight.keys())
        if total_trapweights <= 0 and self.options.trap_percentage >= 1:
            raise OptionError("Cannot begin generation as no trap options are defined. At least one trap item " +
                f"must have a weight of at least 1. The following player's YAML needs to be fixed: {self.player_name}")

        # if self.options.reduced_cutscenes and self.options.giftsanity:
        #     raise OptionError("Cannot enable reduced_cutscenes and giftsanity due to a clash of addresses " +
        #         f"that can prevent locations from sending properly. The following player's YAML needs to be fixed: {self.player_name}")

        if self.options.music_rando.value == 1:
            for music_enabled_region, region_data in ALL_REGIONS_INFO.items():
                if region_data.allow_music_rando:
                    self.songs_chosen[music_enabled_region] = self.random.randint(2, 22)

        # this handles all related logical UT things
        if hasattr(self.multiworld, "re_gen_passthrough"):
            if self.game in self.multiworld.re_gen_passthrough:
                slot_data = self.multiworld.re_gen_passthrough[self.game]
                self.using_ut = True
                # print(slot_data)
                self.options.unlimited_eggs.value = slot_data["unlimited_eggs"]
                self.options.starting_area.value = slot_data["starting_area"]
                self.options.exclude_environments.value = ["exclude_environments"]
                self.options.giftsanity.value = slot_data["giftsanity"]
                self.options.progressive_vacuums.value = slot_data["progressive_vacuums"]
                self.options.missionsanity.value = slot_data["missionsanity"]
                self.options.supadow_minigames.value = slot_data["supadow_minigames"]
                self.options.move_rando.value = slot_data["move_rando"]
                self.options.moves_to_randomize.value = slot_data["moves_to_randomize"]
                self.options.gadget_rando.value = slot_data["gadget_rando"]
                self.options.gadgets_to_randomize.value = slot_data["gadgets_to_randomize"]
                self.options.exclude_gc.value = slot_data["exclude_gc"]
                self.options.progressive_gadgets.value = slot_data["progressive_gadgets"]
                self.options.killsanity.value = slot_data["killsanity"]
                self.options.misc_checks.value = slot_data["misc_checks"]
                self.options.randomize_mission_items.value = slot_data["randomize_mission_items"]
                self.options.randomize_sleigh_parts.value = slot_data["randomize_sleigh_parts"]
                self.options.goal.value = slot_data["goal"]
                self.options.advanced_logic.value = slot_data["advanced_logic"]
                self.options.randomize_vacuum_tubes.value = slot_data["randomize_vacuum_tubes"]
                self.options.language.value = slot_data["language"]
            else:
                self.using_ut = False
        else:
            self.using_ut = False

    def create_regions(self):  # Generates all regions for the multiworld
        connect_regions(self, self.multiworld)

        wv_subareas: set[str] = {
            "Post Office",
            "Clock Tower",
            "City Hall",
        }
        wf_subareas: set[str] = {
            "Civic Center",
            "Ski Resort",
        }
        wd_subareas: set[str] = {
            "Minefield",
            "Power Plant",
            "Generator Building",
        }
        wl_subareas: set[str] = {
            "Scout's Hut",
            "North Shore",
            "Mayor's Villa",
            "Submarine World",
        }

        for location, data in grinch_locations.items():
            # If a location does not have it's associated region created (Ex.: Supadow minigames when they are off),
            # skip the location creation entirely for this particular location
            try:
                region = self.get_region(data.region)
            except KeyError:
                #print(f"Location skipped due to missing region:{location}")
                continue

            if location == "MC - Sleigh Ride - Save Christmas":
                # Place the "Goal" item in the location as an event
                region.add_event(location, "Goal", None, Location, Item)
                continue

            #Exclude bike races for now, since they are not accessible
            if "Bike Race -" in location:
                continue

            # No .value after self.options because UT no likey
            if location == "MC - Unlock the Grinch Copter" and self.options.exclude_gc:
                continue

            # No .value after self.options because UT no likey
            if "Giftsanity" in data.location_group and not self.options.giftsanity:
                continue

            # No .value after self.options because UT no likey
            # if "Missions" in data.location_group and self.options.missionsanity in [0,2]:
            #     continue

            # No .value after self.options because UT no likey
            if "Missionsanity" in data.location_group and not self.options.missionsanity:
                continue

            if "Miscellaneous" in data.location_group and self.options.misc_checks == False:
                continue

            if location == "WV - Squashing All Gifts":
                exclude_wv_squash: bool = False
                for wv_sub in wv_subareas:
                    if wv_sub in self.options.exclude_environments:
                        exclude_wv_squash = True

                if exclude_wv_squash:
                    continue  # Ignores the creation of WV Squashing all Gifts

            elif location == "WF - Squashing All Gifts":
                exclude_wf_squash: bool = False
                for wf_sub in wf_subareas:
                    if wf_sub in self.options.exclude_environments:
                        exclude_wf_squash = True

                if exclude_wf_squash:
                    continue  # Ignores the creation of WF Squashing all Gifts

            elif location == "WD - Squashing All Gifts":
                exclude_wd_squash: bool = False
                for wd_sub in wd_subareas:
                    if wd_sub in self.options.exclude_environments:
                        exclude_wd_squash = True

                if exclude_wd_squash:
                    continue  # Ignores the creation of WD Squashing all Gifts

            elif location == "WL - Squashing All Gifts":
                exclude_wl_squash: bool = False
                for wl_sub in wl_subareas:
                    if wl_sub in self.options.exclude_environments:
                        exclude_wl_squash = True

                if exclude_wl_squash:
                    continue  # Ignores the creation of WL Squashing all Gifts
            if "Supadow Minigames" in data.location_group and self.options.supadow_minigames == self.options.supadow_minigames.option_none:
                continue
            if "Supadow Minigames" in data.location_group and self.options.supadow_minigames != self.options.supadow_minigames.option_none:
                #Exclude Hard supadow checks if on Easy
                if "Supadow Hard" in data.location_group and self.options.supadow_minigames == self.options.supadow_minigames.option_easy:
                    continue
                # Exclude Real Tough supadow checks if on Hard and bellow
                if "Supadow Real Tough" in data.location_group and self.options.supadow_minigames != self.options.supadow_minigames.option_real_tough:
                    continue
            if "Mission Specific Item Locations" in data.location_group and self.options.randomize_mission_items:
                continue

            if ("WL - Mayor's Villa - Hooking The Mayor's Bed To The Motorboat" in location
                    and not self.options.randomize_mission_items
                    and self.options.exclude_gc
                    and not "Mayor's Villa" in self.options.exclude_environments):
                continue

            if "Hard Require GC" in data.location_group and self.options.exclude_gc:
                continue

            if "Sleigh Parts" in data.location_group and self.options.randomize_sleigh_parts:
                continue

            if ("WL - Submarine World - Twin-End Tuba" in location
                    and "Submarine World" in self.options.exclude_environments
                    and not self.options.randomize_sleigh_parts):
                continue

            if "English" in data.location_group and self.options.language != self.options.language.option_english:
                continue
            if "French" in data.location_group and self.options.language != self.options.language.option_french:
                continue
            if "Spanish" in data.location_group and self.options.language != self.options.language.option_spanish:
                continue
            if "Dutch" in data.location_group and self.options.language != self.options.language.option_dutch:
                continue
            if "Italian" in data.location_group and self.options.language != self.options.language.option_italian:
                continue

            # if "Goal" in data.location_group:
            #     if self.options.goal == self.options.goal.option_sleigh_ride and "MC - Sleigh Ride - Save Christmas" not in location:
            #         continue
            #     if self.options.goal == self.options.goal.option_missions_completed and "MC - Complete Missions Goal" not in location:
            #         continue
            #     if self.options.goal == self.options.goal.option_macguffin_hunt and "MC - Complete MacGuffin Goal" not in location:
            #         continue
            #     if self.options.goal == self.options.goal.option_supadows_completed and "MC - Supadow - Complete Each Supadow in Hardest Difficulty" not in location:
            #         continue
            #     if self.options.goal == self.options.goal.option_squashing_all_gifts and "MC - Squashed all Gifts" not in location:
            #         continue

            # If the region is in the list to be ignored, DON'T create the location and just continue.
            # Ex if Mount Crumpit is in the exclude env list, no locations should exist in Mount Crumpit.
            if region.name in self.options.exclude_environments:
                if "Mount Crumpit" in self.options.exclude_environments:
                    logger.warning(f"Player {self.player_name} has excluded Mount Crumpit, which is where a large number of Sphere 1 locations usually exist.")
                continue

            entry = GrinchLocation(self.player, location, region, data)
            region.locations.append(entry)

    def create_item(self, item: str) -> GrinchItem:  # Creates specific items on demand
        if item in ALL_ITEMS_TABLE.keys():
            return GrinchItem(item, self.player, ALL_ITEMS_TABLE[item])

        raise Exception(f"Invalid item name: {item}")

    def set_skip_balancing(self, item: str) -> GrinchItem: # Creates the item and sets classification of the item to skip balance
        grinch_item: GrinchItem = self.create_item(item)
        grinch_item.classification = ItemClassification.progression_skip_balancing
        return grinch_item

    def set_useful(self, item: str) -> GrinchItem: # Creates the item and sets classification of the item to useful
        grinch_item: GrinchItem = self.create_item(item)
        grinch_item.classification = ItemClassification.useful
        return grinch_item

    def create_items(self):  # Generates all items for the multiworld
        self_itempool: list[GrinchItem] = []
        sub_area_items: dict[str, list[str]] = {
            grinch_items.level_items.WV_WHO_CLOAK: ["Post Office"],
            grinch_items.level_items.WL_SCOUT_CLOTHES: ["Mayor's Villa", "North Shore"],
            grinch_items.level_items.WF_CABLE_CAR_ACCESS_CARD: ["Ski Resort"],
        }
        missionsanity_items: dict[str, list[str]] = {
            grinch_items.level_items.WV_WHO_CLOAK: ["Post Office"],
            grinch_items.level_items.WL_SCOUT_CLOTHES: ["Mayor's Villa", "North Shore"],
            grinch_items.level_items.WL_DRILL: ["North Shore"],
            grinch_items.level_items.WV_PAINT_BUCKET: ["Whoville"],
        }
        sleigh_pieces: set[str] = {
            grinch_items.sleigh_parts.EXHAUST_PIPES,
            grinch_items.sleigh_parts.SKIS,
            grinch_items.sleigh_parts.TIRES,
            grinch_items.sleigh_parts.GPS,
            grinch_items.sleigh_parts.TWIN_END_TUBA,
        }

        # Precollected items is stored per player. First, we must get the current player's starting inventory.
        # From here, we get an AP item list. But, we only care about the name. So we get a list of strings as a result.
        player_start_inv: list[str] = [item.name for item in self.multiworld.precollected_items[self.player]]

        for option in EVENT_TABLE:
            #if "AdvancedLogic" in option and self.options.advanced_logic:
                #self.multiworld.push_precollected(self.create_item(option))

            # if "SleighPartsNotRandomized" in option and not self.options.randomize_sleigh_parts:
            #     self.multiworld.push_precollected(self.create_item(option))

            # if "MissionItemsNotRandomized" in option and not self.options.randomize_mission_items:
            #     self.multiworld.push_precollected(self.create_item(option))

            if grinch_items.events.BEEHIVES_DOOR in option:
                continue
                # self.multiworld.get_location("WF - Putting Beehives In Cabins - Event",
                # self.player).place_locked_item(self.create_item(grinch_items.events.BEEHIVES_DOOR))

        for sleigh_parts in SLEIGH_TABLE:

            # if self.options.goal == self.options.goal.option_macguffin_hunt:
            #     if sleigh_parts in [grinch_items.keys.SLEIGH_ROOM_KEY,
            #         grinch_items.sleigh_parts.EXHAUST_PIPES,
            #         grinch_items.sleigh_parts.SKIS,
            #         grinch_items.sleigh_parts.TIRES,
            #         grinch_items.sleigh_parts.TWIN_END_TUBA,
            #         grinch_items.sleigh_parts.GPS]:
            #         continue
            #     for _ in range(30):
            #         self_itempool.append(self.create_item(grinch_items.keys.MACGUFFIN))

            if grinch_items.keys.SLEIGH_ROOM_KEY in sleigh_parts:
                if self.options.goal == self.options.goal.option_sleigh_ride and not self.options.randomize_sleigh_parts:
                    self_itempool.append(self.create_item(sleigh_parts))
                else:
                    self_itempool.append(self.set_skip_balancing(sleigh_parts))

            if sleigh_parts in sleigh_pieces:
                if self.options.randomize_sleigh_parts:
                    self_itempool.append(self.create_item(sleigh_parts))

                if not self.options.randomize_sleigh_parts:
                    if grinch_items.sleigh_parts.EXHAUST_PIPES in sleigh_parts:
                        self.multiworld.get_location("WV - Exhaust Pipes",
                        self.player).place_locked_item(self.create_item(grinch_items.sleigh_parts.EXHAUST_PIPES))
                    elif grinch_items.sleigh_parts.SKIS in sleigh_parts:
                        self.multiworld.get_location("WF - Skis",
                        self.player).place_locked_item(self.create_item(grinch_items.sleigh_parts.SKIS))
                    elif grinch_items.sleigh_parts.TIRES in sleigh_parts:
                        self.multiworld.get_location("WD - Tires",
                        self.player).place_locked_item(self.create_item(grinch_items.sleigh_parts.TIRES))
                    elif grinch_items.sleigh_parts.TWIN_END_TUBA in sleigh_parts:
                        if not "Submarine World" in self.options.exclude_environments:
                            self.multiworld.get_location("WL - Submarine World - Twin-End Tuba",
                            self.player).place_locked_item(self.create_item(grinch_items.sleigh_parts.TWIN_END_TUBA))
                        else:
                            self.multiworld.push_precollected(self.create_item(grinch_items.sleigh_parts.TWIN_END_TUBA))
                    elif grinch_items.sleigh_parts.GPS in sleigh_parts:
                        self.multiworld.get_location("WL - South Shore - GPS",
                        self.player).place_locked_item(self.create_item(grinch_items.sleigh_parts.GPS))

        for hearts_added in USEFUL_ITEMS_TABLE:
            if hearts_added == grinch_items.useful_items.HEART_OF_STONE:
                for _ in range(4):
                    self_itempool.append(self.create_item(hearts_added))

        for mission_item in MISSION_ITEMS_TABLE:

            if not self.options.randomize_mission_items:

                if grinch_items.level_items.WV_PAINT_BUCKET in mission_item:
                    self.multiworld.get_location("WV - Painting Bucket",
                    self.player).place_locked_item(self.create_item(grinch_items.level_items.WV_PAINT_BUCKET))

                elif grinch_items.level_items.WV_WHO_CLOAK in mission_item:
                    if not "Clock Tower" in self.options.exclude_environments:
                        self.multiworld.get_location("WV - Clock Tower - Who Cloak",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WV_WHO_CLOAK))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WV_WHO_CLOAK))

                elif grinch_items.level_items.WV_HAMMER in mission_item:
                    if not "Clock Tower" in self.options.exclude_environments:
                        self.multiworld.get_location("WV - Clock Tower - Hammer",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WV_HAMMER))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WV_HAMMER))

                elif grinch_items.level_items.WV_SCULPTING_TOOLS in mission_item:
                    if not "City Hall" in self.options.exclude_environments:
                        self.multiworld.get_location("WV - City Hall - Sculpting Tools",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WV_SCULPTING_TOOLS))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WV_SCULPTING_TOOLS))

                elif grinch_items.level_items.WF_GLUE_BUCKET in mission_item:
                    self.multiworld.get_location("WF - Glue Bucket",
                    self.player).place_locked_item(self.create_item(grinch_items.level_items.WF_GLUE_BUCKET))

                elif grinch_items.level_items.WF_CABLE_CAR_ACCESS_CARD in mission_item:
                    self.multiworld.get_location("WF - Cable Car Access Card",
                    self.player).place_locked_item(self.create_item(grinch_items.level_items.WF_CABLE_CAR_ACCESS_CARD))

                elif grinch_items.level_items.WD_SCISSORS in mission_item:
                    if not "Minefield" in self.options.exclude_environments:
                        self.multiworld.get_location("WD - Minefield - Scissors",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WD_SCISSORS))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WD_SCISSORS))

                elif grinch_items.level_items.WL_SCOUT_CLOTHES in mission_item:
                    if not "Scout's Hut" in self.options.exclude_environments:
                        self.multiworld.get_location("WL - Scout's Hut - Scout Clothes",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WL_SCOUT_CLOTHES))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WL_SCOUT_CLOTHES))

                elif grinch_items.level_items.WL_DRILL in mission_item:
                    if not "North Shore" in self.options.exclude_environments:
                        self.multiworld.get_location("WL - North Shore - Drill",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WL_DRILL))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WL_DRILL))

                elif grinch_items.level_items.WL_ROPE in mission_item:
                    if not "Mayor's Villa" in self.options.exclude_environments:
                        self.multiworld.get_location("WL - Mayor's Villa - Rope",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WL_ROPE))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WL_ROPE))

                elif grinch_items.level_items.WL_HOOK in mission_item:
                    if not self.options.exclude_gc and not "Mayor's Villa" in self.options.exclude_environments:
                        self.multiworld.get_location("WL - Mayor's Villa - Hook",
                        self.player).place_locked_item(self.create_item(grinch_items.level_items.WL_HOOK))
                    else:
                        self.multiworld.push_precollected(self.create_item(grinch_items.level_items.WL_HOOK))

            if self.options.randomize_mission_items:
                # Only create the item if it doesn't already exist in the player's start inventory.

                # Checks to see if there are any locations in the Sub-area list.
                sub_area_has_no_locations: bool = False

                if mission_item in sub_area_items:
                    sub_area_has_no_locations = True
                    for grinch_reg in sub_area_items[mission_item]:
                        if len(self.get_region(grinch_reg).get_locations()) > 0:
                            sub_area_has_no_locations = False

                # If the item is a sub_area_item that has 0 locations, add it to start inventory
                if sub_area_has_no_locations:
                    self.multiworld.push_precollected(self.create_item(mission_item))
                # Else if the player disables missionsanity, add the item into start inventory
                # No .value after self.options.missionsanity because UT no likey
                elif self.options.goal == self.options.goal.option_missions_completed:
                    self_itempool.append(self.create_item(mission_item))
                # Else, let the multiworld create the item normally.
                else:
                    self_itempool.append(self.set_skip_balancing(mission_item))

        # Add various moves that the user requested.
        for moves_added in MOVES_TABLE:
            # Only create the item if it doesn't already exist in the player's start inventory.

            if self.options.move_rando and moves_added in self.options.moves_to_randomize:
                if moves_added in [grinch_items.moves.SEIZE, grinch_items.moves.PANCAKE, grinch_items.moves.MAX] and self.options.goal == self.options.goal.option_sleigh_ride:
                    self_itempool.append(self.create_item(moves_added))
                else:
                    self_itempool.append(self.set_skip_balancing(moves_added))
            else:
                self.multiworld.push_precollected(self.create_item(moves_added))

        # Adds gadgets
        for gadgets_added in GADGETS_TABLE:

            if gadgets_added == grinch_items.gadgets.GRINCH_COPTER and self.options.exclude_gc:
                continue

            if gadgets_added == grinch_items.gadgets.MARINE_MOBILE and "Submarine World" in self.options.exclude_environments:
                self.multiworld.push_precollected(self.create_item(gadgets_added))
                continue

            if self.options.gadget_rando and gadgets_added in self.options.gadgets_to_randomize:
                if gadgets_added in [grinch_items.gadgets.ROTTEN_EGG_LAUNCHER, grinch_items.gadgets.ROCKET_SPRING, grinch_items.gadgets.MARINE_MOBILE]:
                    if self.options.goal == self.options.goal.option_sleigh_ride:
                        self_itempool.append(self.create_item(gadgets_added))
                    else:
                        self_itempool.append(self.set_skip_balancing(gadgets_added))
                elif gadgets_added == grinch_items.gadgets.GRINCH_COPTER:
                    if self.options.advanced_logic and self.options.goal == self.options.goal.option_sleigh_ride:
                        self_itempool.append(self.create_item(gadgets_added))
                    else:
                        self_itempool.append(self.set_skip_balancing(gadgets_added))
                elif gadgets_added == grinch_items.gadgets.BINOCULARS:
                    if not self.options.advanced_logic:
                        self_itempool.append(self.set_useful(gadgets_added))
                    else:
                        self_itempool.append(self.create_item(gadgets_added))
                else:
                    self_itempool.append(self.create_item(gadgets_added))
            else:
                self.multiworld.push_precollected(self.create_item(gadgets_added))
                continue

        if not self.options.progressive_vacuums:
            if self.options.randomize_vacuum_tubes:
                if self.options.starting_area == self.options.starting_area.option_whoville:
                    self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHOVILLE))
                    for vacuums_added in KEYS_TABLE.keys():
                        if vacuums_added in [grinch_items.keys.PROGRESSIVE_VACUUM_TUBE, grinch_items.keys.WHOVILLE]:
                            continue
                        self_itempool.append((self.create_item(vacuums_added)))
                elif self.options.starting_area == self.options.starting_area.option_who_forest:
                    self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_FOREST))
                    for vacuums_added in KEYS_TABLE.keys():
                        if vacuums_added in [grinch_items.keys.PROGRESSIVE_VACUUM_TUBE, grinch_items.keys.WHO_FOREST]:
                            continue
                        self_itempool.append((self.create_item(vacuums_added)))
                elif self.options.starting_area == self.options.starting_area.option_who_dump:
                    self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_DUMP))
                    for vacuums_added in KEYS_TABLE.keys():
                        if vacuums_added in [grinch_items.keys.PROGRESSIVE_VACUUM_TUBE, grinch_items.keys.WHO_DUMP]:
                            continue
                        self_itempool.append((self.create_item(vacuums_added)))
                elif self.options.starting_area == self.options.starting_area.option_who_lake:
                    self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_LAKE))
                    for vacuums_added in KEYS_TABLE.keys():
                        if vacuums_added in [grinch_items.keys.PROGRESSIVE_VACUUM_TUBE, grinch_items.keys.WHO_LAKE]:
                            continue
                        self_itempool.append((self.create_item(vacuums_added)))
            else:
                self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHOVILLE))
                self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_FOREST))
                self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_DUMP))
                self.multiworld.push_precollected(self.create_item(grinch_items.keys.WHO_LAKE))

        else:
            if self.options.randomize_vacuum_tubes:
                self.multiworld.push_precollected((self.create_item(grinch_items.keys.PROGRESSIVE_VACUUM_TUBE)))
                for _ in range(3):
                    self_itempool.append((self.create_item(grinch_items.keys.PROGRESSIVE_VACUUM_TUBE)))
            else:
                for _ in range(4):
                    self.multiworld.push_precollected(self.create_item(grinch_items.keys.PROGRESSIVE_VACUUM_TUBE))

        for supadow_door in SUPADOW_TABLE:
            if self.options.supadow_minigames != self.options.supadow_minigames.option_none:
                self_itempool.append(self.create_item(supadow_door))

        # Get number of current unfilled locations
        unfilled_locations: int = len(self.multiworld.get_unfilled_locations(self.player)) - len(self_itempool)
        trap_locations: int = int(math.floor(unfilled_locations * (self.options.trap_percentage / 100)))
        filler_locations = unfilled_locations - trap_locations

        # If trap_locations is 0, this will automatically get skipped
        for _ in range(trap_locations):
            # Keys are the individual items, values are the weights based on the option being set
            self_itempool.append(self.create_item(self.get_weighted_filler_item
                (list(self.options.trap_weight.keys()), list(self.options.trap_weight.values()))))

        total_fillerweights = sum(self.options.filler_weight[filler] for filler in self.options.filler_weight.keys())
        for _ in range(filler_locations):
            if total_fillerweights > 0:
                # Keys are the individual items, values are the weights based on the option being set
                self_itempool.append(self.create_item(self.get_weighted_filler_item(
                    list(self.options.filler_weight.keys()), list(self.options.filler_weight.values()))))
            else:
                self_itempool.append(self.create_item(grinch_items.filler_trap.PRESENT))

        self.multiworld.itempool += self_itempool

        def get_classification_description(classification: ItemClassification) -> str:
            """Returns a human-readable description of the ItemClassification flags."""
            descriptions = []

            # Check individual base flags using bitwise AND
            if classification & ItemClassification.progression:
                descriptions.append("Progression")
            if classification & ItemClassification.useful:
                descriptions.append("Useful")
            if classification & ItemClassification.trap:
                descriptions.append("Trap")
            if classification & ItemClassification.skip_balancing:
                descriptions.append("Skip Balancing")
            if classification & ItemClassification.deprioritized:
                descriptions.append("Deprioritized")

            # Handle the case where no specific flags are set (e.g., just filler)
            if not descriptions:
                return "Filler"

            return ", ".join(descriptions)

        for item in self_itempool:
            debug_class_desc = False
            if debug_class_desc:
                desc = get_classification_description(item.classification)
                print(f"{item.name}: {desc}")

    def set_rules(self):
        # Creates an item and make it so it goals the game upon collection
        self.multiworld.completion_condition[self.player] = lambda state: state.has("Goal", self.player)
        # Point to set_location_rules in Rules.py for reference to rules
        set_location_rules(self)

    def get_weighted_filler_item(self, other_filler: list[str], weights_dict: list[int]) -> str:
        # The below does this for deterministic reasons, otherwise if you rolled the same seed, you would get different outcomes.
            local_dict: dict[str, int] = dict(zip(other_filler, weights_dict))
            # local_dict["Present"] = 1
            return self.random.choices(list(local_dict.keys()), list(local_dict.values()))[0]

    # this handles ingame/client related things
    def fill_slot_data(self):
        return {
            "unlimited_eggs": self.options.unlimited_eggs.value,
            "ring_link": self.options.ring_link.value,
            "starting_area": self.options.starting_area.value,
            "exclude_environments": self.options.exclude_environments.value,
            "giftsanity": self.options.giftsanity.value,
            "progressive_vacuums": self.options.progressive_vacuums.value,
            "missionsanity": self.options.missionsanity.value,
            "supadow_minigames": self.options.supadow_minigames.value,
            "move_rando": self.options.move_rando.value,
            "moves_to_randomize": self.options.moves_to_randomize.value,
            "gadget_rando": self.options.gadget_rando.value,
            "gadgets_to_randomize": self.options.gadgets_to_randomize.value,
            "exclude_gc": self.options.exclude_gc.value,
            "progressive_gadgets": self.options.progressive_gadgets.value,
            "killsanity": self.options.killsanity.value,
            "misc_checks": self.options.misc_checks.value,
            "death_link": self.options.death_link.value,
            "damage_rate": self.options.damage_rate.value,
            "music_rando": self.options.music_rando.value,
            "chosen_music": self.songs_chosen,
            "reduced_cutscenes": self.options.reduced_cutscenes.value,
            "randomize_mission_items": self.options.randomize_mission_items.value,
            "randomize_sleigh_parts": self.options.randomize_sleigh_parts.value,
            "teleport_multibind": self.options.teleport_multibind.value,
            "goal": self.options.goal.value,
            "advanced_logic": self.options.advanced_logic.value,
            "randomize_vacuum_tubes": self.options.randomize_vacuum_tubes.value,
            "language": self.options.language.value,
        }

    def generate_output(self, output_directory: str) -> None:
        # print("")
        pass