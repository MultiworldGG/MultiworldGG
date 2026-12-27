
import pkgutil
from collections import defaultdict
from typing import Any, Dict, List, Union

import meteorjson

from BaseClasses import Item, ItemClassification, Location, MultiWorld, Region, Tutorial

from worlds.AutoWorld import WebWorld, World

from .Items import RefunctItem, item_table, item_groups
from .Locations import location_table, RefunctLocation, starting_platform, number_platforms_per_cluster, platforms_with_button_on_them, platforms_without_button_ids, platforms_with_button_ids, block_brawl_scores, block_blub_scores, cube_clusters,  pipe_clusters, lift_clusters, jumppad_clusters
from .Options import Goal, RefunctOptions, RenameGrass, RenameFlowers, Cubes, ExtraCubes, refunct_option_groups, ObjectRando, MinigamesLikeliness

from rule_builder.rules import (Rule, CanReachEntrance, Has, HasAll, HasAny, HasFromListUnique, HasGroupUnique,
                                OptionFilter, True_, CanReachLocation, HasGroup)


class RefunctWeb(WebWorld):
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Refunct.",
            "English",
            "setup_en.md",
            "setup/en",
            ["Spineraks"],
        )
    ]


class RefunctWorld(World):
    """
    Refunct is a first-person platformer focused on movement and momentum.
    """

    game: str = "Refunct"
    options_dataclass = RefunctOptions
    option_groups = refunct_option_groups

    web = RefunctWeb()
    ut_can_gen_without_yaml = True
    
    origin_region_name = "10010102"  # Platform 1-2

    item_name_to_id = {name: data.code for name, data in item_table.items()}

    location_name_to_id = {name: data.id for name, data in location_table.items()}
    
    item_name_groups = item_groups

    ap_world_version = "2.2.0"
    
    object_rando_thresholds = [4, 14, 30, 52, 80, 114, 154, 200, 252, 310]
    object_rando_scores = [1, 2, 3, 4, 6, 8, 10, 13, 14, 16, 19, 23, 27, 30, 31, 36, 41, 46, 52, 58, 64, 71, 78, 80, 86, 94, 102, 111, 114, 120, 129, 139, 149, 154, 159, 170, 181, 192, 200, 204, 216, 228, 241, 252, 267, 281, 295, 310, 316, 322]

        
    def get_filler_item_name(self) -> str:
        return ":)"
    
    def generate_early(self):
        self.relocate_seed = self.random.random()  # fine if it's different for UT
        if hasattr(self.multiworld, "re_gen_passthrough"):
            self.regen = self.multiworld.re_gen_passthrough[self.game]
            
            setattr(self.options, "cubes", self.regen["cubes"])
            setattr(self.options, "extra_cubes", self.regen["extra_cubes"])
   

    def create_items(self):
                
        # OG Randomizer Minigame info
        self.set_og_randomizer_order()
        self.set_rando_mountain_order()
        
        items_to_add = []
        locs_force_filler = []

        for name in item_table:
            if "Cluster" in name and name != "Cluster 1":
                items_to_add.append(name)
        items_to_add.append("Ledge Grab")
        items_to_add.append("Progressive Wall Jump")
        items_to_add.append("Progressive Wall Jump")
        items_to_add.append("Jump Pads")
        items_to_add.append("Swim")
        items_to_add.append("Pipes")
        items_to_add.append("Lifts")
            
        self.multiworld.push_precollected(self.create_item("Cluster 1"))
        
        if hasattr(self.multiworld, "re_gen_passthrough"):
            self.amount_of_grass = self.regen["amount_grass"]
            self.required_grass = self.regen["required_grass"]
        else:
            self.amount_of_grass = self.options.amount_of_grass.value
            self.required_grass = (self.options.required_grass_percentage.value * self.amount_of_grass) // 100
        
        for _ in range(self.required_grass):
            items_to_add.append("Grass")
        for _ in range(self.amount_of_grass - self.required_grass):
            items_to_add.append(["Grass", "Useful"])
        for _ in range(250 - self.amount_of_grass):
            items_to_add.append("Flower")
            
            
        # cubes
        cube_bags = []
        total_locs_cubes = 0
        
        if self.options.cubes == Cubes.option_always:
            total_locs_cubes += 18
        if self.options.cubes == Cubes.option_red_cubes_bag:
            cube_bags.append("Red Cubes Bag")
            total_locs_cubes += 18
            
        if self.options.extra_cubes == ExtraCubes.option_always:
            total_locs_cubes += 10
        if self.options.extra_cubes == ExtraCubes.option_red_cubes_bag:
            cube_bags.append("Red Cubes Bag")
            total_locs_cubes += 10
        if self.options.extra_cubes == ExtraCubes.option_green_cubes_bag:
            cube_bags.append("Green Cubes Bag")
            total_locs_cubes += 10
    
        
        cube_bags = sorted(list(set(cube_bags)))
        for c in cube_bags:
            items_to_add.append(c)
        for _ in range(total_locs_cubes - len(cube_bags)):
            items_to_add.append("Flower")
        
        num_unlocks = self.options.number_of_unlocks_per_minigame.value
        if "Vanilla Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Vanilla Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Seeker Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Seeker Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Button Galore Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Button Galore Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
        
        if "OG Randomizer Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("OG Randomizer Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Block Brawl Minigame" in self.minigames:
            for color in ["Reds", "Blues", "Greens", "Yellows"]:
                for _ in range(num_unlocks):
                    items_to_add.append(f"Block Brawl Minigame {color}")
                for _ in range(20 - num_unlocks):
                    items_to_add.append("Flower")
                    
        if "Climb Line Minigame" in self.minigames:
            style = "Line"
            for _ in range(num_unlocks):
                items_to_add.append(f"Climb {style} Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
        if "Climb Spiral Minigame" in self.minigames:
            style = "Spiral"
            for _ in range(num_unlocks):
                items_to_add.append(f"Climb {style} Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
        if "Climb Chaos Minigame" in self.minigames:
            style = "Chaos"
            for _ in range(num_unlocks):
                items_to_add.append(f"Climb {style} Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
        if "Climb Narrow Minigame" in self.minigames:
            style = "Narrow"
            for _ in range(num_unlocks):
                items_to_add.append(f"Climb {style} Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
                    
        if "Block Blub Minigame" in self.minigames:
            for color in ["Reds", "Blues", "Greens", "Yellows"]:
                for _ in range(num_unlocks):
                    items_to_add.append(f"Block Blub Minigame {color}")
                for _ in range(8 - num_unlocks):
                    items_to_add.append("Flower")
                    
        if "Refunct Mountain Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Refunct Mountain Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Rando Mountain Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Rando Mountain Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
        
        if "Funny Bridge Game Minigame" in self.minigames:
            items_to_add.append("Funny Bridge Game Minigame")
        
        if "Clique" in self.minigames:
            items_to_add.append("Clique: Button Activation")
            items_to_add.append("Clique: Feeling of Satisfaction")
            
        if "Custom Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Custom Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
            
        if "Defunct Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Defunct Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
            
        if "Defunct Rando Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Defunct Rando Minigame")
            for _ in range(37 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Relocate Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Relocate Minigame")
            for _ in range(6 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Memory of a Bird Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Memory of a Bird Minigame")
            for _ in range(3 - num_unlocks):
                items_to_add.append("Flower")
                
        if "Trollfunct Minigame" in self.minigames:
            for _ in range(num_unlocks):
                items_to_add.append("Trollfunct Minigame")
            for _ in range(10 - num_unlocks):
                items_to_add.append("Flower")
                
        if self.object_rando == "isolated":
            for _ in range(1):
                items_to_add.append("Object Rando Objects")
                # other 10 are forced placed at thresholds (11 in total because after final threshold)
            for _ in range(39):
                items_to_add.append("Flower")
        if self.object_rando == "shuffled":
            for _ in range(15):
                items_to_add.append("Object Rando Objects")
            for _ in range(35):
                items_to_add.append("Flower")

        if self.options.nerf_minigame_checks.value:
            if "Vanilla Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Vanilla Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            # Seeker Minigame doesn't need locked flowers.
            if "Button Galore Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Button Galore Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "OG Randomizer Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "OG Randomizer Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "Block Brawl Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Block Brawl Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 60)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            # climb line, spiral, and chaos don't need locked flowers since they have so few checks.
            if "Block Blub Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Block Blub Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 24)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "Refunct Mountain Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Refunct Mountain Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "Rando Mountain Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Rando Mountain Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            # Funny Bridge Game Minigame and Clique don't need locked flowers since they have so few checks.
            if "Custom Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Custom Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "Defunct Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Defunct Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if "Defunct Rando Minigame" in self.minigames:
                location_names = [i.name for i in self.multiworld.get_locations(self.player) if "Defunct Rando Minigame" in i.name]
                location_names_el = self.random.sample(location_names, 27)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
            if self.object_rando:
                location_names = [f"Object Rando: {score} point{'' if score == 1 else 's'}" for score in self.object_rando_scores if score not in self.object_rando_thresholds]
                count = 15
                if self.object_rando == "isolated":
                    count = 35
                location_names_el = self.random.sample(location_names, count)
                for loc in location_names_el:
                    if "Flower" in items_to_add:
                        items_to_add.remove("Flower")
                        locs_force_filler.append(loc)
                


        for loc in locs_force_filler:
            items_to_add.append("Flower")                        
        
        effects_and_traps = self.options.effects_and_traps.value
        
        trap_items = []
        for thing, value in effects_and_traps.items():
            trap_items += [thing] * value
        
        if trap_items:
            self.random.shuffle(trap_items)
            for item in trap_items:
                if "Flower" in items_to_add:
                    items_to_add.remove("Flower")
                    items_to_add.append(item)
                    
            
        actual_flowers = []        
        if self.options.rename_flowers.value == RenameFlowers.option_english or self.options.rename_flowers.value == RenameFlowers.option_both:
            actual_flowers += [
                "Rose",
                "Tulip",
                "Sunflower",
                "Lily",
                "Orchid",
                "Gerbera Daisy",
                "Carnation",
                "Hydrangea",
                "Peony",
                "Chrysanthemum",
            ]
        if self.options.rename_flowers.value == RenameFlowers.option_latin or self.options.rename_flowers.value == RenameFlowers.option_both:
            actual_flowers += [
                "Rosa",
                "Tulipa",
                "Helianthus annuus",
                "Lilium",
                "Orchidaceae",
                "Gerbera jamesonii",
                "Dianthus caryophyllus",
                "Hydrangea macrophylla",
                "Paeonia",
                "Chrysanthemum indicum",
            ]
        if actual_flowers:
            for i in range(len(items_to_add)):
                if items_to_add[i] == "Flower":
                    items_to_add[i] = [self.random.choice(actual_flowers), "Filler"]
        
        actual_grasses = []
        if self.options.rename_grass.value == RenameGrass.option_english or self.options.rename_grass.value == RenameGrass.option_both:
            actual_grasses += [
                "Fine fescue",
                "Tall fescue",
                "Kentucky bluegrass",
                "Perennial ryegrass",
                "Bermuda grass",
                "Centipede grass",
                "St. Augustine grass",
                "Zoysia grass",
                "Bahiagrass",
                "Buffalo grass",
                "Blue fescue grass",
                "Little bluestem",
                "Shenandoah switchgrass",
                "Purple fountain grass",
                "Pink muhly grass",
                "Zebra grass",
                "Maiden grass",
                "Pampas grass",
                "Blue oat grass",
                "Feather reed grass",
                "Mexican feather grass",
            ]
        if self.options.rename_grass.value == RenameGrass.option_latin or self.options.rename_grass.value == RenameGrass.option_both:
            actual_grasses += [
                "Festuca rubra",
                "Festuca arundinacea",
                "Poa pratensis",
                "Lolium perenne",
                "Cynodon dactylon",
                "Eremochloa ophiuroides",
                "Stenotaphrum secundatum",
                "Zoysia japonica",
                "Paspalum notatum",
                "Bouteloua dactyloides",
                "Festuca glauca",
                "Schizachyrium scoparium",
                "Panicum virgatum Shenandoah",
                "Pennisetum setaceum Rubrum",
                "Muhlenbergia capillaris",
                "Miscanthus sinensis Zebrinus",
                "Miscanthus sinensis",
                "Cortaderia selloana",
                "Helictotrichon sempervirens",
                "Calamagrostis x acutiflora",
                "Nassella tenuissima",
            ]
        if actual_grasses:
            for i in range(len(items_to_add)):
                if items_to_add[i] == "Grass":
                    items_to_add[i] = self.random.choice(actual_grasses)
                if isinstance(items_to_add[i], list) and items_to_add[i][0] == "Grass":
                    items_to_add[i][0] = self.random.choice(actual_grasses)
        
        if locs_force_filler:
            for item in items_to_add:
                if item == "Flower" or (isinstance(item, list) and item[1] == "Filler"):
                    item = items_to_add.pop(items_to_add.index(item))
                    item_name = item if isinstance(item, str) else item[0]
                    loc = locs_force_filler.pop()
                    self.get_location(loc).place_locked_item(self.create_item(item_name))
                if not locs_force_filler:
                    break
            
        for item in items_to_add:
            if isinstance(item, list):
                self.multiworld.itempool.append(self.create_item(item[0], force_useful=(item[1]=="Useful")))
            else:
                self.multiworld.itempool.append(self.create_item(item))

    def create_regions(self):
        if hasattr(self.multiworld, "re_gen_passthrough"):
            regen = self.multiworld.re_gen_passthrough[self.game]
            if "minigames" in regen:
                self.minigames = regen["minigames"]
            if "seeker_platforms" in regen:
                self.seeker_platforms = regen["seeker_platforms"]
            if "object_rando" in regen:
                self.object_rando = regen["object_rando"]
            if "trollfunct_buttons" in regen:
                self.trollfunct_buttons = regen["trollfunct_buttons"]
                self.trollfunct_platforms = regen["trollfunct_platforms"]
        else:
            # Seeker Minigame info
            all_platforms = platforms_without_button_ids.copy() + platforms_with_button_ids.copy()
            self.seeker_platforms = self.random.sample(all_platforms, 10)
            if self.options.object_rando == ObjectRando.option_no:
                self.object_rando = ""
            if self.options.object_rando == ObjectRando.option_isolated:
                self.object_rando = "isolated"
            if self.options.object_rando == ObjectRando.option_shuffled:
                self.object_rando = "shuffled"
            self.trollfunct_data()
                
            num_minigames = self.options.number_of_minigames.value
            if num_minigames == -1:  # all minigames
                self.minigames = sorted([key._schema for key in MinigamesLikeliness.schema._schema.keys()])
                for minigame, weight in self.options.minigames_likeliness.value.items():
                    if weight == 0 and minigame in self.minigames:  # except weight 0
                        self.minigames.remove(minigame)
            else:
                minigames_weights = self.options.minigames_likeliness.value
                population = list(minigames_weights.keys())
                weights = list(minigames_weights.values())
                k = min(num_minigames, len([w for w in weights if w > 0]))
                self.minigames = []
                for _ in range(k):
                    choice = self.random.choices(population=population, weights=weights, k=1)[0]
                    idx = population.index(choice)
                    self.minigames.append(choice)
                    population.pop(idx)
                    weights.pop(idx)


        regions = []
        
        def load_json_data_dict(data_name: str) -> Union[List[Any], Dict[str, Any]]:
            return meteorjson.loads(pkgutil.get_data(__name__, "data/" + data_name).decode("utf-8-sig"))

        clusters: Dict[int, Any] = load_json_data_dict("clusters.json")
        
        for key in clusters:
            regions.append(Region(f"{key}", self.player, self.multiworld))

        # We now need to add these regions to multiworld.regions so that AP knows about their existence.
        self.multiworld.regions += regions
        
        for loc_name, loc_data in [(a, b) for a, b in location_table.items()]:
            if loc_data.type_of_check == "Button" or \
                loc_data.type_of_check == "Platform" or \
                (self.options.cubes != Cubes.option_never and loc_data.type_of_check == "Cube") or \
                (self.options.extra_cubes != ExtraCubes.option_never and loc_data.type_of_check == "Extra Cube"):
                region = None
                for cluster_key, node_list in clusters.items():
                    if loc_data.id in node_list:
                        region = cluster_key
                        break
                if region is None:
                    raise Exception(f"Could not find region for location {loc_name} with id {loc_data.id}")
                region_object = self.multiworld.get_region(f"{region}", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
            
        if "Vanilla Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Vanilla Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Vanilla"]:
                region_object = self.multiworld.get_region("Vanilla Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Seeker Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Seeker Minigame", self.player, self.multiworld))
            search_for = []
            for id in self.seeker_platforms:
                search_for.append(((id % 10000) // 100, id % 100))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Seeker" and (b.main_nr, b.sub_nr) in search_for]:
                region_object = self.multiworld.get_region("Seeker Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Button Galore Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Button Galore Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Button Galore"]:
                region_object = self.multiworld.get_region("Button Galore Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "OG Randomizer Minigame" in self.minigames:
            self.multiworld.regions.append(Region("OG Randomizer Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "OG Randomizer"]:
                region_object = self.multiworld.get_region("OG Randomizer Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Block Brawl Minigame" in self.minigames:
            for i, color in enumerate(["Reds", "Blues", "Greens", "Yellows"], start=1):
                self.multiworld.regions.append(Region(f"Block Brawl Minigame {color}", self.player, self.multiworld))
                for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Block Brawl" and b.main_nr == i]:
                    region_object = self.multiworld.get_region(f"Block Brawl Minigame {color}", self.player)
                    region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Climb Line Minigame" in self.minigames:
            style = "Line"
            self.multiworld.regions.append(Region(f"Climb {style} Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == f"Climb {style}"]:
                region_object = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Climb Spiral Minigame" in self.minigames:
            style = "Spiral"
            self.multiworld.regions.append(Region(f"Climb {style} Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == f"Climb {style}"]:
                region_object = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Climb Chaos Minigame" in self.minigames:
            style = "Chaos"
            self.multiworld.regions.append(Region(f"Climb {style} Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == f"Climb {style}"]:
                region_object = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Climb Narrow Minigame" in self.minigames:
            style = "Narrow"
            self.multiworld.regions.append(Region(f"Climb {style} Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == f"Climb {style}"]:
                region_object = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Block Blub Minigame" in self.minigames:
            for i, color in enumerate(["Reds", "Blues", "Greens", "Yellows"], start=1):
                self.multiworld.regions.append(Region(f"Block Blub Minigame {color}", self.player, self.multiworld))
                for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Block Blub" and b.main_nr == i]:
                    region_object = self.multiworld.get_region(f"Block Blub Minigame {color}", self.player)
                    region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                    
        if "Refunct Mountain Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Refunct Mountain Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Refunct Mountain"]:
                region_object = self.multiworld.get_region("Refunct Mountain Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
         
        if "Rando Mountain Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Rando Mountain Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Rando Mountain"]:
                region_object = self.multiworld.get_region("Rando Mountain Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Funny Bridge Game Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Funny Bridge Game Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Funny Bridge Game"]:
                region_object = self.multiworld.get_region("Funny Bridge Game Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
        
        if "Clique" in self.minigames:
            self.multiworld.regions.append(Region("Clique", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Clique"]:
                region_object = self.multiworld.get_region("Clique", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
            
        if "Custom Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Custom Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Custom"]:
                region_object = self.multiworld.get_region("Custom Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
            
        if "Defunct Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Defunct Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Defunct"]:
                region_object = self.multiworld.get_region("Defunct Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
            
        if "Defunct Rando Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Defunct Rando Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Defunct Rando"]:
                region_object = self.multiworld.get_region("Defunct Rando Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Relocate Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Relocate Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Relocate"]:
                region_object = self.multiworld.get_region("Relocate Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Memory of a Bird Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Memory of a Bird Minigame", self.player, self.multiworld))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Memory of a Bird"]:
                region_object = self.multiworld.get_region("Memory of a Bird Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if "Trollfunct Minigame" in self.minigames:
            self.multiworld.regions.append(Region("Trollfunct Minigame", self.player, self.multiworld))
            search_for = []
            for id in self.trollfunct_buttons:
                search_for.append(((id % 10000) // 100, id % 100))
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.minigame == "Trollfunct" and (b.main_nr, b.sub_nr) in search_for]:
                region_object = self.multiworld.get_region("Trollfunct Minigame", self.player)
                region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))
                
        if self.object_rando:
            self.multiworld.regions.append(Region("Object Rando Scores", self.player, self.multiworld))
            region_object = self.multiworld.get_region("Object Rando Scores", self.player)
            for loc_name, loc_data in [(a, b) for a, b in location_table.items() if b.type_of_check == "OR"]:
                if loc_data.id % 10000 in self.object_rando_scores:
                    region_object.locations.append(RefunctLocation(self.player, loc_name, loc_data.id, region_object))

        if self.object_rando == "isolated":
            for thr in self.object_rando_thresholds:
                loc = self.get_location(f"Object Rando: {thr} point{'' if thr == 1 else 's'}")
                loc.place_locked_item(self.create_item("Object Rando Objects"))

        
    def set_og_randomizer_order(self):
        # OG Randomizer Minigame info
        dependences = {}
        dependences[13] = [3, 11, 14, 15, # 23, 
                           24, 27]
        dependences[16] = [2, 17, 28]
        dependences[18] = [8]
        dependences[22] = [3, 11, 12, 20, 30]
        
        somewhat_close = {
            1: [2,4,6,10,3],
            2: [1,4,16,17,15,3],
            3: [23,22,12,11,10,1,2,15,13],
            4: [1,2,16,28,5,18,6],
            5: [16,28,18,6,4],
            6: [1,10,4,5,18,7,8,9],
            7: [6,18,8],
            8: [10,9,6,7,18],
            9: [19,11,10,6,8],
            10: [11,3,1,6,8,9,19],
            11: [12,3,1,1,9,19,21,20,30],
            12: [22,23,3,11,20,30],
            13: [24,27,14,15,3,23,11],
            14: [13,15,17,27,24],
            15: [13,14,17,16,2,3],
            16: [17,15,2,1,4,5,38],
            17: [27,14,15,2,16,28],
            18: [4,5,6,7,8],
            19: [21,20,11,10,9],
            20: [30,12,11,21],
            21: [19,20,11],
            22: [30,23,12],
            23: [22,13,12,3,29,24],
            24: [23,22,30,29,25,26,27,14,13],
            25: [24,26,29],
            26: [29,25,24,27],
            27: [14,17,13,24,26],
            28: [17,16,4,5,18],
            29: [26,25,24,23,22,30],
            30: [20,11,12,22,23,29],
        }
        
        self.og_randomizer_order = [1]
        remaining = list(range(2, 31))
        prev_far = 0.5
        while len(remaining) > 0:
            last = self.og_randomizer_order[-1]
            possible_next = []
            close = []
            for r in remaining:
                add = False
                if r in dependences:
                    if any([d in self.og_randomizer_order for d in dependences[r]]):
                        add = True
                else:
                    add = True
                if add:
                    possible_next.append(r)
                    if r in somewhat_close[last]:
                        close.append(r)
            options_next = possible_next
            
            if close and self.random.random() < prev_far:
                options_next = close
            next_cluster = self.random.choice(options_next)
            
            if next_cluster in close:
                prev_far = max(0, prev_far - 0.1)
            else:
                prev_far = 1            

            self.og_randomizer_order.append(next_cluster)
            remaining.remove(next_cluster)
        self.og_randomizer_order.append(31)
    
    def set_rando_mountain_order(self):
        numbers = set(range(1, 32))

        # Always available
        always_available = {1, 2, 3, 4, 5, 10}

        # Bidirectional connections
        bidirectional = [
            (4, 6),
            (8, 18),
            (8, 6),
            (5, 28),
            (16, 28),
            (16, 17),
            (2, 17),
            (15, 17),
            (27, 16),
            (19, 21),
            (21, 20),
            (22, 30),
            (29, 30),
            (29, 25),
            (25, 26),
            (26, 27),
            (17, 27),
            (2, 16),
            (16, 28),
            (5, 18),
            (12, 3),
            (11, 23),
            (11, 12),
            (14, 15),
            (13, 15),
            (13, 11),
            (24, 25),
            (31, 19),
            (20, 31),
            (10, 21),
        ]

        # One-way requirements
        directional = [
            (18, 7),
            (8, 7),
            (8, 9),
        ]

        # Nearby weighting
        somewhat_close = {
            1: [2,4,6,10,3],
            2: [1,4,16,17,15,3],
            3: [23,22,12,11,10,1,2,15,13],
            4: [1,2,16,28,5,18,6],
            5: [16,28,18,6,4],
            6: [1,10,4,5,18,7,8,9],
            7: [6,18,8],
            8: [10,9,6,7,18],
            9: [19,11,10,6,8],
            10: [11,3,1,6,8,9,19],
            11: [12,3,1,9,19,21,20,30],
            12: [22,23,3,11,20,30],
            13: [24,27,14,15,3,23,11],
            14: [13,15,17,27,24],
            15: [13,14,17,16,2,3],
            16: [17,15,2,1,4,5,28],
            17: [27,14,15,2,16,28],
            18: [4,5,6,7,8],
            19: [21,20,11,10,9],
            20: [30,12,11,21],
            21: [19,20,11],
            22: [30,23,12],
            23: [22,13,12,3,29,24],
            24: [23,22,30,29,25,26,27,14,13],
            25: [24,26,29],
            26: [29,25,24,27],
            27: [14,17,13,24,26],
            28: [17,16,4,5,18],
            29: [26,25,24,23,22,30],
            30: [20,11,12,22,23,29],
        }

        prereqs = defaultdict(set)

        # One-way prerequisites
        for a, b in directional:
            prereqs[b].add(a)

        # Bidirectional neighbor rules
        neighbors = defaultdict(set)
        for a, b in bidirectional:
            neighbors[a].add(b)
            neighbors[b].add(a)

        result = [1]
        placed = {1}

        while len(result) < 31:
            candidates = []

            for n in numbers - placed:

                # 31 must be last
                if n == 31 and len(result) != 30:
                    continue

                # Directional prereqs
                if not prereqs[n].issubset(placed):
                    continue

                # Must connect to something already placed
                if n not in always_available:
                    if neighbors[n] and not (neighbors[n] & placed):
                        continue

                candidates.append(n)

            if not candidates:
                raise RuntimeError("No valid candidates available")

            previous = result[-1]

            weights = []

            for n in candidates:
                weight = 1.0

                # Higher numbers slightly favored earlier
                progress = len(result) / 31
                early_bonus = (1.0 - progress) * (n / 31) * 3
                weight += early_bonus

                # Nearby platforms more likely after previous
                if n in somewhat_close.get(previous, []):
                    weight += 5

                # Strong extra bonus for direct bidirectional connections
                if n in neighbors.get(previous, set()):
                    weight += 4

                weights.append(max(weight, 0.01))

            choice = self.random.choices(candidates, weights=weights, k=1)[0]

            result.append(choice)
            placed.add(choice)

        self.rando_mountain_order = result


    def set_object_rando_groups(self, connections):
        cube_connections = [
            (
                10010402,
                10060401,
            ),
            (
                10010703,
                10060701,
            ),
            (
                10010801,
                10060802,
            ),
            (
                10010810,
                10060801,
            ),
            (
                10010907,
                10060901,
            ),
            (
                10011002,
                10061001,
            ),
            (
                10011202,
                10061201,
            ),
            (
                10011303,
                10061301,
            ),
            (
                10011402,
                10061401,
            ),
            (
                10011803,
                10061801,
            ),
            (
                10012101,
                10062101,
            ),
            (
                10012101,
                10062102,
            ),
            (
                10012302,
                10062301,
            ),
            (
                10012701,
                10062701,
            ),
            (
                10012809,
                10062801,
            ),
            (
                10012901,
                10062901,
            ),
            (
                10012903,
                10062902,
            ),
            (
                10013004,
                10063001,
            ),
        ]
        for (a,b) in cube_connections:
            connections.append([a+1000000,b+1000000])

        unlocks = [11010102]

        all_object_rando_items = [
            *[11010000 + i * 100 + j for i in range(1, 32) for j in range(1, number_platforms_per_cluster[i] + 1)],
            *[11030000 + i * 100 + j for i in range(1, 32) for j in range(1, pipe_clusters.get(i, 0) + 1)],
            *[11040000 + i * 100 + j for i in range(1, 32) for j in range(1, lift_clusters.get(i, 0) + 1)],
            *[11050000 + i * 100 + j for i in range(1, 32) for j in range(1, jumppad_clusters.get(i, 0) + 1)],
            *[11060000 + i * 100 + j for (i, j) in cube_clusters],
        ]
        all_object_rando_locs_platforms = [11010000 + i * 100 + j for i in range(1, 32) for j in range(1, number_platforms_per_cluster[i] + 1)]
        all_object_rando_locs_cubes = [11060000 + i * 100 + j for (i, j) in cube_clusters]

        # remove annoying underwater platform
        all_object_rando_items.remove(11011802)
        all_object_rando_locs_platforms.remove(11011802)

        reachable_items = [11010102]
        unlocked_but_not_reachable_items = []
        not_unlocked_but_reachable_items = []
        not_unlocked_not_reachable_items = [item for item in all_object_rando_items if item not in reachable_items]
        full_info = []

        while not_unlocked_but_reachable_items or not_unlocked_not_reachable_items:
            next_item = None
            if self.random.uniform(0, 1) < 0.5:
                if not_unlocked_but_reachable_items:
                    next_item = self.random.choice([item for item in not_unlocked_but_reachable_items])
            if not next_item:
                next_item = self.random.choice([item for item in not_unlocked_but_reachable_items + not_unlocked_not_reachable_items])
            unlocks.append(next_item)
            unlocked_but_not_reachable_items.append(next_item)

            # remove from all_object_rando_items
            if next_item in not_unlocked_but_reachable_items:
                not_unlocked_but_reachable_items.remove(next_item)
            else:
                not_unlocked_not_reachable_items.remove(next_item)

            # check if there is a connection from reachable to unlocked_but_not_reachable_items
            done = False
            while not done:
                done = True
                for connection in connections:
                    a = connection[0]
                    b = connection[1]
                    if a in reachable_items:
                        if b in unlocked_but_not_reachable_items:
                            reachable_items.append(b)
                            unlocked_but_not_reachable_items.remove(b)
                            done = False
                        elif b in not_unlocked_not_reachable_items:
                            not_unlocked_but_reachable_items.append(b)
                            not_unlocked_not_reachable_items.remove(b)
                            done = False
            score = len([item for item in reachable_items if item in all_object_rando_locs_platforms]) \
                + len([item for item in reachable_items if item in all_object_rando_locs_cubes]) * 5
            full_info.append((next_item, score))

        self.object_rando_max = score
        groups = []
        current_group = []
        ind_threshold = 0
        threshold = self.object_rando_thresholds[ind_threshold]
        last_c = 0
        for (a,c) in full_info:
            while last_c >= threshold:
                groups.append(current_group)
                current_group = []
                ind_threshold += 1
                if ind_threshold < len(self.object_rando_thresholds):
                    threshold = self.object_rando_thresholds[ind_threshold]
                else:
                    threshold = 999999999
            current_group.append(a)
            last_c = c
        groups.append(current_group)

        self.object_rando_groups = groups
        
    def trollfunct_data(self):
        connections = meteorjson.loads(pkgutil.get_data(__name__, "data/" + "connections_OR.json").decode("utf-8-sig"))
                    
        # connections is a list of tuples (a,b) which means there is a connection from object a to b
        randomsample = self.random.sample(sorted(platforms_with_button_on_them), 10)
        need_to_reach = [11010000 + a * 100 + b for (a,b) in randomsample]
        starting_platform = 11010102
        # the need_to_reach is a list of objects that need to be reached with a path from the starting_platforms
        # design a random relatively sparse set of objects such that there is a path to each of the need_to_reach objects
        
        # Build adjacency list
        adjacency = {}
        for a, b in connections:
            adjacency.setdefault(a, []).append(b)

        # Randomize the order in which connections are considered
        for a in adjacency:
            self.random.shuffle(adjacency[a])

        # Find paths from the starting platform to all targets
        result = []
        included = set()
        reachable = {starting_platform}

        for target in need_to_reach:
            if target in reachable:
                continue

            # BFS
            queue = [starting_platform]
            previous = {starting_platform: None}

            while queue and target not in previous:
                current = queue.pop(0)

                for neighbor in adjacency.get(current, []):
                    if neighbor not in previous:
                        previous[neighbor] = current
                        queue.append(neighbor)

            # Reconstruct path
            if target not in previous:
                continue

            path = []
            current = target
            while current != starting_platform:
                parent = previous[current]
                path.append((parent, current))
                current = parent

            path.reverse()

            # Add only connections we haven't already included
            for connection in path:
                if connection not in included:
                    result.append(connection)
                    included.add(connection)

            # Remember all reachable objects
            reachable.update(x for connection in path for x in connection)
        need_platforms = list(set(x for connection in result for x in connection))
        self.trollfunct_buttons = [11000000 + a * 100 + b for (a,b) in [platforms_with_button_on_them[i] for i in randomsample]]
        self.trollfunct_platforms = need_platforms + self.trollfunct_buttons
        
    def set_rules(self):    
        
        def load_json_data_list_of_lists(data_name: str) -> List[List[Any]]:
            return meteorjson.loads(pkgutil.get_data(__name__, "data/" + data_name).decode("utf-8-sig"))    
        all_connections = load_json_data_list_of_lists("connections.json")
        connections_OR = load_json_data_list_of_lists("connections_OR.json")
        connections_TF = load_json_data_list_of_lists("connections_OR.json")
        
        cube_reqs = {}
        if self.options.cubes == Cubes.option_always:
            cube_reqs["Cubes"] = None
        if self.options.cubes == Cubes.option_red_cubes_bag:
            cube_reqs["Cubes"] = "Red Cubes Bag"
        if self.options.extra_cubes == ExtraCubes.option_always:
            cube_reqs["Extra Cubes"] = None
        if self.options.extra_cubes == ExtraCubes.option_red_cubes_bag:
            cube_reqs["Extra Cubes"] = "Red Cubes Bag"
        if self.options.extra_cubes == ExtraCubes.option_green_cubes_bag:
            cube_reqs["Extra Cubes"] = "Green Cubes Bag"
                
        for connection in all_connections:
            a = connection[0]
            b = connection[1]
            abis = connection[2:]
            abis = [cube_reqs.get(abi, None) if abi in cube_reqs else abi for abi in abis]
            abis += [None] * (4 - len(abis))  # pad with None
                    
            c1 = ((a - 10010000) % 10000) // 100
            c2 = ((b - 10010000) % 10000) // 100
            region_a = self.multiworld.get_region(f"{a}", self.player)
            region_b = self.multiworld.get_region(f"{b}", self.player)
            name = f"{a} to {b} | {abis}"
            
            rule = (
                Has(f"Cluster {c1}")
                & Has(f"Cluster {c2}")
            )
            if abis[0] is not None:
                rule &= Has(abis[0], count=abis[1])
            if abis[2] is not None:
                rule &= Has(abis[2], count=abis[3])
            self.create_entrance(region_a, region_b, rule, name)

                    
        possible_final_platforms = [i for i,j in location_table.items() if j.type_of_check == "Platform"]

        if hasattr(self.multiworld, "re_gen_passthrough"):
            self.goal = [self.regen["goal_t"], (self.regen["goal_c"], self.regen["goal_p"])]
            self.goal_known = self.regen["goal_known"]
        else:
            self.goal = None
                # option_button_31_1 = 0
                # option_button_1_1 = 1
                # option_random_known_button = 2
                # option_random_unknown_button = 3
                # option_platform_1_5 = 4
                # option_platform_21_1 = 5
                # option_platform_29_2 = 6
                # option_random_known_platform = 7
                # option_random_unknown_platform = 8
                # option_random_known = 9
                # option_random_unknown = 10
            if self.options.goal.value == Goal.option_button_31_1:
                self.goal = ("B", (31,1))
            elif self.options.goal.value == Goal.option_button_1_1:
                self.goal = ("B", (1,1))
            elif self.options.goal.value == Goal.option_random_known_button or self.options.goal.value == Goal.option_random_unknown_button:
                valid_candidates = list(platforms_with_button_on_them.values())
                finish_button = self.random.choice(valid_candidates)
                self.goal = ("B", (finish_button[0], finish_button[1]))
            elif self.options.goal.value == Goal.option_platform_1_5:
                self.goal = ("P", (1,5))
            elif self.options.goal.value == Goal.option_platform_21_1:
                self.goal = ("P", (21,1))
            elif self.options.goal.value == Goal.option_platform_29_2:
                self.goal = ("P", (29,2))
            elif self.options.goal.value == Goal.option_random_known_platform or self.options.goal.value == Goal.option_random_unknown_platform:
                valid_candidates = possible_final_platforms
                finish_platform_name = self.random.choice(valid_candidates)
                self.goal = ("P", (int(finish_platform_name.split(" ")[1].split("-")[0]), int(finish_platform_name.split(" ")[1].split("-")[1])))
            elif self.options.goal.value == Goal.option_random_known or self.options.goal.value == Goal.option_random_unknown:
                if self.random.random() < 0.5:
                    valid_candidates = list(platforms_with_button_on_them.values())
                    finish_button = self.random.choice(valid_candidates)
                    self.goal = ("B", (finish_button[0], finish_button[1]))
                else:
                    valid_candidates = possible_final_platforms
                    finish_platform_name = self.random.choice(valid_candidates)
                    self.goal = ("P", (int(finish_platform_name.split(" ")[1].split("-")[0]), int(finish_platform_name.split(" ")[1].split("-")[1])))
            self.goal_known = self.options.goal.value not in [Goal.option_random_unknown, Goal.option_random_unknown_button, Goal.option_random_unknown_platform]

        victory_location_name = f"{'Button' if self.goal[0] == 'B' else 'Platform'} {self.goal[1][0]}-{self.goal[1][1]}"
        # self.get_location(victory_location_name).address = None
        self.get_location(victory_location_name).place_locked_item(
            self.create_item("Goal Location")
        )

        if self.goal_known:
            self.set_completion_rule(
                CanReachLocation(victory_location_name)
                & HasGroup("Grasses", count=self.required_grass)
            )
        else:
            self.set_completion_rule(
                Has("Goal Location")
                & HasGroup("Grasses", count=self.required_grass)
            )
        
        
        # minigames
        if "Vanilla Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Vanilla Minigame", self.player)
            region_a.connect(region_b, f"Enter Vanilla Minigame", 
                Has("Vanilla Minigame"))
            
        if "Seeker Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Seeker Minigame", self.player)
            region_a.connect(region_b, f"Enter Seeker Minigame", 
                Has("Seeker Minigame"))
            
        if "Button Galore Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Button Galore Minigame", self.player)
            region_a.connect(region_b, f"Enter Button Galore Minigame", 
                Has("Button Galore Minigame"))
        
        if "OG Randomizer Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("OG Randomizer Minigame", self.player)
            region_a.connect(region_b, f"Enter OG Randomizer Minigame", 
                Has("OG Randomizer Minigame"))
            
        if "Block Brawl Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            for color in ["Reds", "Blues", "Greens", "Yellows"]:
                region_b = self.multiworld.get_region(f"Block Brawl Minigame {color}", self.player)
                region_a.connect(region_b, f"Enter Block Brawl Minigame {color}", 
                    Has(f"Block Brawl Minigame {color}"))
                for i, score in enumerate(block_brawl_scores):
                    loc_name = f"Block Brawl Minigame: {color} Score {score}"
                    location = self.get_location(loc_name)
                    num_colors_needed = i // 5 + 1
                    self.set_rule(location, HasGroupUnique(f"Block Brawl Cubes", num_colors_needed))
                                        
        if "Climb Line Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            style = "Line"
            region_b = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
            region_a.connect(region_b, f"Enter Climb {style} Minigame", 
                Has(f"Climb {style} Minigame"))
                    
        if "Climb Spiral Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            style = "Spiral"
            region_b = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
            region_a.connect(region_b, f"Enter Climb {style} Minigame", 
                Has(f"Climb {style} Minigame"))
                    
        if "Climb Chaos Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            style = "Chaos"
            region_b = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
            region_a.connect(region_b, f"Enter Climb {style} Minigame", 
                Has(f"Climb {style} Minigame"))
                     
        if "Climb Narrow Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            style = "Narrow"
            region_b = self.multiworld.get_region(f"Climb {style} Minigame", self.player)
            region_a.connect(region_b, f"Enter Climb {style} Minigame", 
                Has(f"Climb {style} Minigame"))
                    
        if "Block Blub Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            for color in ["Reds", "Blues", "Greens", "Yellows"]:
                region_b = self.multiworld.get_region(f"Block Blub Minigame {color}", self.player)
                region_a.connect(region_b, f"Enter Block Blub Minigame {color}", 
                    Has(f"Block Blub Minigame {color}"))
                for i, score in enumerate(block_blub_scores):
                    loc_name = f"Block Blub Minigame: {color} Score {score}"
                    location = self.get_location(loc_name)
                    num_colors_needed = i // 2 + 1
                    self.set_rule(location, HasGroupUnique(f"Block Blub Cubes", num_colors_needed))
            
        if "Refunct Mountain Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Refunct Mountain Minigame", self.player)
            region_a.connect(region_b, f"Enter Refunct Mountain Minigame", 
                Has("Refunct Mountain Minigame"))
            
        if "Rando Mountain Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Rando Mountain Minigame", self.player)
            region_a.connect(region_b, f"Enter Rando Mountain Minigame", 
                Has("Rando Mountain Minigame"))
            
        if "Funny Bridge Game Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Funny Bridge Game Minigame", self.player)
            region_a.connect(region_b, f"Enter Funny Bridge Game Minigame", 
                Has("Funny Bridge Game Minigame"))
        
        if "Clique" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Clique", self.player)
            region_a.connect(region_b, f"Enter Clique")
            location = self.get_location("Clique: The Button")
            self.set_rule(location, Has("Clique: Button Activation"))
            
        if "Custom Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Custom Minigame", self.player)
            region_a.connect(region_b, f"Enter Custom Minigame", 
                Has("Custom Minigame"))
            
        if "Defunct Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Defunct Minigame", self.player)
            region_a.connect(region_b, f"Enter Defunct Minigame", 
                Has("Defunct Minigame"))
            
        if "Defunct Rando Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Defunct Rando Minigame", self.player)
            region_a.connect(region_b, f"Enter Defunct Rando Minigame", 
                Has("Defunct Rando Minigame"))
            
        if "Relocate Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Relocate Minigame", self.player)
            region_a.connect(region_b, f"Enter Relocate Minigame", 
                Has("Relocate Minigame"))
            
        if "Memory of a Bird Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Memory of a Bird Minigame", self.player)
            region_a.connect(region_b, f"Enter Memory of a Bird Minigame", 
                Has("Memory of a Bird Minigame"))
            
        if "Trollfunct Minigame" in self.minigames:
            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Trollfunct Minigame", self.player)
            region_a.connect(region_b, f"Enter Trollfunct Minigame", 
                Has("Trollfunct Minigame"))
        
        if self.object_rando:
            self.set_object_rando_groups(connections_OR)

            region_a = self.multiworld.get_region("10010102", self.player)
            region_b = self.multiworld.get_region("Object Rando Scores", self.player)
            region_a.connect(region_b)

            needed = 1
            for i, score in enumerate(self.object_rando_scores):
                loc = self.get_location(f"Object Rando: {score} point{'' if score == 1 else 's'}")
                self.set_rule(loc, Has("Object Rando Objects", needed))
                if score in self.object_rando_thresholds:
                    needed = min(needed+1, len(self.object_rando_thresholds)+1)
            

    def create_item(self, name: str, force_useful = False) -> Item:
        item_data = item_table[name]
        if force_useful:
            item = RefunctItem(name, ItemClassification.useful, item_data.code, self.player)
        else:
            item = RefunctItem(name, item_data.classification, item_data.code, self.player)
        return item

    def fill_slot_data(self):
        """
        make slot data, which consists of refunct_data, options, and some other variables.
        """
        slot_data = {}
        
        slot_data["amount_grass"] = self.amount_of_grass
        slot_data["required_grass"] = self.required_grass
        
        slot_data["goal_t"] = self.goal[0]
        slot_data["goal_c"] = self.goal[1][0]
        slot_data["goal_p"] = self.goal[1][1]
        slot_data["goal_known"] = self.goal_known
            
        slot_data["cubes"] = self.options.cubes.value
        slot_data["extra_cubes"] = self.options.extra_cubes.value
            
        slot_data["seeker_platforms"] = self.seeker_platforms
        slot_data["og_randomizer_order"] = self.og_randomizer_order
        slot_data["rando_mountain_order"] = self.rando_mountain_order

        slot_data["object_rando"] = self.object_rando
        if self.object_rando:
            slot_data["object_rando_groups"] = self.object_rando_groups
            slot_data["object_rando_thresholds"] = self.object_rando_thresholds
            slot_data["object_rando_scores"] = self.object_rando_scores
            slot_data["object_rando_max"] = self.object_rando_max

        slot_data["trollfunct_platforms"] = self.trollfunct_platforms
        slot_data["trollfunct_buttons"] = self.trollfunct_buttons
        
        slot_data["minigames"] = self.minigames
        slot_data["has_clique"] = "Clique" in self.minigames
        slot_data["relocate_minigame_seed"] = self.relocate_seed

        slot_data["death_link"] = self.options.death_link.value
        
        slot_data["ap_world_version"] = self.ap_world_version
        
        slot_data["see_other_players"] = self.options.see_other_players.value

        return slot_data

    @staticmethod
    def interpret_slot_data(slot_data: Dict[str, Any]) -> Dict[str, Any]:
        return slot_data
