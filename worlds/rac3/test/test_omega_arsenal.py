"""Omega Arsenal uses the seed's Ratchet 1 HP setting, even after /one_hp."""
from types import SimpleNamespace

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import non_prog_weapon_data
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.constants.player_type import RAC3PLAYERTYPE
from worlds.rac3.constants.status import RAC3STATUS
from worlds.rac3.constants.version import RAC3VERSION
from worlds.rac3.options.goal_museum_options import GoalMuseum
from worlds.rac3.options.prog_weapons_options import ProgressiveWeapons
from worlds.rac3.test.base import RAC3TestBase


class TestOmegaArsenal(RAC3TestBase):
    options = {"goal_museum": GoalMuseum.option_true}

    def setup_seed(self, ratchet: int, progressive: int = ProgressiveWeapons.option_disable) -> None:
        self.options = {
            **type(self).options,
            "one_hp_challenge": {RAC3PLAYERTYPE.RATCHET: ratchet, RAC3PLAYERTYPE.CLANK: 1},
            "progressive_weapons": progressive,
        }
        self.world_setup(seed=42)

    def test_regular_weapons(self) -> None:
        for ratchet in (0, 1):
            self.setup_seed(ratchet)
            trophy = self.world.get_location(RAC3TROPHY.PHOENIX_OMEGA_ARSENAL)
            for name in (RAC3ITEM.SHIELD_CHARGER, RAC3ITEM.MEGA_TESLA_BARRIER_UPGRADE):
                with self.subTest(ratchet=ratchet, missing=name):
                    state = self.multiworld.get_all_state()
                    self.assertTrue(trophy.can_reach(state))
                    state.remove(self.world.create_item(name))
                    self.assertEqual(trophy.can_reach(state), bool(ratchet))
                    state.remove(self.world.create_item(RAC3ITEM.MEGA_N90_HURRICANE_UPGRADE))
                    self.assertFalse(trophy.can_reach(state))

    def test_progressive_weapons(self) -> None:
        for mode in (ProgressiveWeapons.option_manual_leveling, ProgressiveWeapons.option_automatic_leveling):
            for ratchet in (0, 1):
                with self.subTest(mode=mode, ratchet=ratchet):
                    self.setup_seed(ratchet, mode)
                    trophy = self.world.get_location(RAC3TROPHY.PHOENIX_OMEGA_ARSENAL)
                    state = self.multiworld.get_all_state()
                    self.assertTrue(trophy.can_reach(state))
                    for _ in range(8):
                        state.remove(self.world.create_item(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER))
                        self.assertEqual(trophy.can_reach(state), bool(ratchet))
                    state.remove(self.world.create_item(RAC3ITEM.PROGRESSIVE_N60_STORM))
                    self.assertFalse(trophy.can_reach(state))

    def test_client_uses_original_setting_after_toggle_and_reconnect(self) -> None:
        game = Rac3Interface()
        game.options = SimpleNamespace()
        game.current_game = RAC3VERSION.US_ID
        award = (RAC3STATUS.OMEGA_ARSENAL_TROPHY, game.DataType.INT8)
        for ratchet in (1, 0):
            with self.subTest(ratchet=ratchet):
                self.setup_seed(ratchet)
                slot_data = self.world.fill_slot_data()
                game.proc_option(slot_data)
                game.weapon_levels = dict.fromkeys(non_prog_weapon_data, 8)
                game.weapon_levels[RAC3ITEM.RY3N0] = 5
                game.weapon_levels[RAC3ITEM.SHIELD_CHARGER] = 1
                game.options.one_hp_challenge[RAC3PLAYERTYPE.RATCHET] = 1 - ratchet
                self.assertEqual(slot_data[RAC3OPTION.ONE_HP_CHALLENGE][RAC3PLAYERTYPE.RATCHET], ratchet)
                game.challenge_mode_cycler()
                self.assertEqual(award in game.write_batcher, bool(ratchet))
                game.discard_pending_writes()
                game.weapon_levels[RAC3ITEM.N60_STORM] = 7
                game.challenge_mode_cycler()
                self.assertNotIn(award, game.write_batcher)
                game.discard_pending_writes()
