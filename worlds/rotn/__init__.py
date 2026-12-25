from BaseClasses import Tutorial, Region, Item, ItemClassification, logging
from worlds.AutoWorld import WebWorld, World
from typing import List, ClassVar, Type, Dict, TextIO
from math import floor
from copy import deepcopy
from Options import PerGameCommonOptions, OptionError

from .options import RotNOptions, rotn_option_groups, GoalCondition
from .RiftCollections import RotNCollections
from .items import RotNSongItem, RotNFixedItem
from .locations import RotNLocation
from .datagen import getPlayerSpecificIds
from rule_builder.rules import HasGroupUnique, Has, OptionFilter

class RotNWeb(WebWorld):
    theme = "stone"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Rift of the Necrodancer mod for MultiworldGG.",
        "English",
        "setup_en.md",
        "setup/en",
        ["studkid"]
    )]

    option_groups = rotn_option_groups

class RotNWorld(World):
    """
    Rift of the Necrodancer is a rhythm game where you hit monsters to the beat of one of 60+ songs.
    Play through a selection of randomly chosen songs, collecting diamonds
    until you have enough to play and complete the goal song!
    """
    game = "Rift of the Necrodancer"
    options_dataclass: ClassVar[Type[PerGameCommonOptions]] = RotNOptions
    options: RotNOptions

    topology_present = False
    web = RotNWeb()
    ut_can_gen_without_yaml = True

    rift_collection = RotNCollections()
    filler_item_names = list(rift_collection.filler_items.keys())

    item_name_to_id = {name: code for name, code in rift_collection.item_names_to_id.items()}
    location_name_to_id = {name: code for name, code in rift_collection.location_names_to_id.items()}
    item_name_groups = rift_collection.getItemNameGroups()
    location_name_groups = rift_collection.getLocationNameGroups()

    player_mod_data = {}
    player_mod_ids = {}
    player_mod_remmap = {}
    victory_song_name: str = ""
    victory_song_type: int = 0
    location_count: int
    song_diff_order = []
    lowest_diff: int
    highest_diff: int
    int_dict: Dict[int, List[str]]

    glitches_item_name = "Skip Health"
    ut_can_gen_without_yaml = True

    def __init__(self, multiworld, player):
        super().__init__(multiworld, player)
        self.lowest_diff = 60
        self.highest_diff = 0
        self.int_dict = {}
        self.starting_songs: List[str] = []
        self.included_songs: List[str] = []
        self.final_song_ids: set[int] = set()

    def generate_early(self):
        logger = logging.getLogger("RotN")
        # Universal Tracker Support
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        final_song_list = []
        if re_gen_passthrough and self.game in re_gen_passthrough:
            slot_data: dict[str, any] = re_gen_passthrough[self.game]

            if "finalSongIDs" in slot_data:
                final = slot_data.get("finalSongIDs", [])
                self.included_songs = list(final)
                self.location_count = len(self.included_songs) * 2

            self.options.goal_condition.value = slot_data.get("goalCondition")
            self.options.duplicate_song_percentage.value = 0
            self.options.starting_health.value = slot_data.get('startingHealth')
            self.options.max_health.value = slot_data.get('maxHealth')
            self.options.require_health.value = slot_data.get('requireHealth')
            self.options.difficulty_option.value = slot_data.get('difficulty')
            intensity_range = slot_data.get('intensity')
            self.lowest_diff = intensity_range[0]
            self.highest_diff = intensity_range[1]
            
            return

        if len(self.options.difficulty_option.value) == 0:
            self.options.difficulty_option.value = self.options.difficulty_option.default
            logger.warning(f"\nWarning: {self.player_name} has no difficulties selected in difficulty_option.  They should fix their yaml.\nResetting to default value to continue gen.")

        min_diff = min(self.options.min_intensity.value, self.options.max_intensity.value)
        max_diff = max(self.options.min_intensity.value, self.options.max_intensity.value)

        starter_song_count = self.options.starting_song_count.value
        goal_song_pool = self.options.goal_song_pool.value
        filter_error = False

        self.player_mod_data, self.player_mod_ids, self.player_mod_remap = getPlayerSpecificIds(self.options.rotn_mod_data.value, self.rift_collection.mod_remaps)

        while True:
            self.int_dict = {}
            available_song_keys, self.highest_diff, self.lowest_diff = self.rift_collection.getSongsWithSettings(self.options, min_diff, max_diff, self.player_mod_data, self.int_dict)
            self.int_dict = {key: value for key, value in sorted(self.int_dict.items(), key=lambda item: item[0])}
            available_song_keys = self.handle_plando(available_song_keys)
            self.song_diff_order = deepcopy(available_song_keys)

            if len(available_song_keys) > 0:
                # Find the proposed goal songs and add them to a new list
                victory_song_keys = []
                for goal_song_canidate in goal_song_pool:
                    for index, available_song in enumerate(available_song_keys):
                        if goal_song_canidate == available_song:
                            # Include the canidates correlating index to the full list for later use
                            victory_song_keys.append([index, available_song])

                if victory_song_keys:
                    chosen_song_index = self.random.randrange(0, len(victory_song_keys))
                    self.victory_song_name = victory_song_keys[chosen_song_index][1]
                    self.victory_song_type = self.rift_collection.song_items[self.victory_song_name].type
                    # Replace the chosen goal song's index with the index from the full list we saved earlier.
                    chosen_song_index = victory_song_keys[chosen_song_index][0]
                else:
                    chosen_song_index = self.random.randrange(0, len(available_song_keys))
                    self.victory_song_name = available_song_keys[chosen_song_index]
                    self.victory_song_type = self.rift_collection.song_items[self.victory_song_name].type
                #Remove goal song from 
                del available_song_keys[chosen_song_index]
                if self.victory_song_name in self.included_songs:
                    self.included_songs.remove(self.victory_song_name)

                count_needed_for_start = max(0, starter_song_count - len(self.starting_songs))
                if len(available_song_keys) >= count_needed_for_start + 11:
                    final_song_list = [s for s in available_song_keys if s not in self.included_songs]
                    break

            # If the above fails, we want to adjust the difficulty thresholds.
            # Easier first, then harder
            filter_error = True
            if min_diff <= 1 and max_diff >= 40:
                raise OptionError("Failed to find enough songs, even with maximum difficulty thresholds.  (Did you exclude too many songs?)")
            elif min_diff <= 1:
                max_diff += 1
            else:
                min_diff -= 1
            
        if filter_error:
            logger.warning(f"\nWarning: {self.player_name}'s song filtering settings were too restrictive.  {self.player_name} should fix their yaml settings.\nGeneration will continue with the following difficulty ranges ({min_diff} - {max_diff}).")

        self.create_song_pool(final_song_list)

        for song in self.starting_songs:
            self.multiworld.push_precollected(self.create_item(song))

    def handle_plando(self, available_song_keys: List[str]) -> List[str]:
        start_items = self.options.start_inventory.value.keys()
        include_songs = self.options.include_songs.value
        exclude_songs = self.options.exclude_songs.value

        self.starting_songs = [s for s in start_items if s in available_song_keys]

        for song in include_songs:
            if song in available_song_keys and song not in self.starting_songs:
                if self.random.randint(1, 100) < self.options.include_songs_percentage.value:
                    self.included_songs.append(song)

        return [s for s in available_song_keys if s not in start_items
                and s not in exclude_songs]
    
    def create_song_pool(self, available_song_keys: List[str]):
        starting_song_count = self.options.starting_song_count.value
        additional_song_count = self.options.additional_song_count.value

        self.random.shuffle(available_song_keys)

        # First, we must double check if the player has included too many guaranteed songs
        included_song_count = len(self.included_songs)
        if included_song_count > additional_song_count:
            # If so, we want to thin the list, thus let's get the starter songs while we are at it.
            self.random.shuffle(self.included_songs)
            while len(self.included_songs) > additional_song_count:
                next_song = self.included_songs.pop()
                if len(self.starting_songs) < starting_song_count:
                    self.starting_songs.append(next_song)

        # Next, make sure the starting songs are fulfilled
        if len(self.starting_songs) < starting_song_count:
            sphere_one_songs, self.lowest_diff = self.rift_collection.getSphereOneSongs(self, available_song_keys)
            self.random.shuffle(sphere_one_songs)
            for _ in range(len(self.starting_songs), starting_song_count):
                if len(sphere_one_songs) > 0:
                    song_name = sphere_one_songs.pop()
                    self.starting_songs.append(song_name)
                    if song_name in available_song_keys:
                        available_song_keys.remove(song_name)
                else:
                    self.starting_songs.append(self.included_songs.pop())

        # Then attempt to fulfill any remaining songs for interim songs
        if len(self.included_songs) < additional_song_count:
            for _ in range(len(self.included_songs), self.options.additional_song_count):
                if len(available_song_keys) <= 0:
                    break
                self.included_songs.append(available_song_keys.pop())

        self.location_count = 2 * (len(self.starting_songs) + len(self.included_songs))

    def create_item(self, name: str) -> Item:
        if name == self.rift_collection.DIAMOND_NAME:
            return RotNFixedItem(name, ItemClassification.progression_skip_balancing,
                                 self.rift_collection.DIAMOND_CODE, self.player)

        if name == self.rift_collection.HEALTH_NAME:
            return RotNFixedItem(name, ItemClassification.progression_skip_balancing,
                                 self.rift_collection.HEALTH_CODE, self.player)

        if name == self.glitches_item_name:
            return RotNFixedItem(name, ItemClassification.progression_skip_balancing,
                                 None, self.player)
        
        filler = self.rift_collection.filler_items.get(name)
        if filler:
            return RotNFixedItem(name, ItemClassification.filler, filler, self.player)

        trap = self.rift_collection.trap_items.get(name)
        if trap:
            return RotNFixedItem(name, ItemClassification.trap, trap, self.player)
        
        song = self.rift_collection.song_items[name]
        self.final_song_ids.add(song.song_id)
        return RotNSongItem(name, self.player, song)
    
    def get_filler_item_name(self):
        fillerWeights = {key: value for key, value in self.options.filler_weights.items() if value > 0}
        if len(fillerWeights) <= 0:
            fillerWeights = self.rift_collection.filler_weights
        return self.random.choices([filler for filler in fillerWeights.keys()], [weight for weight in fillerWeights.values()], k=1)[0]
    
    def create_items(self) -> None:
        song_keys_in_pool = self.included_songs.copy()

        # Note: Item count will be off if plando is involved.
        item_count = self.get_diamond_count()

        # First add all goal song tokens
        for _ in range(0, item_count):
            self.multiworld.itempool.append(self.create_item(self.rift_collection.DIAMOND_NAME))

        # Add Health Increases
        health_count = self.get_health_count()
        for _ in range(0, health_count):
            self.multiworld.itempool.append(self.create_item(self.rift_collection.HEALTH_NAME))

        # Then add 1 copy of every song
        item_count += len(self.included_songs)
        for song in self.included_songs:
            self.multiworld.itempool.append(self.create_item(song))

        # At this point, if a player is using traps, it's possible that they have filled all locations
        items_left = self.location_count - item_count - health_count
        if items_left <= 0:
            return

        # Fill dupe songs
        dupe_count = floor(items_left * (self.options.duplicate_song_percentage // 100))
        items_left -= dupe_count

        # This is for the extraordinary case of needing to fill a lot of items.
        while dupe_count > len(song_keys_in_pool):
            for key in song_keys_in_pool:
                item = self.create_item(key)
                item.classification = ItemClassification.useful
                self.multiworld.itempool.append(item)

            dupe_count -= len(song_keys_in_pool)
            continue

        # Otherwise add a random assortment of songs
        self.random.shuffle(song_keys_in_pool)
        for i in range(0, dupe_count):
            item = self.create_item(song_keys_in_pool[i])
            item.classification = ItemClassification.useful
            self.multiworld.itempool.append(item)

        # Trap fill
        trapWeights = self.options.trap_weights
        if len(trapWeights) > 0:
            trap_count = round(items_left * (self.options.trap_percentage.value / 100))
            traps = self.random.choices([trap for trap in trapWeights.keys()], [weight for weight in trapWeights.values()], 
                                        k = trap_count)
            items_left -= trap_count
            for trap in traps:
                self.multiworld.itempool.append(self.create_item(trap))

        # Fill remaining filler
        for _ in range(0, items_left):
            self.multiworld.itempool.append(self.create_item(self.get_filler_item_name()))

    def create_regions(self) -> None:
        menu_region = Region("Menu", self.player, self.multiworld)
        self.multiworld.regions += [menu_region]

        # Make a collection of all songs available for this rando.
        # 1. All starting songs
        # 2. All other songs shuffled
        # Doing it in this order ensures that starting songs are first in line to getting 2 locations.
        # Final song is excluded as for the purpose of this rando, it doesn't matter.

        all_selected_locations = self.starting_songs.copy()
        included_song_copy = self.included_songs.copy()

        self.random.shuffle(included_song_copy)
        all_selected_locations.extend(included_song_copy)

        # Adds 2 item locations per song/album to the menu region.
        for name in all_selected_locations:
            health_items = 0

            # Ensures starting songs are sphere 1
            if name not in self.starting_songs:
                health_items = self.rift_collection.getHealthRule(self, name)

            for j in range(2):
                loc = RotNLocation(self.player, f"{name}-{j}", self.rift_collection.song_locations[f"{name}-{j}"], menu_region)
                self.set_rule(loc, Has(name) & (Has(self.rift_collection.HEALTH_NAME, health_items) | Has(self.glitches_item_name)))
                menu_region.locations.append(loc)

    def set_rules(self) -> None:
        diamondRule = Has(self.rift_collection.DIAMOND_NAME, self.get_diamond_win_count()) | [OptionFilter(GoalCondition, GoalCondition.option_song_clears)]
        songRule = HasGroupUnique("Song Item", self.get_song_clear_count()) | [OptionFilter(GoalCondition, GoalCondition.option_diamonds)]
        healthRule = Has(self.rift_collection.HEALTH_NAME, self.get_health_count())
        self.set_completion_rule(diamondRule & songRule & (healthRule | Has(self.glitches_item_name)))

    def create_event(self, name: str) -> Item:
        return RotNFixedItem(name, ItemClassification.progression, None, self.player)

    def get_health_count(self) -> int:
        return self.options.max_health - self.options.starting_health
                      
    def get_diamond_count(self) -> int:
        if(self.options.goal_condition == GoalCondition.option_song_clears):
            return 0

        health_count = self.get_health_count()
        multiplier = self.options.diamond_count_percentage.value / 100.0
        song_count = len(self.starting_songs) + len(self.included_songs)
        return max(1, floor((song_count - health_count) * multiplier))

    
    def get_diamond_win_count(self) -> int:
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        if re_gen_passthrough and self.game in re_gen_passthrough:
            return re_gen_passthrough[self.game].get("diamondWinCount")
        
        multiplier = self.options.diamond_win_percentage.value / 100.0
        diamond_count = self.get_diamond_count()
        return max(1, floor(diamond_count * multiplier))

    def get_song_clear_count(self) -> int:
        re_gen_passthrough = getattr(self.multiworld, "re_gen_passthrough", {})
        if re_gen_passthrough and self.game in re_gen_passthrough:
            return re_gen_passthrough[self.game].get("songClearCount")

        multiplier = self.options.song_clear_percentage / 100.0
        song_count = self.location_count / 2
        return max(1, floor(song_count * multiplier))
    
    def write_spoiler_header(self, spoiler_handle: TextIO):
        spoiler_handle.write(f"Selected Goal Song:              {self.victory_song_name}\n")
        if(self.options.goal_condition != GoalCondition.option_song_clears):
            spoiler_handle.write(f"Diamonds Needed for Goal:        {self.get_diamond_win_count()}\n")
        if(self.options.goal_condition != GoalCondition.option_diamonds):
            spoiler_handle.write(f"Song Clears Needed for Goal:     {self.get_song_clear_count()}\n")
    
    @staticmethod
    def interpret_slot_data(slot_data: dict[str, any]) -> dict[str, any]:
        return slot_data
    
    def fill_slot_data(self):
        return {
            "victoryLocation": self.victory_song_name,
            "victoryType": self.victory_song_type,
            "diamondWinCount": self.get_diamond_win_count(),
            "songClearCount": self.get_song_clear_count(),
            "goalCondition": self.options.goal_condition.value,
            "startingHealth": self.options.starting_health.value,
            "maxHealth": self.options.max_health.value,
            "requireHealth": self.options.require_health.value,
            "gradeNeeded": self.options.grade_needed.value,
            "fullComboNeeded": self.options.full_combo_needed.value,
            "remixes": self.options.include_remix.value,
            "minigameMode": self.options.include_minigames.value,
            "bossMode": self.options.include_boss_battle.value,
            "finalSongIDs": self.final_song_ids,
            "difficulty": list(self.options.difficulty_option),
            "intensity": [self.lowest_diff, self.highest_diff],
            "worldVersion": self.world_version,
            "modData": {pack: [[song[0], song[1]] for song in songs if song[1] in self.final_song_ids]
                        for pack, songs in self.player_mod_data.items()},
            "modRemap": self.player_mod_remap,
        }
