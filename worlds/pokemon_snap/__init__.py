import os
import pkgutil
from typing import ClassVar, Any

from BaseClasses import MultiWorld, Region, Entrance, Tutorial, ItemClassification
from NetUtils import MultiData
from Options import Option, OptionError
from worlds.AutoWorld import World, WebWorld
from worlds.LauncherComponents import Component, SuffixIdentifier, Type, components, launch_subprocess, icon_paths
from .constants import *
from .items import PokemonSnapItem, PokemonSnapItemCategory, key_item_names, useful_item_names, \
    _all_items, build_item_pool, build_required_item_pool, PokemonSnapItemData, event_item, \
    POKEMON_PIC_NAMES, SIGN_PIC_NAMES, POKEMON_EVENT_NAMES
from .locations import PokemonSnapLocation, PokemonSnapLocationCategory, \
    location_tables, bonus, wonderful, photo_event, goal_event, report_score_name, report_count_name, \
    RNG_LOCATIONS, HARD_LOCATIONS, POKEMON_TO_SLOTS
from .options import PokemonSnapOption, PhotoBonusChecks, FillerItemNamingScheme, PressLToStop, RainbowCloudUnlocks, \
    PokemonRequired, SignsRequired, PokemonReportScoreGoal, PokemonReportScoreStep, PokemonReportCountGoal, \
    PokemonReportCountStep, pokemon_snap_option_groups
from .poses import RNG_POSES, HARD_POSES
from .psnap_settings import PokemonSnapSettings
from .report_score import achievable_report_score, build_scores_by_species
from .rom import PokemonSnapProcedurePatch
from .rules import set_rules


def run_client(*args):
    from settings import get_settings
    snap_options = get_settings()["pokemon_snap_options"]
    if snap_options['use_pj64']:
        from .emu.pj64 import launch
        launch_subprocess(launch, name="PokemonSnapClient", args=args)
    else:
        from .emu.bizhawk import launch
        launch_subprocess(launch, name="PokemonSnapClient", args=args)

# Adds the launcher for our component and our client logo.
icon_paths['pokemon_snap_icon'] = f"ap:{__name__}/icon.png"
components.append(
    Component("Pokemon Snap Client", func=run_client, component_type=Type.CLIENT,
              file_identifier=SuffixIdentifier(".apsnap"), icon="pokemon_snap_icon"))


class PokemonSnapWeb(WebWorld):
    bug_report_page = ""
    theme = "stone"
    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the MultiworldGG Pokemon Snap randomizer.",
        "English",
        "setup_en.md",
        "setup/en",
        ["ArsonAssassin", "SomeJakeGuy", "gerbiljames", "nielrenned", "cobyw"]
    )

    tutorials = [setup_en]
    option_groups = pokemon_snap_option_groups


