from .bases import PokemonCrystalTestBase


class VanillaItemEventsTestBase(PokemonCrystalTestBase):
    def assert_vanilla_event(self, location_name: str, item_name: str) -> None:
        location = self.multiworld.get_location(location_name, self.player)
        self.assertIsNone(location.address, f"{location_name} should be an event")
        self.assertEqual(location.item.name, item_name)
        self.assertNotIn(item_name, {item.name for item in self.multiworld.itempool})


class VanillaBadgesPokegearPokedexTest(VanillaItemEventsTestBase):
    options = {
        "johto_only": "off",
        "randomize_badges": "vanilla",
        "randomize_pokegear": "false",
        "randomize_pokedex": "vanilla",
        "remote_items": "false",
        "vanilla_event_chains": [],
    }

    def test_unrandomized_items_are_events(self):
        self.assert_vanilla_event("Violet Gym - Zephyr Badge from Falkner", "Zephyr Badge")
        self.assert_vanilla_event("Viridian Gym - Earth Badge from Blue", "Earth Badge")
        self.assert_vanilla_event("Blackthorn Gym - Rising Badge from Clair", "Rising Badge")
        self.assert_vanilla_event("Player's House - Pokegear from Mom", "Pokegear")
        self.assert_vanilla_event("Cherrygrove City - Map Card from Guide", "Map Card")
        self.assert_vanilla_event("Route 30 - Pokedex from Oak", "Pokedex")


class VanillaClairBadgeTest(VanillaItemEventsTestBase):
    options = {
        "randomize_badges": "vanilla",
        "vanilla_event_chains": ["Clair"],
    }

    def test_rising_badge_from_shrine(self):
        self.assert_vanilla_event("Dragon Shrine - Rising Badge from Clair", "Rising Badge")


class VanillaApricornTreesTest(VanillaItemEventsTestBase):
    options = {
        "randomize_berry_trees": "false",
        "remote_items": "false",
        "shopsanity": ["Apricorns"],
    }

    def test_apricorn_trees_are_events(self):
        self.assert_vanilla_event("Azalea Town - Berry Tree", "Wht Apricorn")
        self.assert_vanilla_event("Route 37 - Berry Tree 1", "Red Apricorn")
