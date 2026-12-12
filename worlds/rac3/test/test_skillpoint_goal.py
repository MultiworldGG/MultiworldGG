"""Regression tests for the Skill Point goal."""
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.skillpoints import RAC3SKILLPOINT
from worlds.rac3.options.goal_bio_options import GoalBio
from worlds.rac3.options.goal_nef_options import GoalNef
from worlds.rac3.options.goal_skillpoints_options import GoalSkillpoints
from worlds.rac3.options.lock_cc_options import LockCommandCenter
from worlds.rac3.options.skillpoints_options import SkillPoints
from worlds.rac3.options.vidcomics_options import VidComics
from worlds.rac3.test.base import RAC3TestBase


class TestLockedCommandCenterSkillPointGoal(RAC3TestBase):
    options = {
        "goal_bio": GoalBio.option_false,
        "goal_nef": GoalNef.option_true,
        "goal_skillpoints": GoalSkillpoints.range_end,
        "lock_command_center": LockCommandCenter.option_true,
        "skill_points": SkillPoints.option_all,
        "vidcomics": VidComics.option_false,
    }

    def test_locked_command_center_requires_final_vidcomic(self):
        comic_skill = self.world.get_location(RAC3SKILLPOINT.PHOENIX_COMIC_5)
        self.assertTrue(comic_skill.is_event)
        self.assertEqual(self.world.options.goal_skillpoints.value, 29)

        last_comic = self.get_item_by_name(RAC3ITEM.PROGRESSIVE_VIDCOMIC)
        self.multiworld.itempool.remove(last_comic)
        self.world.get_location(RAC3LOCATION.COMMAND_CENTER_NEFARIOUS).place_locked_item(last_comic)

        state = self.multiworld.get_all_state()
        infobot = self.world.get_location(RAC3LOCATION.COMMAND_CENTER_INFOBOT)
        self.assertEqual(state.count(RAC3ITEM.PROGRESSIVE_VIDCOMIC, self.player), 4)
        self.assertFalse(infobot.can_reach(state))

        state.collect(last_comic)
        state.sweep_for_advancements()
        self.assertTrue(infobot.can_reach(state))
