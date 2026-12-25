"""Regression tests for Phoenix VR challenge access rules."""

from BaseClasses import CollectionState
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.tbolts import RAC3TBOLT
from worlds.rac3.options.prog_wrench_options import ProgressiveWrench
from worlds.rac3.options.vr_challenges_options import VRChallenges
from worlds.rac3.test.base import RAC3TestBase


class TestPhoenixVRRules(RAC3TestBase):
    options = {
        "progressive_wrench": ProgressiveWrench.option_true,
        "vr_challenges": VRChallenges.option_true,
    }

    def test_combat_challenges_can_be_completed_out_of_order(self):
        state = CollectionState(self.multiworld)
        state.prog_items[self.player].clear()
        for name in (RAC3ITEM.FLORANA, RAC3ITEM.STARSHIP_PHOENIX):
            state.collect(self.world.create_item(name), prevent_sweep=True)

        for location in (RAC3LOCATION.PHOENIX_VR_WARM_UP,
                         RAC3LOCATION.PHOENIX_VR_D_L_D,
                         RAC3LOCATION.PHOENIX_VR_SPEED_ROUND,
                         RAC3LOCATION.PHOENIX_VR_HOT_STEPPER,
                         RAC3LOCATION.PHOENIX_VR_90_SECOND,
                         RAC3LOCATION.PHOENIX_VR_NERVES,
                         RAC3TBOLT.PHOENIX_VR_NERVES,):
            with self.subTest(location=location):
                self.assertTrue(self.world.get_location(location).can_reach(state))

        training = self.world.get_location(RAC3LOCATION.PHOENIX_VR_TRAINING)
        wrench_beatdown = self.world.get_location(RAC3LOCATION.PHOENIX_VR_WRENCH)
        shocker = self.world.get_location(RAC3LOCATION.PHOENIX_VR_SHOCKER)
        self.assertFalse(training.can_reach(state))
        self.assertFalse(wrench_beatdown.can_reach(state))
        self.assertFalse(shocker.can_reach(state))

        state.collect(self.world.create_item(RAC3ITEM.PROGRESSIVE_WRENCH), prevent_sweep=True)
        self.assertTrue(wrench_beatdown.can_reach(state))
        self.assertFalse(shocker.can_reach(state))
        state.collect(self.world.create_item(RAC3ITEM.SHOCK_BLASTER), prevent_sweep=True)
        self.assertTrue(shocker.can_reach(state))
