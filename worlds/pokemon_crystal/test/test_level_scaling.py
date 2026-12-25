from Fill import distribute_items_restrictive
from test.general import setup_multiworld

from .bases import PokemonCrystalTestBase
from ..level_scaling import BATTLE_EVENTS, perform_level_scaling
from ..world import PokemonCrystalWorld


class VanillaBadgeBoundariesTest(PokemonCrystalTestBase):
    options = {
        "johto_only": "off",
        "randomize_badges": "vanilla",
        "vanilla_event_chains": [],
    }

    def test_vanilla_badges_are_sphere_boundaries(self):
        badges = {loc.item.name for loc in self.world.get_locations() if "Badge" in loc.tags}
        self.assertEqual(len(badges), 16)
        self.assertEqual(badges - BATTLE_EVENTS, {"Hive Badge"})


class VanillaClairBadgeBoundariesTest(VanillaBadgeBoundariesTest):
    options = {
        **VanillaBadgeBoundariesTest.options,
        "vanilla_event_chains": ["Clair"],
    }


class RemoteVanillaItemsTest(PokemonCrystalTestBase):
    options = {
        "johto_only": "off",
        "level_scaling": "spheres",
        "remote_items": "true",
        "randomize_pokegear": "false",
        "randomize_berry_trees": "false",
        "shopsanity": ["Apricorns"],
        "unlockable_time_of_day": "true",
        "time_of_day_encounters": "true",
    }

    def scaled_levels(self, seed: int, as_events: bool) -> tuple[dict, dict]:
        multiworld = setup_multiworld(PokemonCrystalWorld, seed=seed, options=self.options)
        distribute_items_restrictive(multiworld)
        world = multiworld.worlds[1]
        self.assertEqual(len(world.remote_vanilla_locations), 12)  # 5 Pokegear, 7 Apricorns
        if as_events:
            for loc in world.remote_vanilla_locations:
                loc.address = None
            world.remote_vanilla_locations = set()
        perform_level_scaling(multiworld)
        return ({name: [pokemon.level for pokemon in trainer.pokemon]
                 for name, trainer in world.generated_trainers.items()},
                {name: static.level for name, static in world.generated_static.items()})

    def test_remote_vanilla_items_scale_like_events(self):
        for seed in range(3):
            with self.subTest(seed=seed):
                self.assertEqual(self.scaled_levels(seed, False), self.scaled_levels(seed, True))
