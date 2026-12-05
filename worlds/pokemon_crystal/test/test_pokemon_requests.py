from .bases import PokemonCrystalTestBase
from ..rematch_trainer_data import all_rematch_locations

REQUEST_LOCATIONS = (
    "Bill's House - Everstone from Bill's Grandpa",
    "Bill's House - Leaf Stone from Bill's Grandpa",
    "Bill's House - Water Stone from Bill's Grandpa",
    "Bill's House - Fire Stone from Bill's Grandpa",
    "Bill's House - Thunderstone from Bill's Grandpa",
    "Lake of Rage - Magikarp Prize",
    "National Park - Nugget from Beverly",
    "Route 39 - Nugget from Derek",
    "Route 43 - Pink Bow from Tiffany",
)


def request_location_names() -> set[str]:
    rematches = {label for label, _id, trainer, _idx in all_rematch_locations()
                 if trainer.pokemon_request_slot is not None}
    return set(REQUEST_LOCATIONS) | rematches


class PokemonRequestsPokemonOnlyTest(PokemonCrystalTestBase):
    options = {
        "randomize_pokemon_requests": "pokemon",
        "randomize_phone_call_items": "true",
        "randomize_pokegear": "true",
        "rematchsanity": "true",
    }

    def test_request_locations_excluded(self):
        labels = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertFalse(request_location_names() & labels)


class PokemonRequestsItemsAndPokemonTest(PokemonCrystalTestBase):
    options = {
        "randomize_pokemon_requests": "items_and_pokemon",
        "randomize_phone_call_items": "true",
        "randomize_pokegear": "true",
        "rematchsanity": "true",
    }

    def test_request_locations_present(self):
        labels = {loc.name for loc in self.multiworld.get_locations(self.player)}
        self.assertFalse(request_location_names() - labels)
