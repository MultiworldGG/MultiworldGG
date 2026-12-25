from BaseClasses import ItemClassification
from .bases import NineSolsTestBase


class TestTrapDefaults(NineSolsTestBase):
    options = {}

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]

        # On default options len(junk_pool) is 195
        # round(195 filler * 0.10 default trap rate) = 20
        self.assertEqual(len(traps), 20)


class TestTrapDefaultsWithMinimumFiller(NineSolsTestBase):
    # this should be every option that adds items to the pool without adding locations,
    # i.e. every option that reduces len(junk_pool)
    options = {
        "shuffle_some_root_nodes": True, # -2
        "shuffle_grapple": True, # -1
        "shuffle_wall_climb": True, # -1
        "shuffle_ledge_grab": True, # -1
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]

        # These options lower len(junk_pool) from 195 down to 190
        # round(190 filler * 0.10 default trap rate) = 19
        self.assertEqual(len(traps), 19)


class TestTrapRate0(NineSolsTestBase):
    options = {
        "trap_rate": 0
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]
        self.assertEqual(len(traps), 0)


class TestTrapRate100(NineSolsTestBase):
    options = {
        "trap_rate": 100
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]
        self.assertEqual(len(traps), 195)


class TestTrapWeightsOnlyOneType(NineSolsTestBase):
    options = {
        "trap_type_weights": {
            "Yanlao Sniper Trap": 1,
            "Prison State Trap": 0,
            "Perfect Parries Trap": 0,
        }
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]
        sniper_traps = [x for x in traps if x.name == "Yanlao Sniper Trap"]
        self.assertEqual(len(traps), len(sniper_traps))


class TestTrapWeightsOmissionMeansZero(NineSolsTestBase):
    options = {
        "trap_type_weights": {
            "Yanlao Sniper Trap": 1,
        }
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]
        sniper_traps = [x for x in traps if x.name == "Yanlao Sniper Trap"]
        self.assertEqual(len(traps), len(sniper_traps))


class TestTrapWeightsAllZeros(NineSolsTestBase):
    options = {
        "trap_type_weights": { # all 0 weights is the same as trap_rate: 0
            "Yanlao Sniper Trap": 0,
            "Prison State Trap": 0,
            "Perfect Parries Trap": 0,
        }
    }

    def test_default(self):
        traps = [x for x in self.multiworld.get_items() if x.classification == ItemClassification.trap]
        self.assertEqual(len(traps), 0)
