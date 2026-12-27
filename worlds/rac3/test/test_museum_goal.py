"""Regression tests for the Museum goal's New Game+ requirements."""
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.options.goal_museum_options import GoalMuseum
from worlds.rac3.options.goal_nano_options import GoalNano
from worlds.rac3.options.ngplus_item_options import NGPlusItems
from worlds.rac3.options.ngplus_start_options import NGPlusStart
from worlds.rac3.test.base import RAC3TestBase


class TestMuseumGoal(RAC3TestBase):
    options = {
        "goal_museum": GoalMuseum.option_true,
        "goal_nano": GoalNano.range_end,
        "ngplus_items": NGPlusItems.option_false,
        "ngplus_start": NGPlusStart.option_disabled,
    }

    def test_museum_enables_ngplus_before_nanotech_cap(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data[RAC3OPTION.NGPLUS_ITEMS], NGPlusItems.option_true)
        self.assertEqual(slot_data[RAC3OPTION.NGPLUS_START], NGPlusStart.option_enabled)
        self.assertEqual(slot_data[RAC3OPTION.GOAL_NANO], 200)

    def test_museum_preserves_multiplier(self) -> None:
        self.options = {**type(self).options, "ngplus_start": NGPlusStart.option_enabled_with_multiplier}
        self.world_setup(seed=42)
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data[RAC3OPTION.NGPLUS_START], NGPlusStart.option_enabled_with_multiplier)

    def test_normal_mode_without_museum_still_caps_nanotech(self) -> None:
        self.options = {**type(self).options, "goal_museum": GoalMuseum.option_false}
        self.world_setup(seed=42)
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data[RAC3OPTION.NGPLUS_ITEMS], NGPlusItems.option_false)
        self.assertEqual(slot_data[RAC3OPTION.NGPLUS_START], NGPlusStart.option_disabled)
        self.assertEqual(slot_data[RAC3OPTION.GOAL_NANO], 100)
