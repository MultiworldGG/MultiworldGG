from .bases import PokemonCrystalTestBase
from ..data import data


class ModerniseMovesTestBase(PokemonCrystalTestBase):
    def power_accuracy_pp(self, move_name: str) -> tuple[int, int, int]:
        move = self.world.generated_moves[move_name]
        return move.power, move.accuracy, move.pp


class ModerniseMovesNewestTest(ModerniseMovesTestBase):
    options = {"modernise_moves_generation": "newest"}

    def test_buffs_and_nerfs(self):
        self.assertEqual(self.power_accuracy_pp("TACKLE"), (40, 100, 35))
        self.assertEqual(self.power_accuracy_pp("SURF"), (90, 100, 15))
        self.assertEqual(self.power_accuracy_pp("LEECH_LIFE"), (80, 100, 10))
        self.assertEqual(self.power_accuracy_pp("FUTURE_SIGHT"), (120, 100, 10))
        self.assertEqual(self.power_accuracy_pp("JUMP_KICK"), (100, 95, 10))
        self.assertEqual(self.world.generated_moves["HIDDEN_POWER"].power, 60)
        # Pokemon Champions counts as generation 9
        self.assertEqual(self.world.generated_moves["SLASH"].power, 80)
        self.assertEqual(self.world.generated_moves["POUND"], data.moves["POUND"])


class ModerniseMovesGeneration5Test(ModerniseMovesTestBase):
    options = {"modernise_moves_generation": 5}

    def test_later_changes_are_left_out(self):
        self.assertEqual(self.power_accuracy_pp("TACKLE"), (50, 100, 35))
        self.assertEqual(self.power_accuracy_pp("SURF"), (95, 100, 15))
        self.assertEqual(self.power_accuracy_pp("FUTURE_SIGHT"), (100, 100, 10))
        self.assertEqual(self.power_accuracy_pp("JUMP_KICK"), (100, 95, 10))
        self.assertEqual(self.world.generated_moves["HIDDEN_POWER"].power, 1)


class ModerniseMovesBuffsOnlyTest(ModerniseMovesTestBase):
    options = {"modernise_moves_generation": "newest", "modernise_moves_type": "buffs_only"}

    def test_only_buffs(self):
        self.assertEqual(self.power_accuracy_pp("TACKLE"), (50, 100, 35))
        self.assertEqual(self.power_accuracy_pp("SURF"), (95, 100, 15))
        self.assertEqual(self.power_accuracy_pp("LEECH_LIFE"), (80, 100, 15))
        self.assertEqual(self.power_accuracy_pp("FUTURE_SIGHT"), (120, 100, 15))
        self.assertEqual(self.world.generated_moves["HIDDEN_POWER"].power, 60)


class ModerniseMovesNerfsOnlyTest(ModerniseMovesTestBase):
    options = {"modernise_moves_generation": "newest", "modernise_moves_type": "nerfs_only"}

    def test_only_nerfs(self):
        # Tackle's later nerf to 40 power is still above its original 35
        self.assertEqual(self.world.generated_moves["TACKLE"], data.moves["TACKLE"])
        self.assertEqual(self.power_accuracy_pp("SURF"), (90, 100, 15))
        self.assertEqual(self.power_accuracy_pp("LEECH_LIFE"), (20, 100, 10))
        self.assertEqual(self.power_accuracy_pp("FUTURE_SIGHT"), (80, 90, 10))
        self.assertEqual(self.world.generated_moves["HIDDEN_POWER"].power, 1)
