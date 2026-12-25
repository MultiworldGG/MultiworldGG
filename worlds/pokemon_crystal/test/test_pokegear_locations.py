from BaseClasses import CollectionState
from test.general import setup_multiworld

from .bases import PokemonCrystalTestBase
from ..world import PokemonCrystalWorld

EXPN = "Lavender Radio Tower - EXPN Card"


class ExpnCardRemoteItemsTest(PokemonCrystalTestBase):
    """remote_items creates the Pokegear locations even with randomize_pokegear off."""
    options = {
        "johto_only": "off",
        "remote_items": "true",
        "randomize_pokegear": "false",
    }

    def test_expn_card_requires_power(self):
        loc = self.multiworld.get_location(EXPN, self.player)
        self.assertIsNotNone(loc.address)
        state = CollectionState(self.multiworld)
        self.assertFalse(loc.access_rule(state))
        state.collect(self.world.create_event("EVENT_RESTORED_POWER_TO_KANTO"), prevent_sweep=True)
        self.assertTrue(loc.access_rule(state))

    def test_pokegear_in_logic_before_entrances_connect(self):
        multiworld = setup_multiworld(PokemonCrystalWorld,
                                      ("generate_early", "create_regions", "create_items", "set_rules"),
                                      seed=1, options={**self.options, "randomize_entrances": ["Gym"]})
        state = CollectionState(multiworld)
        state.sweep_for_advancements(multiworld.get_locations(1))
        self.assertTrue(state.has("Pokegear", 1))
        for loc in multiworld.get_locations(1):
            if "Pokegear" in loc.tags:
                with self.subTest(loc.name):
                    self.assertIsNotNone(loc.item)
                    self.assertTrue(loc.locked)


class ExpnCardVanillaPokegearTest(PokemonCrystalTestBase):
    options = {
        "johto_only": "off",
        "remote_items": "false",
        "randomize_pokegear": "false",
    }

    def test_expn_card_is_event_requiring_power(self):
        loc = self.multiworld.get_location(EXPN, self.player)
        self.assertIsNone(loc.address)
        self.assertEqual(loc.item.name, "EXPN Card")
        self.assertFalse(loc.access_rule(CollectionState(self.multiworld)))


class ExpnCardRandomizedPokegearTest(PokemonCrystalTestBase):
    options = {
        "johto_only": "off",
        "randomize_pokegear": "true",
    }

    def test_expn_card_requires_power(self):
        loc = self.multiworld.get_location(EXPN, self.player)
        self.assertFalse(loc.access_rule(CollectionState(self.multiworld)))
