from BaseClasses import CollectionState
from .bases import PokemonCrystalTestBase
from ..battle_tower_data import BATTLE_TOWER_TRAINERS, BATTLE_TOWER_TRAINER_OFFSET, BATTLE_TOWER_NUM_TRAINERS, \
    BATTLE_TOWER_TIER_OFFSET, BATTLE_TOWER_NUM_TIERS, BATTLE_TOWER_PARTY_SIZE, BATTLE_TOWER_UBERS_BST
from ..data import data
from ..wild import get_logically_available_wilds


class BattleTowerOffTest(PokemonCrystalTestBase):
    options = {
        "battle_tower_sanity": "off",
    }

    def test_no_trainer_locations(self):
        names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        assert not any(name.startswith("Battle Tower -") for name in names)


class BattleTowerTiersTest(PokemonCrystalTestBase):
    options = {
        "battle_tower_sanity": "tiers",
    }

    def test_tier_locations_only(self):
        names = {loc.name for loc in self.multiworld.get_locations(self.player)}
        tier_names = {n for n in names if n.startswith("Battle Tower -") and "Tier" in n}
        trainer_names = {n for n in names if n.startswith("Battle Tower -") and "Tier" not in n}
        assert len(tier_names) == BATTLE_TOWER_NUM_TIERS
        assert len(trainer_names) == 0

    def can_enter(self, species, ubers_pass):
        state = CollectionState(self.multiworld)
        for name in species:
            state.collect(self.world.create_event(name), prevent_sweep=True)
        if ubers_pass:
            state.collect(self.world.create_item("Battle Tower Ubers Pass"), prevent_sweep=True)
        return self.multiworld.get_entrance("REGION_BATTLE_TOWER_1F -> Battle Tower", self.player).access_rule(state)

    def test_entry_requires_three_species(self):
        for ubers_pass in (False, True):
            with self.subTest(ubers_pass=ubers_pass):
                self.assertFalse(self.can_enter([], ubers_pass))
                self.assertFalse(self.can_enter(["PIDGEY", "RATTATA"], ubers_pass))
                self.assertFalse(self.can_enter(["PIDGEY", "PIDGEY", "RATTATA"], ubers_pass))
                self.assertTrue(self.can_enter(["PIDGEY", "RATTATA", "SENTRET"], ubers_pass))

    def test_ubers_only_count_with_pass(self):
        species = ["PIDGEY", "RATTATA", "MEWTWO"]
        self.assertFalse(self.can_enter(species, False))
        self.assertTrue(self.can_enter(species, True))


class BattleTowerSingleWildSpeciesTest(PokemonCrystalTestBase):
    options = {
        "battle_tower_sanity": "tiers",
        "johto_only": "on",
        "randomize_wilds": "completely_random",
        "encounter_grouping": "one_per_method",
        "wild_encounter_blocklist": [p.friendly_name for p in data.pokemon.values() if p.friendly_name != "Raikou"],
        "breeding_methods_required": "none",
        "randomize_pokemon_requests": "off",
        "static_pokemon_required": False,
        "trades_required": False,
        "evolution_methods_required": [],
    }

    def test_full_party_in_logic(self):
        species = {name for name in get_logically_available_wilds(self.world)
                   if self.world.generated_pokemon[name].bst < BATTLE_TOWER_UBERS_BST}
        self.assertEqual(len(species), BATTLE_TOWER_PARTY_SIZE)
        self.assertIn("RAIKOU", species)

    def test_tower_reachable(self):
        self.assertTrue(self.multiworld.get_all_state().can_reach_region("Battle Tower", self.player))


class BattleTowerTiersAndTrainersTest(PokemonCrystalTestBase):
    options = {
        "battle_tower_sanity": "tiers_and_trainers",
    }

    def test_trainer_locations_present(self):
        locs = [loc for loc in self.multiworld.get_locations(self.player)
                if loc.name.startswith("Battle Tower -") and "Tier" not in loc.name]
        assert len(locs) == BATTLE_TOWER_NUM_TRAINERS
        ids = sorted(loc.address for loc in locs)
        assert ids[0] == BATTLE_TOWER_TRAINER_OFFSET
        assert ids[-1] == BATTLE_TOWER_TRAINER_OFFSET + BATTLE_TOWER_NUM_TRAINERS - 1
        assert len(set(ids)) == BATTLE_TOWER_NUM_TRAINERS

    def test_trainer_names_unique_and_match_curated_list(self):
        locs = {loc.name for loc in self.multiworld.get_locations(self.player)
                if loc.name.startswith("Battle Tower -") and "Tier" not in loc.name}
        expected = {f"Battle Tower - {cls} {name}" for cls, name in BATTLE_TOWER_TRAINERS}
        assert locs == expected

    def test_trainer_locations_distributed_across_tiers(self):
        regions_by_trainer = {}
        for loc in self.multiworld.get_locations(self.player):
            if loc.name.startswith("Battle Tower -") and "Tier" not in loc.name:
                regions_by_trainer[loc.name] = loc.parent_region.name
        assert len(regions_by_trainer) == BATTLE_TOWER_NUM_TRAINERS
        tiers_used = set(regions_by_trainer.values())
        assert tiers_used == {f"Battle Tower Tier {n}" for n in range(1, BATTLE_TOWER_NUM_TIERS + 1)}
        per_tier = {n: 0 for n in range(1, BATTLE_TOWER_NUM_TIERS + 1)}
        for region in regions_by_trainer.values():
            tier = int(region.rsplit(" ", 1)[1])
            per_tier[tier] += 1
        assert all(count == 7 for count in per_tier.values())
