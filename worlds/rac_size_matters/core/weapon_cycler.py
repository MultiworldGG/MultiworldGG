from collections.abc import Callable
from enum import IntEnum
from typing import TYPE_CHECKING

from .address_maps import WEAPON_CYCLER_ADDRS_BY_PLANET

if TYPE_CHECKING:
    from ..pypine import Pine


class WeaponCycleState(IntEnum):
    IDLE   = 0x00
    PICKUP = 0x0C

EMPTY_WEAPON_ID = 1


class WeaponCyclerField:
    """One 4-byte weapon-cycler field; `attr` names the address attribute (None makes it a no-op)."""

    def __init__(self, attr: str) -> None:
        self.attr = attr

    def __get__(self, instance, owner) -> int | None:
        if instance is None:
            return None
        address = getattr(instance, self.attr)
        if address is None:
            return None
        return instance.pine.read_int32(address)

    def __set__(self, instance, value: int) -> None:
        address = getattr(instance, self.attr)
        if address is not None:
            instance.pine.write_int32(address, value)


class WeaponCyclerInventory:
    """Per-planet weapon cycler. Cutscene-forced weapons AP hasn't granted are clamped back by check()."""

    applied_weapon = WeaponCyclerField("apply_addr")
    cycle_state    = WeaponCyclerField("state_addr")
    current_weapon = WeaponCyclerField("current_addr")
    stored_weapon  = WeaponCyclerField("stored_addr")

    def __init__(self, pine: "Pine") -> None:
        self.pine = pine
        self.apply_addr:   int | None = None
        self.state_addr:   int | None = None
        self.current_addr: int | None = None
        self.stored_addr:  int | None = None
        self._prev_vendor_active: bool = False

    def set_base(self, planet_id: int) -> None:
        addrs = WEAPON_CYCLER_ADDRS_BY_PLANET.get(planet_id)
        if addrs is None:
            self.apply_addr = self.state_addr = self.current_addr = self.stored_addr = None
        else:
            self.apply_addr, self.state_addr, self.current_addr, self.stored_addr = addrs

    def initialize(self, fallback_weapon_id: Callable[[], int | None]) -> None:
        """First planet-ready: set cycle_state to 1 and equip an owned weapon; the initial state blocks weapon
        application."""
        if not self.is_ready:
            return
        self.cycle_state = 1
        weapon_id = fallback_weapon_id() or EMPTY_WEAPON_ID
        self.applied_weapon = weapon_id
        self.stored_weapon  = weapon_id

    @property
    def is_ready(self) -> bool:
        return self.apply_addr is not None

    @property
    def is_picking_up(self) -> bool:
        state = self.cycle_state
        return state is not None and state == WeaponCycleState.PICKUP

    def can_write(self, *, vendor_active: bool) -> bool:
        """False during a pickup animation or while a vendor owns this memory."""
        return self.is_ready and not self.is_picking_up and not vendor_active

    def apply(self, weapon_id: int, *, vendor_active: bool) -> bool:
        """Equip `weapon_id`; False during a pickup animation or an open vendor."""
        if not self.can_write(vendor_active=vendor_active):
            return False
        self.applied_weapon = weapon_id
        return True

    def check(
        self, *, is_ap_owned: Callable[[int], bool], vendor_active: bool,
        fallback_weapon_id: Callable[[], int | None],
    ) -> None:
        """Clamp game-forced unowned weapons to EMPTY_WEAPON_ID. The wrench also reads as EMPTY_WEAPON_ID, so only a
        raw 0 gets the fallback weapon."""
        just_closed_vendor = self._prev_vendor_active and not vendor_active
        self._prev_vendor_active = vendor_active

        if not self.is_ready or self.is_picking_up or vendor_active or just_closed_vendor:
            return

        current = self.current_weapon
        if current is not None and current not in (0, EMPTY_WEAPON_ID) and not is_ap_owned(current):
            fallback = fallback_weapon_id()
            self.applied_weapon = fallback if fallback else EMPTY_WEAPON_ID
            current = self.applied_weapon
        elif current == 0:
            fallback = fallback_weapon_id()
            self.applied_weapon = fallback if fallback else EMPTY_WEAPON_ID

        stored = self.stored_weapon
        if stored is not None and stored not in (0, EMPTY_WEAPON_ID) and not is_ap_owned(stored):
            self.stored_weapon = EMPTY_WEAPON_ID

    def __repr__(self) -> str:
        return (
            f"WeaponCyclerInventory(current={self.current_weapon!r}, "
            f"stored={self.stored_weapon!r}, state={self.cycle_state!r})"
        )
