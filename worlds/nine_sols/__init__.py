from typing import ClassVar, TextIO

from BaseClasses import Tutorial, EntranceType, Entrance, Region
from entrance_rando import randomize_entrances
from worlds.AutoWorld import WebWorld, World
from Options import OptionError, OptionGroup
from .items import NineSolsItem, all_non_event_items_table, item_name_groups, create_item, create_items
from .locations_and_regions import all_non_event_locations_table, location_name_groups, create_regions
from .ut_map_page.map_page_index import map_page_index
from .jade_costs import generate_random_jade_costs
from .node_items import select_node_item_names
from .options import *
from .shared_static_logic.connections import connections_data


class NineSolsWebWorld(WebWorld):
    theme = "ocean"
    tutorials = [
        Tutorial(
            tutorial_name="Setup Guide",
            description="A guide to playing Nine Sols.",
            language="English",
            file_name="guide_en.md",
            link="guide/en",
            authors=["Ixrec"]
        )
    ]
    option_groups = [
        OptionGroup("Sol Seals", [
            ShuffleSolSeals,
            SealsForEigong,
            SealsForPrison,
            SealsForEthereal,
        ]),
        OptionGroup("Logic & Skips", [
            PreventWeakenedPrisonState,
            SkipSoulscapePlatforming,
            PreventAnnoyingRunbacks,
            LogicDifficulty,
        ]),
        OptionGroup("Root Nodes", [
            FirstRootNode,
            ShuffleSomeRootNodes,
        ]),
        OptionGroup("Shuffle Starting Abilities", [
            ShuffleGrapple,
            ShuffleWallClimb,
            ShuffleLedgeGrab,
        ]),
        OptionGroup("Jade Cost Randomization", [
            RandomizeJadeCosts,
            JadeCostMin,
            JadeCostMax,
            JadeCostPlando,
        ]),
        OptionGroup("Shop Unlocks", [
            ShopUnlocks,
            KuafuShopUnlockSolSeals,
            ChiyouShopUnlockSolSeals,
            KuafuExtraInventoryUnlockSolSeals,
        ]),
        OptionGroup("Additional Randomizations", [
            RandomizeShops,
            RandomizeSkillTree,
            RandomizeEntrances,
            CoupledEntrances,
        ]),
        OptionGroup("Trap Items", [
            TrapRate,
            TrapTypeWeights,
        ]),
    ]


