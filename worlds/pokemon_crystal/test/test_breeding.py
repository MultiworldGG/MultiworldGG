from BaseClasses import CollectionState
from .bases import PokemonCrystalTestBase
from ..data import data


class NidoranBreedingTest(PokemonCrystalTestBase):
    options = {
        "breeding_methods_required": "any",
        "randomize_breeding": "completely_random",
        "breeding_blocklist": [pokemon.friendly_name for pokemon_id, pokemon in data.pokemon.items()
                               if pokemon_id != "NIDORAN_F"],
    }

    def can_hatch(self, child: str, *pokemon: str) -> bool:
        state = CollectionState(self.multiworld)
        for event in ("EVENT_UNLOCKED_DAY_CARE", "EVENT_UNLOCKED_DAY_CARE_YARD", *pokemon):
            state.collect(self.world.create_event(event), prevent_sweep=True)
        return state.can_reach_location(f"Hatch {child}", self.player)

    def test_mixed_gender_parent_does_not_require_ditto(self):
        self.assertEqual(self.world.generated_pokemon["RATTATA"].produces_egg, "NIDORAN_F")
        for child in ("Nidoran F", "Nidoran M"):
            with self.subTest(child):
                self.assertFalse(self.can_hatch(child))
                self.assertTrue(self.can_hatch(child, "RATTATA"))

    def test_single_gender_parent_requires_ditto(self):
        for child in ("Nidoran F", "Nidoran M"):
            with self.subTest(child):
                self.assertFalse(self.can_hatch(child, "NIDORAN_F"))
                self.assertTrue(self.can_hatch(child, "NIDORAN_F", "DITTO"))
