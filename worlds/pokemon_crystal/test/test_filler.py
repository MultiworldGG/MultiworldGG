from BaseClasses import LocationProgressType
from test.general import setup_multiworld

from .bases import PokemonCrystalTestBase
from ..items import FILLER_GROUPS, item_const_name_to_id
from ..options import TrapWeight
from ..world import PokemonCrystalWorld

UNOWN_TILE_NAMES = ("Kabuto Tile", "Omanyte Tile", "Aerodactyl Tile", "Ho-Oh Tile")


def count_named(items, name: str) -> int:
    return sum(1 for item in items if item.name == name)


class FillerRollerTest(PokemonCrystalTestBase):
    def test_filler_groups_are_filler(self):
        for item_pool_fill, (groups, weights) in FILLER_GROUPS.items():
            self.assertEqual(len(groups), len(weights), f"item_pool_fill {item_pool_fill}")
            for item_const in (item_const for group in groups for item_const in group):
                with self.subTest(item_pool_fill=item_pool_fill, item=item_const):
                    self.assertNotEqual(item_const_name_to_id(item_const), 0)
                    item = self.world.create_item_by_const_name(item_const)
                    self.assertFalse(item.advancement)
                    self.assertNotIn("Unique", item.tags)


class AddItemInPlaceOfFillerTest(PokemonCrystalTestBase):
    def test_prefers_filler_over_useful(self):
        useful = [self.world.create_item("Leftovers") for _ in range(20)]
        self.assertTrue(all(self.world.is_swappable_filler(item) for item in useful))
        self.world.itempool = [*useful, self.world.create_item("Potion")]
        added = self.world.create_item("Kabuto Tile")
        self.world.add_item_in_place_of_filler(added)
        self.assertEqual(self.world.itempool, [*useful, added])

    def test_precollects_when_no_room(self):
        progression = self.world.create_item("Kabuto Tile")
        self.world.itempool = [progression]
        added = self.world.create_item("Omanyte Tile")
        self.world.add_item_in_place_of_filler(added)
        self.assertEqual(self.world.itempool, [progression])
        self.assertIn(added, self.multiworld.precollected_items[self.player])


class AddMissingUsefulItemsTest(PokemonCrystalTestBase):
    options = {
        "goal": ["Unown Hunt"],
        "johto_only": "on",
        "randomize_hidden_items": "false",
        "add_missing_useful_items": "true",
        "filler_trap_percentage": TrapWeight.range_end,
        "trap_weights": {"Burn Trap": 1},
    }

    def test_added_items_are_not_replaced(self):
        for seed in range(5):
            multiworld = setup_multiworld(PokemonCrystalWorld, ("generate_early", "create_regions", "create_items"),
                                          seed=seed, options=self.options)
            self.assertTrue(count_named(multiworld.itempool, "Burn Trap"))
            for name in ("Thick Club", "Stick", "Lucky Punch", "Light Ball", "Metal Powder"):
                with self.subTest(seed=seed, item=name):
                    self.assertTrue(count_named(multiworld.itempool, name))


class UnownHuntTilesTest(PokemonCrystalTestBase):
    options = {
        "goal": ["Unown Hunt"],
        "start_inventory_from_pool": {"Kabuto Tile": 2},
    }

    def test_every_tile_is_added(self):
        precollected = self.multiworld.precollected_items[self.player]
        for name in UNOWN_TILE_NAMES:
            with self.subTest(name):
                self.assertEqual(count_named(self.multiworld.itempool, name) + count_named(precollected, name), 16)

    def test_start_inventory_from_pool_not_in_world_itempool(self):
        self.assertEqual(count_named(self.world.itempool, "Kabuto Tile"), 14)


class EnsureRoomForItemsTest(PokemonCrystalTestBase):
    options = {
        "goal": ["Elite Four"],
        "exclude_post_goal_locations": True,
    }

    def excluded_locations(self):
        return [loc for loc in self.world.get_locations()
                if loc.address is not None and loc.item is None
                and loc.progress_type == LocationProgressType.EXCLUDED]

    def test_enough_room_keeps_exclusions(self):
        excluded = self.excluded_locations()
        self.assertTrue(excluded)
        available = sum(1 for loc in self.world.get_locations()
                        if loc.address is not None and loc.item is None) - len(excluded)
        self.world.itempool = ([self.world.create_item("Potion")] * len(excluded)
                               + [self.world.create_item("Kabuto Tile")] * available)
        self.world.ensure_room_for_items()
        self.assertEqual(self.excluded_locations(), excluded)

    def test_no_filler_restores_goal_exclusions(self):
        excluded = self.excluded_locations()
        user_excluded = excluded[0]
        self.world.options.exclude_locations.value = {user_excluded.name}
        self.world.itempool = [self.world.create_item("Kabuto Tile")]
        self.world.ensure_room_for_items()
        self.assertEqual(self.excluded_locations(), [user_excluded])