class NineSolsWorld(World):
    """
    Nine Sols is a lore rich, hand-drawn 2D action-platformer featuring Sekiro-inspired deflection focused combat, immersive storytelling, and unique Taopunk setting,
    following a vengeful hero’s quest to slay the 9 Sols, formidable rulers of this forsaken realm.
    """
    game = "Nine Sols"
    web = NineSolsWebWorld()

    # Universal Tracker configuration
    ut_can_gen_without_yaml = True
    glitches_item_name = "UT Glitch Logic"
    tracker_world: ClassVar = {
        "map_page_folder": "ut_map_page",
        "map_page_maps": "maps.json",
        "map_page_locations": "locations.json",
        "map_page_setting_key": "{player}_{team}_nine_sols_area",
        "map_page_index": map_page_index
    }
    found_entrances_datastorage_key = "{player}_{team}_nine_sols_found_entrances"

    using_ut: bool
    jade_costs: dict[str, int] | str
    node_items: list[str]
    er_pairings: list[tuple[str, str]] | None

    def __init__(self, multiworld, player):
        super(NineSolsWorld, self).__init__(multiworld, player)

        # initial values of instance attributes (*not* class attributes)
        self.jade_costs = 'vanilla'
        self.using_ut = False
        self.node_items = []
        self.er_pairings = None

    def generate_early(self) -> None:
        if self.options.jade_cost_max < self.options.jade_cost_min:
            raise OptionError("jade_cost_max is less than jade_cost_min")

        # implement .yaml-less Universal Tracker support
        if getattr(self.multiworld, "generation_is_fake", False):
            if hasattr(self.multiworld, "re_gen_passthrough"):
                if "Nine Sols" in self.multiworld.re_gen_passthrough:
                    self.using_ut = True
                    slot_data = self.multiworld.re_gen_passthrough["Nine Sols"]

                    self.node_items = slot_data.get('node_items', [])  # in normal gen this only affects start inventory, but UT needs this for /next_progression
                    self.options.first_root_node.value = FirstRootNode.from_text(slot_data['first_root_node_name']).value
                    if 'er_pairings' in slot_data:
                        self.er_pairings = slot_data['er_pairings']

                    self.options.seals_for_eigong.value = slot_data['seals_for_eigong']
                    self.options.seals_for_prison.value = slot_data['seals_for_prison']
                    self.options.prevent_weakened_prison_state.value = slot_data.get('prevent_weakened_prison_state', 0)
                    self.options.seals_for_ethereal.value = slot_data['seals_for_ethereal']
                    self.options.skip_soulscape_platforming.value = slot_data['skip_soulscape_platforming']
                    self.options.prevent_annoying_runbacks.value = slot_data.get('prevent_annoying_runbacks', 0)
                    self.options.logic_difficulty.value = slot_data.get('logic_difficulty', 0)
                    self.options.shop_unlocks.value = slot_data.get('shop_unlocks', 0)
                    self.options.shuffle_grapple.value = slot_data.get('shuffle_grapple', 0)
                    self.options.shuffle_wall_climb.value = slot_data.get('shuffle_wall_climb', 0)
                    self.options.shuffle_ledge_grab.value = slot_data.get('shuffle_ledge_grab', 0)
                    self.options.kuafu_shop_unlock_sol_seals.value = slot_data.get('kuafu_shop_unlock_sol_seals', 0)
                    self.options.chiyou_shop_unlock_sol_seals.value = slot_data.get('chiyou_shop_unlock_sol_seals', 0)
                    self.options.kuafu_extra_inventory_unlock_sol_seals.value = (
                        slot_data.get('kuafu_extra_inventory_unlock_sol_seals', 0))
                    self.options.randomize_shops.value = slot_data.get('randomize_shops', 0)
                    self.options.randomize_skill_tree.value = slot_data.get('randomize_skill_tree', 0)
            return

        # generate game-specific randomizations separate from AP items/locations
        self.jade_costs = generate_random_jade_costs(self.random, self.options) \
            if self.options.randomize_jade_costs else "vanilla"

        self.node_items = select_node_item_names(self.random, self.options) \
            if self.options.shuffle_some_root_nodes else []

    # members and methods implemented by locations_and_regions.py, locations.jsonc and connections.jsonc

    location_name_to_id = all_non_event_locations_table
    location_name_groups = location_name_groups

    def create_regions(self) -> None:
        create_regions(self)

    # members and methods implemented by items.py and items.jsonc

    item_name_to_id = all_non_event_items_table
    item_name_groups = item_name_groups

    def create_item(self, name: str) -> NineSolsItem:
        return create_item(self, name)

    def create_items(self) -> None:
        create_items(self)

    portal_name_to_entrance: dict[str, Entrance] = {}
    # Map from all the Entrance objects generated in this slot to the
    # .connected_region values they would have if connected.
    # Only used by reconnect_found_entrances() in UT regen.
    deferred_entrances: dict[Entrance, Region | None] = {}

    def connect_entrances(self) -> None:
        if self.er_pairings: # UT regen: we need to "plando" the pairings from slot_data
            vanilla_one_ways: dict[str, str] = {} # portal_name to one_way_target_name
            special_arrival_regions: dict[str, str] = {} # portal_name to arrival_region
            for c in connections_data:
                if "one_way_target_name" in c:
                    vanilla_one_ways[c["portal_name"]] = c["one_way_target_name"]
                if "arrival_region" in c:
                    special_arrival_regions[c["portal_name"]] = c["arrival_region"]

            two_way_portal_to_entrance: dict[str, Entrance] = {}
            departure_only_portal_to_ap_entrance: dict[str, Entrance] = {}
            arrival_only_portal_to_ap_region: dict[str, Region | None] = {}
            for region in self.get_regions():
                for entrance in region.entrances:
                    # Unfortunately entrances default to being ONE_WAY, so randomization_type is useless here.
                    # Instead, we just have to assume that vanilla_one_ways was built correctly.
                    if entrance.name not in vanilla_one_ways:
                        two_way_portal_to_entrance[entrance.name] = entrance
                    else:
                        one_way_target_name = vanilla_one_ways[entrance.name]
                        departure_only_portal_to_ap_entrance[entrance.name] = entrance
                        arrival_only_portal_to_ap_region[one_way_target_name] = entrance.connected_region

            should_defer = (self.multiworld.__getattribute__("enforce_deferred_connections") != "off")

            for pairing in self.er_pairings:
                assert (pairing[0] in two_way_portal_to_entrance or pairing[0] in departure_only_portal_to_ap_entrance), f"entrance {pairing[0]} in slot data not in world"
                if pairing[0] in two_way_portal_to_entrance:
                    assert pairing[1] in two_way_portal_to_entrance, f"two-way portal {pairing[0]} mapped to one-way portal {pairing[1]}"
                    entrance = two_way_portal_to_entrance[pairing[0]]
                    arrival_portal = pairing[1]
                    if arrival_portal in special_arrival_regions:
                        connected_region = self.get_region(special_arrival_regions[arrival_portal])
                    else:
                        connected_region = two_way_portal_to_entrance[pairing[1]].parent_region
                else:
                    assert pairing[1] in arrival_only_portal_to_ap_region, f"entrance {pairing[1]} not found in arrival_only_portal_to_ap_region"
                    entrance = departure_only_portal_to_ap_entrance[pairing[0]]
                    connected_region = arrival_only_portal_to_ap_region[pairing[1]]

                if should_defer:
                    self.portal_name_to_entrance[entrance.name] = entrance
                    self.deferred_entrances[entrance] = connected_region
                    entrance.connected_region = None
                else:
                    entrance.connected_region = connected_region

        elif self.options.randomize_entrances: # regular gen: we need to actually randomize the entrances
            placement_state = randomize_entrances(
                self,
                self.options.coupled_entrances.value == 1,
                # we use grouping to solve the "what if you need >2 bow hovers to reach the next root node" problem
                {
                    0: [0,1,2], # can get here with 0 bow hovers, so it's okay if the other side needs 2
                    1: [0,1], # if you need 1 to get here, you only have 1 left for the other side
                    2: [0], # if you need 2 to get here, you have none left
                }
            )
            self.er_pairings = placement_state.pairings

    # An example of the data storage we're expecting to see:
    # _found_key = "1_0_nine_sols_found_entrances"
    # data_storage_value = {
    #     "BR_TOP_ELEVATOR": True,
    #     "FGH_TOP_LEFT_ELEVATOR": True,
    # }
    def reconnect_found_entrances(self, _found_key, data_storage_value):
        if data_storage_value:
            for (portal, v) in data_storage_value.items():
                if not v:
                    continue
                entrance = self.portal_name_to_entrance[portal]
                entrance.connected_region = self.deferred_entrances[entrance]

                # For coupled ER, we would like to "un-defer"/reconnect the destination portal too.
                if not self.er_pairings:
                    continue
                forward_pairing = None
                reverse_pairing = None
                for p in self.er_pairings:
                    if p[0] == portal:
                        forward_pairing = p
                    elif p[1] == portal:
                        reverse_pairing = p
                if not forward_pairing or not reverse_pairing:
                    continue # probably a one-way entrance
                if forward_pairing[1] != reverse_pairing[0]:
                    continue # probably uncoupled ER
                destination_portal = forward_pairing[1]

                # actually reconnect the destination portal's entrance
                destination_entrance = self.portal_name_to_entrance[destination_portal]
                destination_entrance.connected_region = self.deferred_entrances[destination_entrance]

    def get_filler_item_name(self) -> str:
        # Used in corner cases (e.g. plando, item_links, start_inventory_from_pool)
        # where even a well-behaved world may end up "missing" items.
        # Technically this "should" be a random choice among all filler/trap items
        # the world is configured to have, but it's not worth that much effort.
        return "Jin x50"

    # members and methods related to options.py

    options_dataclass = NineSolsGameOptions
    options: NineSolsGameOptions

    # miscellaneous smaller methods

    def set_rules(self) -> None:
        # here we only set the completion condition; all the location/region rules were set in create_regions()
        # currently there is only one goal
        goal_item = 'Victory - Eggnog'
        self.multiworld.completion_condition[self.player] = lambda state: state.has(goal_item, self.player)

    def fill_slot_data(self):
        slot_data = self.options.as_dict(
            'skip_soulscape_platforming',
            'seals_for_eigong',
            'seals_for_prison',
            'seals_for_ethereal',
            'logic_difficulty',
            'shuffle_grapple',
            'shuffle_wall_climb',
            'shuffle_ledge_grab',
            'shop_unlocks',
            'kuafu_shop_unlock_sol_seals',
            'chiyou_shop_unlock_sol_seals',
            'kuafu_extra_inventory_unlock_sol_seals',
            'prevent_annoying_runbacks',
            'prevent_weakened_prison_state',
            'randomize_shops',
            'randomize_skill_tree',
        )
        slot_data["first_root_node_name"] = self.options.first_root_node.current_key  # we want strings instead of ints
        slot_data["jade_costs"] = self.jade_costs
        slot_data["node_items"] = self.node_items
        # APWorld versions are not (yet?) exposed by AP servers, so the client/mod needs us to put it in slot_data
        slot_data["apworld_version"] = self.world_version.as_simple_string()
        if self.options.randomize_entrances:
            slot_data["er_pairings"] = self.er_pairings
        return slot_data

    def write_spoiler(self, spoiler_handle: TextIO) -> None:
        if self.jade_costs != 'vanilla':
            spoiler_handle.write(
                '\nRandomized Jade Costs for %s:\n\n%s' %
                (self.multiworld.player_name[self.player], self.jade_costs)
            )
