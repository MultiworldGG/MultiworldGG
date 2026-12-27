"""Regression tests for effects whose writes are discarded or fail in PINE."""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.constants.data.item import non_prog_weapon_data, RAC3_ITEM_DATA_TABLE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.speedups import RAC3SPEEDUPS
from worlds.rac3.constants.status import RAC3STATUS, status_on_off
from worlds.rac3.pypine import Pine


class TestTrapCleanup(TestCase):
    def setUp(self):
        self.memory = {}
        self.game = Rac3Interface()
        self.game.pypine = Mock(DataSize=Pine.DataSize)
        self.game.pypine.read_int8.side_effect = lambda address: self.memory.get(address, 0)
        self.game.pypine.read_int32.side_effect = lambda address: self.memory.get(address, 0)
        self.game.pypine.batch_write.side_effect = self.apply_writes
        self.game.enqueue_notification = Mock()
        self.game.options = SimpleNamespace(progressive_wrench=True, speedups={RAC3SPEEDUPS.REFRACTOR: True})
        self.game.UnlockItem = {RAC3ITEM.PROGRESSIVE_WRENCH: 0}
        self.game.timers = {}

    def apply_writes(self, writes: list[tuple[Pine.DataSize, int, bytes]]) -> None:
        for _, address, data in writes:
            self.memory[address] = int.from_bytes(data, "little")

    def apply_timers(self) -> None:
        self.game.timer_cycler()
        self.game.batch_write()

    def test_discarded_expiry_retries_once(self):
        for trap, status in (
            (RAC3ITEM.WRENCH_ONLY_TRAP, RAC3STATUS.DISARM),
            (RAC3ITEM.MIRROR_TRAP, RAC3STATUS.MIRROR_UNIVERSE),
            (RAC3ITEM.LOCK_TRAP, RAC3STATUS.WEAPON_LOCK),
            (RAC3ITEM.BLACK_SCREEN_TRAP, RAC3STATUS.BLACK_SCREEN),
            (RAC3ITEM.BLACK_SCREEN_TRAP, RAC3STATUS.BLACK_SCREEN_PROG_SCAN),
            (RAC3ITEM.INVISIBLE_TRAP, RAC3STATUS.INVISIBLE),
        ):
            with self.subTest(trap=trap, status=status):
                on, off = status_on_off[status]
                self.memory[status] = off
                self.memory[RAC3STATUS.PROGRESSIVE_SCAN] = int(status == RAC3STATUS.BLACK_SCREEN_PROG_SCAN)
                self.game.enqueue_notification.reset_mock()
                self.game.timers[trap] = float("inf")
                self.apply_timers()
                self.assertEqual(self.memory[status], on)
                self.game.timers[trap] = 0
                self.game.timer_cycler()
                self.game.discard_pending_writes()
                self.assertFalse(self.game.write_batcher)
                # An unrelated early flush must not acknowledge the discarded cleanup.
                self.game.batch_write()
                self.assertEqual(self.memory[status], on)
                self.apply_timers()
                self.assertEqual(self.memory[status], off)
                self.game.timer_cycler()
                self.assertFalse(self.game.write_batcher)
                self.game.enqueue_notification.assert_called_once()

    def test_failed_switch_from_disarm_to_wrench_only(self):
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = float("inf")
        self.apply_timers()
        self.game.UnlockItem[RAC3ITEM.PROGRESSIVE_WRENCH] = 1
        self.game.pypine.batch_write.side_effect = ConnectionError()
        with self.assertRaises(ConnectionError):
            self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.DISARM], 1)
        self.assertFalse(self.game.write_batcher)
        self.game.pypine.batch_write.side_effect = self.apply_writes
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.DISARM], 0)
        self.assertEqual(self.memory[RAC3STATUS.WRENCH_ONLY], 2)

    def test_lost_reply_after_activation(self):
        def lose_reply(writes: list[tuple[Pine.DataSize, int, bytes]]) -> None:
            self.apply_writes(writes)
            raise TimeoutError()

        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = float("inf")
        self.game.pypine.batch_write.side_effect = lose_reply
        with self.assertRaises(TimeoutError):
            self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.DISARM], 1)
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = 0
        self.game.pypine.batch_write.side_effect = self.apply_writes
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.DISARM], 0)

    def test_reactivated_trap_cancels_cleanup(self):
        self.game.timers[RAC3ITEM.LOCK_TRAP] = float("inf")
        self.apply_timers()
        self.game.timers[RAC3ITEM.LOCK_TRAP] = 0
        self.game.timer_cycler()
        self.game.discard_pending_writes()
        self.game.timers[RAC3ITEM.LOCK_TRAP] = float("inf")
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.WEAPON_LOCK], 1)
        self.game.timers[RAC3ITEM.LOCK_TRAP] = 0
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.WEAPON_LOCK], 0)

    def test_retry_respects_water_and_discarded_activation(self):
        self.game.timers[RAC3ITEM.WRENCH_ONLY_TRAP] = float("inf")
        self.game.timer_cycler()
        self.game.discard_pending_writes()
        self.memory[RAC3STATUS.DISARM] = 1
        self.game.UnlockItem[RAC3ITEM.PROGRESSIVE_WRENCH] = 1
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.DISARM], 1)
        self.game.timers.clear()
        self.game.timer_cycler()
        self.game.discard_pending_writes()
        self.memory[RAC3STATUS.WRENCH_ONLY] = 1
        self.apply_timers()
        self.assertEqual(self.memory[RAC3STATUS.WRENCH_ONLY], 1)

    def test_invisible_vehicle_retry_uses_current_flags(self):
        self.game.vehicle = 0x01A00000
        flags = self.game.vehicle + 0x34
        self.memory[flags] = 0x40
        self.game.timers[RAC3ITEM.INVISIBLE_TRAP] = float("inf")
        self.apply_timers()
        self.assertEqual(self.memory[flags], 0x41)
        self.game.timers[RAC3ITEM.INVISIBLE_TRAP] = 0
        self.game.timer_cycler()
        self.game.discard_pending_writes()
        self.memory[flags] = 0x81
        self.apply_timers()
        self.assertEqual(self.memory[flags], 0x80)

    def test_preexisting_vehicle_invisibility_is_preserved(self):
        self.game.vehicle = 0x01A00000
        flags = self.game.vehicle + 0x34
        self.memory[flags] = 0x41
        self.game.timers[RAC3ITEM.INVISIBLE_TRAP] = float("inf")
        self.apply_timers()
        self.game.timers[RAC3ITEM.INVISIBLE_TRAP] = 0
        self.apply_timers()
        self.assertEqual(self.memory[flags], 0x41)

    def test_no_ammo_retry_waits_for_normal_ammo(self):
        self.game.near_pda_vendor = Mock(return_value=False)
        self.game.UnlockItem = dict.fromkeys(non_prog_weapon_data, 0)
        self.game.UnlockItem[RAC3ITEM.NO_AMMO_TRAP] = 0
        self.game.UnlockItem[RAC3ITEM.SHOCK_BLASTER] = 1
        ammo = non_prog_weapon_data[RAC3ITEM.SHOCK_BLASTER].AMMO_ADDRESS
        self.memory[ammo] = 17
        self.game.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.NO_AMMO_TRAP].AP_CODE, None, None, 0)
        self.game.discard_pending_writes()
        for backup in (None, 0x001E0CD0):
            self.game.cycling_ammo_backup = backup
            self.game.process_delayed_things_cycler()
            self.game.batch_write()
            self.assertEqual(self.memory[ammo], 17)
        self.game.cycling_ammo_backup = 0
        self.game.process_delayed_things_cycler()
        self.game.discard_pending_writes()
        self.game.process_delayed_things_cycler()
        self.game.batch_write()
        self.assertEqual(self.memory[ammo], 0)
        self.assertFalse(self.game.delayed_no_ammo_trap)

    def test_refractor_retry_finds_receiver_again(self):
        self.game.planet = RAC3REGION.PHOENIX_ASSAULT
        self.game.new_planet = False
        self.game.UnlockItem[RAC3ITEM.REFRACTOR] = 1
        self.game.find_moby_by_id_iteration = Mock(side_effect=[0x01A00000, 0x01B00000])
        self.game.refractor_cycler()
        self.game.discard_pending_writes()
        self.game.refractor_cycler()
        self.game.batch_write()
        self.assertNotIn(0x01A000BE, self.memory)
        self.assertEqual(self.memory[0x01B000BE], 4)
        self.assertTrue(self.game.opened_live_refractor_door)