class PokemonSnapWorld(World):
    """
    Pokemon Snap is a game about taking photographs of monsters to score points.
    """

    game = GAME_NAME
    web = PokemonSnapWeb()

    options_dataclass = PokemonSnapOption
    options: PokemonSnapOption
    topology_present: bool = True

    enabled_location_categories: set[PokemonSnapLocationCategory]
    enabled_regular_poses: set[PokemonSnapLocation]
    enabled_report_score_checks: set[str]
    enabled_report_count_checks: set[str]
    required_client_version = (0, 6, 7)
    item_name_to_id = PokemonSnapItem.get_name_to_id()
    location_name_to_id = PokemonSnapLocation.get_name_to_id()
    item_name_groups = items.item_name_groups
    settings: ClassVar[PokemonSnapSettings]
    start_area: PokemonSnapItemData
    auth: bytes

    def __init__(self, multiworld: MultiWorld, player: int):
        super().__init__(multiworld, player)
        self.enabled_location_categories = set()
        self.enabled_regular_poses = set()
        self.enabled_report_score_checks = set()
        self.enabled_report_count_checks = set()

    def generate_early(self):
        # Deprecated options
        if self.options.hard_checks:
            self.options.include_hard_photos.value = True
            self.options.include_hard_poses.value  = True
        if self.options.rng_checks:
            self.options.include_rng_photos.value = True
            self.options.include_rng_poses.value  = True
        if self.options.enable_left_bumper_to_start_stop:
            self.options.left_bumper_to_start_stop.value = PressLToStop.option_start_with
        if self.options.report_photo_count:
            self.options.report_count_goal.value = PokemonReportCountGoal.special_range_names['vanilla']
            self.options.report_count_step.value = PokemonReportCountStep.special_range_names['vanilla']
        if self.options.report_score_total:
            self.options.report_score_goal.value = PokemonReportScoreGoal.special_range_names['vanilla']
            self.options.report_score_step.value = PokemonReportScoreStep.special_range_names['vanilla']

        # Overrides
        if RainbowCloudUnlocks.PKMN_REPORT_COUNT in self.options.rainbow_cloud_unlocks.value and self.options.report_count_goal.value == 0:
            self.options.report_count_goal.value = PokemonReportCountGoal.special_range_names['vanilla']
        if RainbowCloudUnlocks.PKMN_REPORT_SCORE in self.options.rainbow_cloud_unlocks.value and self.options.report_score_goal.value == 0:
            self.options.report_score_goal.value = PokemonReportScoreGoal.special_range_names['vanilla']
        if RainbowCloudUnlocks.POKEMON_PICTURES in self.options.rainbow_cloud_unlocks.value and self.options.pokemon_pictures_required.value == 0:
            self.options.pokemon_pictures_required.value = PokemonRequired.default
        if RainbowCloudUnlocks.SIGN_PICTURES in self.options.rainbow_cloud_unlocks.value and self.options.sign_pictures_required.value == 0:
            self.options.sign_pictures_required.value = SignsRequired.default
        if not self.options.hard_logic:
            self.options.report_score_goal.value = min(self.options.report_score_goal.value, 200) # Cap score goal for "normal" logic

        # Universal Tracker: use the options the server actually rolled
        passthrough = getattr(self.multiworld, "re_gen_passthrough", {}).get(self.game)
        if passthrough:
            for name, value in passthrough.items():
                option = getattr(self.options, name, None)
                if not isinstance(option, Option):
                    continue  # slot data that isn't an option, e.g. posesanity_poses
                option.value = set(value) if isinstance(option.value, (set, frozenset)) else value

        self.enabled_location_categories = {
            PokemonSnapLocationCategory.NORMAL_PHOTO,
        }

        if self.options.photo_bonuses == PhotoBonusChecks.option_technique_and_multiple:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.WONDERFUL_PHOTO)
            self.enabled_location_categories.add(PokemonSnapLocationCategory.MULTIPLE_PHOTO)
        elif self.options.photo_bonuses == PhotoBonusChecks.option_technique_only:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.WONDERFUL_PHOTO)

        if self.options.special_poses:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.SPECIAL_POSE)
        if self.options.pokemon_signs:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.POKEMON_SIGN)
        if self.options.secret_exits:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.SECRET_EXIT)

        count_goal, count_step = self.options.report_count_goal.value, self.options.report_count_step.value
        if count_goal > 0:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.PHOTO_COUNT)
            self.enabled_report_count_checks.add(report_count_name(count_goal))
            if count_step == PokemonReportCountStep.special_range_names['vanilla']:
                self.enabled_report_count_checks.update(report_count_name(n) for n in [6, 22, 40] if n <= count_goal)
            elif count_step > 0:
                for count in range(count_step, count_goal, count_step):
                    self.enabled_report_count_checks.add(report_count_name(count))

        score_goal, score_step = self.options.report_score_goal.value, self.options.report_score_step.value
        if self.options.report_score_goal.value > 0:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.REPORT_SCORE)
            self.enabled_report_score_checks.add(report_score_name(score_goal * 1000))
            if score_step == PokemonReportScoreStep.special_range_names['vanilla']:
                self.enabled_report_score_checks.update(report_score_name(n) for n in [24_000, 72_500, 130_000] if n <= score_goal * 1000)
            elif score_step > 0:
                for score in range(score_step, score_goal, score_step):
                    self.enabled_report_score_checks.add(report_score_name(score * 1000))

        if self.options.posesanity > 0:
            self.enabled_location_categories.add(PokemonSnapLocationCategory.REGULAR_POSE)
            all_poses = [location
                         for region in location_tables.values() for location in region
                         if  location.category == PokemonSnapLocationCategory.REGULAR_POSE
                         and (location.name not in RNG_POSES or self.options.include_rng_poses)
                         and (location.name not in HARD_POSES or self.options.include_hard_poses)]
            self.random.shuffle(all_poses)
            self.enabled_regular_poses = set(all_poses[:self.options.posesanity])
            if getattr(self.multiworld, "generation_is_fake", False):
                self.enabled_regular_poses = [
                    location for region in location_tables.values() for location in region 
                    if location.category == PokemonSnapLocationCategory.REGULAR_POSE
                ]

        # Per-seed connect token, baked into the ROM and registered server-side.
        self.auth = self.random.randbytes(16)

        # Starting course as precollected (build_item_pool excludes it). Exclude
        # Rainbow Cloud so the goal course can't be the start.
        areas = [item for item in _all_items
                 if item.category == PokemonSnapItemCategory.AREA
                 and item.name != LVL_CLOUD]
        self.start_area = self.random.choice(areas)
        self.multiworld.push_precollected(self.create_item(self.start_area.name))

        if self.options.start_with_dash_engine:
            self.multiworld.push_precollected(self.create_item(DASH_ENGINE))

        if not getattr(self.multiworld, "generation_is_fake", False):
            # Check that the options don't generate too much stuff
            base_fillable = sum(1 for table in location_tables.values() for loc in table if self.location_enabled(loc))
            max_fillable = 2 * base_fillable - 1 # double every location and then remove one for victory item
            if len(build_required_item_pool(self)) > max_fillable:
                raise OptionError(
                    f"YAML for Pokemon Snap - {self.player_name}: not enough locations for items. "
                    "Try reducing extra items or enabling more checks (`photo_bonuses` is a likely culprit)."
                )

    def create_regions(self):
        # Create Regions
        regions = {"Menu": self.create_region("Menu", [])}
        regions.update({region_name: self.create_region(region_name, region_entry)
                        for region_name, region_entry in location_tables.items()})

        # Create more locations, if necessary
        location_count = sum(1 for loc in self.multiworld.get_locations(self.player) if not loc.locked)
        required_count = len(build_item_pool(self))
        if getattr(self.multiworld, "generation_is_fake", False):
            # Fix Universal Tracker issue with bonus locations (since they are random)
            self.create_extra_locations(len(self.multiworld.get_locations(self.player)))
        elif location_count < required_count:
            self.create_extra_locations(required_count - location_count)

        # Make the Pokemon Report Score show in the spoiler log
        if RainbowCloudUnlocks.PKMN_REPORT_SCORE in self.options.rainbow_cloud_unlocks.value:
            event_name = goal_event(report_score_name(self.options.report_score_goal.value * 1000))
            event = PokemonSnapLocation(self.player, event_name, PokemonSnapLocationCategory.GOAL_EVENT, None, regions[START_GAME])
            event.place_locked_item(PokemonSnapItem(REPORT_SCORE_GOAL_EVENT, ItemClassification.progression, None, self.player))
            regions[START_GAME].locations.append(event)

        # Connect Regions
        def create_connection(from_region: str, to_region: str):
            connection = Entrance(self.player, f"{from_region} -> {to_region}", regions[from_region])
            regions[from_region].exits.append(connection)
            connection.connect(regions[to_region])

        create_connection("Menu", START_GAME)

        create_connection(START_GAME, LVL_BEACH)
        create_connection(START_GAME, LVL_TUNNEL)
        create_connection(START_GAME, LVL_VOLCANO)
        create_connection(START_GAME, LVL_RIVER)
        create_connection(START_GAME, LVL_CAVE)
        create_connection(START_GAME, LVL_VALLEY)
        create_connection(START_GAME, LVL_CLOUD)

    def location_enabled(self, location) -> bool:
        if location.name in RNG_LOCATIONS  and not self.options.include_rng_photos:  return False
        if location.name in RNG_POSES      and not self.options.include_rng_poses:   return False
        if location.name in HARD_LOCATIONS and not self.options.include_hard_photos: return False
        if location.name in HARD_POSES     and not self.options.include_hard_poses:  return False

        if location.category == PokemonSnapLocationCategory.REGULAR_POSE: return location in self.enabled_regular_poses
        if location.category == PokemonSnapLocationCategory.REPORT_SCORE: return location.name in self.enabled_report_score_checks
        if location.category == PokemonSnapLocationCategory.PHOTO_COUNT:  return location.name in self.enabled_report_count_checks

        return (location.category in self.enabled_location_categories)

    def create_region(self, region_name, location_table) -> Region:
        new_region = Region(region_name, self.player, self.multiworld)
        for location in location_table:
            if not self.location_enabled(location): continue

            new_location = PokemonSnapLocation(
                self.player,
                location.name,
                location.category,
                self.location_name_to_id[location.name],
                new_region
            )

            # Place victory item
            if location.name == MEW and (not self.options.good_technique_mew_photo or self.options.photo_bonuses == PhotoBonusChecks.option_none):
                new_location.place_locked_item(self.create_item(VICTORY_ITEM_NAME))
            if location.name == wonderful(MEW) and self.options.good_technique_mew_photo:
                new_location.place_locked_item(self.create_item(VICTORY_ITEM_NAME))

            if location.category == PokemonSnapLocationCategory.NORMAL_PHOTO:
                species = [name for name, ids in POKEMON_TO_SLOTS.items() if location.id in ids][0]
                event = PokemonSnapLocation(self.player, photo_event(location.name), PokemonSnapLocationCategory.PHOTO_EVENT, None, new_region)
                event.place_locked_item(PokemonSnapItem(event_item(species), ItemClassification.progression, None, self.player))
                new_region.locations.append(event)
            
            new_region.locations.append(new_location)
        
        self.multiworld.regions.append(new_region)
        return new_region

    def create_extra_locations(self, extra_count: int):
        all_locations = [(region, loc) for region in self.multiworld.get_regions(self.player) for loc in region.locations if loc.address is not None]
        self.random.shuffle(all_locations)
        for region, location in all_locations[:extra_count]:
            name = bonus(location.name)
            new_location = PokemonSnapLocation(
                self.player,
                name,
                location.category,
                self.location_name_to_id[name],
                region
            )
            region.locations.append(new_location)

    def create_items(self):
        item_pool = build_item_pool(self)
        self.multiworld.itempool.extend(self.create_item(item.name) for item in item_pool)

    def create_item(self, name: str) -> PokemonSnapItem:
        # Logic counts every Film Capacity Upgrade, and every picture whose Rainbow Cloud unlock is on,
        # so every copy is progression. Universal Tracker counts every copy the player receives, and
        # it has to agree with the server's logic, which only counts progression items.
        if name == FILM_UPGRADE:
            return self.create_classified_item(name, ItemClassification.progression_skip_balancing)
        elif (
            (name in POKEMON_PIC_NAMES and RainbowCloudUnlocks.POKEMON_PICTURES in self.options.rainbow_cloud_unlocks.value) or
            (name in SIGN_PIC_NAMES and RainbowCloudUnlocks.SIGN_PICTURES in self.options.rainbow_cloud_unlocks.value)
        ):
            return self.create_classified_item(name, ItemClassification.progression)
        elif name in key_item_names:
            return self.create_classified_item(name, ItemClassification.progression)
        elif name in useful_item_names:
            return self.create_classified_item(name, ItemClassification.useful)
        else:
            return self.create_classified_item(name, ItemClassification.filler)

    def create_classified_item(self, name: str, classification: ItemClassification) -> PokemonSnapItem:
        return PokemonSnapItem(name, classification, self.item_name_to_id[name], self.player)

    def get_filler_item_name(self) -> str:
        if self.options.filler_item_names == FillerItemNamingScheme.option_flavorful: 
            return self.random.choice(items.filler_item_names)
        else:
            return SIMPLE_TRASH_ITEM_NAME

    def collect(self, state, item):
        changed = super().collect(state, item)
        if changed:
            if item.name in POKEMON_EVENT_NAMES and state.prog_items[self.player][item.name] == 1:
                state.prog_items[self.player][SPECIES_PHOTOGRAPHED] += 1
            if item.advancement:
                state.pokemon_snap_report_scores[self.player] = None
        return changed

    def remove(self, state, item):
        changed = super().remove(state, item)
        if changed:
            if item.name in POKEMON_EVENT_NAMES and state.prog_items[self.player][item.name] == 0:
                state.prog_items[self.player][SPECIES_PHOTOGRAPHED] -= 1
            if item.advancement:
                state.pokemon_snap_report_scores[self.player] = None
        return changed

    def reached_region(self, state, region):
        super().reached_region(state, region)
        state.pokemon_snap_report_scores[self.player] = None

    def interpret_slot_data(self, slot_data):
        # Universal Tracker: returning slot data makes UT regenerate with it as re_gen_passthrough
        return slot_data

    def set_rules(self) -> None:
        set_rules(self)
        if self.options.report_score_goal > 0:
            build_scores_by_species(self)

    def modify_multidata(self, multidata: MultiData) -> None:
        import base64
        # Let the client connect with base64(token); a wrong-seed ROM's token
        # isn't registered here, so the server rejects it.
        multidata["connect_names"][base64.b64encode(self.auth).decode("ascii")] = \
            multidata["connect_names"][self.player_name]

    def generate_output(self, output_directory: str) -> None:
        from . import addresses as addr
        from worlds.Files import APTokenTypes

        patch = PokemonSnapProcedurePatch(player=self.player, player_name=self.player_name)
        patch.write_file("basepatch.bsdiff4", pkgutil.get_data(__name__, "data/basepatch.bsdiff4"))
        patch.write_token(APTokenTypes.WRITE, addr.AUTH_ROM, self.auth)
        patch.write_file("token_patch.bin", patch.get_token_binary())
        out_path = os.path.join(
            output_directory,
            f"{self.multiworld.get_out_file_name_base(self.player)}{patch.patch_file_ending}")
        patch.write(out_path)

    def fill_slot_data(self) -> dict[str, Any]:
        options_dict = self.options.as_dict(
            "rainbow_cloud_unlocks", "good_technique_mew_photo", "sign_pictures_required", "pokemon_pictures_required", "photo_scoring",
            "report_count_step", "report_count_goal", "report_score_step", "report_score_goal",
            "photo_bonuses", "pokemon_signs", "secret_exits", 
            "include_rng_photos", "include_rng_poses", "include_hard_photos", "include_hard_poses", "hard_logic",
            "left_bumper_to_start_stop", "camera_inversion",
            "starting_film", "film_upgrade_amount", "maximum_film", 
            "map_fragments", "per_course_items", "posesanity", "special_poses", "start_with_dash_engine"
        )

        options_dict['posesanity_poses'] = [location.id for location in self.enabled_regular_poses]
        return options_dict
