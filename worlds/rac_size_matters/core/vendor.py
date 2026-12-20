from collections.abc import Callable
from typing import TYPE_CHECKING

from ..constants import Rac5Gadgets, Rac5Weapons
from ..locations import (
    GADGET_TO_LOCATION,
    MOD_TO_LOCATION,
    TITAN_TO_LOCATION,
    WEAPON_LEVEL_LOOKUP,
    WEAPON_TO_LOCATION,
)
from . import address_maps
from .address_maps import PLANET_ADDRESSES
from .controller import GlobalButtonState, PauseSelectButtons
from .menu import MenuStateValue

if TYPE_CHECKING:
    from ..pypine import Pine
    from .planets import PlanetInventory, PlanetUnlockState
    from .weapons import WeaponInventory

MAX_VENDOR_SLOTS = (address_maps.WEAPON_VENDOR_SLOTS - address_maps.WEAPON_VENDOR_ITEMS) // 4

# Weapon array slot index + 2.
WEAPON_VENDOR_IDS: dict[str, int] = {
    Rac5Weapons.LACERATOR:        0x02,
    Rac5Weapons.CONCUSSION_GUN:   0x03,
    Rac5Weapons.ACID_BOMB_GLOVE:  0x04,
    Rac5Weapons.AGENTS_OF_DOOM:   0x05,
    Rac5Weapons.BEE_MINE_GLOVE:   0x06,
    Rac5Weapons.STATIC_BARRIER:   0x07,
    Rac5Weapons.SHOCK_ROCKET:     0x08,
    Rac5Weapons.SNIPER_MINE:      0x09,
    Rac5Weapons.SCORCHER:         0x0A,
    Rac5Weapons.LASER_TRACER:     0x0B,
    Rac5Weapons.SUCK_CANNON:      0x0C,
    Rac5Weapons.MOOTATOR:         0x0D,
    Rac5Weapons.RYNO:             0x0F,
    Rac5Gadgets.HYPERSHOT:        0x10,
    Rac5Gadgets.SPROUT_O_MATIC:   0x11,
    Rac5Gadgets.POLARIZER:        0x12,
    Rac5Gadgets.PDA:              0x13,
    Rac5Gadgets.SHRINK_RAY:       0x14,
    Rac5Gadgets.BOLT_GRABBER:     0x15,
    Rac5Gadgets.MAP_O_MATIC:      0x17,
    Rac5Gadgets.BOX_BREAKER:      0x18,
}


_ITEM_IDS: dict[str, int] = WEAPON_VENDOR_IDS

_SLOT_TO_UNLOCK_ATTR: dict[str, str] = {
    "mod_slot_one":   "mod_unlock_one",
    "mod_slot_two":   "mod_unlock_two",
    "mod_slot_three": "mod_unlock_three",
}


class WeaponVendorMenu:
    def __init__(self) -> None:
        self.active = False

    def activate(self) -> None:
        self.active = True

    def deactivate(self) -> None:
        self.active = False

    def __repr__(self) -> str:
        return f"WeaponVendorMenu(active={self.active})"


class ModVendorMenu:
    def __init__(self) -> None:
        self.active = False

    def activate(self) -> None:
        self.active = True

    def deactivate(self) -> None:
        self.active = False

    def __repr__(self) -> str:
        return f"ModVendorMenu(active={self.active})"


class VendorInventory:
    """Vendor item list; add_weapon() collects names and refresh() writes them."""

    def __init__(
        self,
        pine: "Pine",
        planet: "PlanetInventory",
        planet_unlock: "PlanetUnlockState",
        send_location: Callable[[str], None],
        log: Callable[[str], None] | None = None,
        is_weapon_ap_owned: Callable[[str], bool] | None = None,
        is_gadget_ap_owned: Callable[[str], bool] | None = None,
        is_weapon_level_checks_enabled: Callable[[], bool] | None = None,
    ) -> None:
        self.pine = pine
        self.planet = planet
        self.planet_unlock = planet_unlock
        self.send_location = send_location
        self._log = log or (lambda msg: None)
        self._is_weapon_ap_owned = is_weapon_ap_owned or (lambda name: False)
        self._is_gadget_ap_owned = is_gadget_ap_owned or (lambda name: False)
        self._is_weapon_level_checks_enabled = is_weapon_level_checks_enabled or (lambda: False)
        self.weapons: WeaponInventory = planet.weapons
        self._items: list[str] = []

        self._weapon_vendor_open:      bool = False
        self._mod_vendor_open:         bool = False
        self._pda_open:                bool = False
        self.show_purchasable_weapons: bool = True
        self.native_plan = None
        self._native_purchase_pending = False
        self.location_rules = None
        self.rule_items: dict[str, int] = {}
        self._reached_cache: tuple[dict[str, int], set[str]] | None = None

    def configure_rules(self, data) -> None:
        from ..vendor_rules import VERSION

        if data is None or data.get("version") != VERSION:
            raise ValueError("Unsupported vendor rules version")
        self.location_rules = data
        self.rule_items = {}
        self._reached_cache = None

    def _location_accessible(self, location: str | None) -> bool:
        from ..vendor_rules import location_accessible, reachable_regions

        # rule_items may be replaced or mutated in place, so key the cache on a snapshot.
        if self._reached_cache is None or self._reached_cache[0] != self.rule_items:
            self._reached_cache = (dict(self.rule_items),
                                   reachable_regions(self.location_rules["regions"], self.rule_items))
        return location_accessible(self.location_rules, location, self.rule_items, self._reached_cache[1])

    def record_native_purchase(self, kind: str, location: str) -> None:
        """Adopt a native journal event without inferring gameplay ownership."""
        self._native_purchase_pending = True
        if kind == "base":
            self.weapons.vendor_locations[location] = True
        else:
            name = next(name for name, loc in TITAN_TO_LOCATION.items() if loc == location)
            self.weapons.titan_purchased[name] = True

    def controller(self) -> GlobalButtonState | None:
        """Controller state, or None with no planet or no mapped address."""
        planet_id = self.planet.planet_id
        if planet_id is None:
            return None
        planet = PLANET_ADDRESSES.get(planet_id)
        if planet is None or planet.controller_pause_select_v2 is None:
            return None
        return GlobalButtonState.read(self.pine, planet_id)

    def _is_purchased(self, name: str) -> bool:
        loc = WEAPON_TO_LOCATION.get(name) or GADGET_TO_LOCATION.get(name)
        return bool(loc and self.weapons.vendor_locations.get(loc, False))

    def _is_titan_eligible(self, name: str) -> bool:
        return (not self.weapons.titan_purchased.get(name, False)
                and self._location_accessible(TITAN_TO_LOCATION.get(name)))

    def _is_titan_pending(self, name: str) -> bool:
        """Whether the slot offers the Titan. Requires the base bought at this vendor, not just AP ownership; Mootator
        goes by level."""
        if not self._is_titan_eligible(name):
            return False
        base_loc = WEAPON_TO_LOCATION.get(name)
        if base_loc is None:
            return self.weapons.get_level(name) >= 3
        return self._is_purchased(name)

    def _purchasable_names(self) -> list[str]:
        """Items on the buy view. A Titan-eligible weapon stays listed until its Titan is bought."""
        names = []
        for name, location in WEAPON_TO_LOCATION.items():
            target = TITAN_TO_LOCATION.get(name) if self._is_purchased(name) else location
            if self._is_purchased(name) and self.weapons.titan_purchased.get(name, False):
                continue
            if self._location_accessible(target):
                names.append(name)
        # Mootator has no base purchase location.
        for name, location in TITAN_TO_LOCATION.items():
            if name not in WEAPON_TO_LOCATION and not self.weapons.titan_purchased.get(name, False):
                if self.weapons.get_level(name) >= 3 and self._location_accessible(location):
                    names.append(name)
        for name, location in GADGET_TO_LOCATION.items():
            if not self._is_purchased(name) and self._location_accessible(location):
                names.append(name)
        return names

    def purchasable_locations(self) -> list[str]:
        """Locations purchasable at the buy view, for hinting."""
        locations: list[str] = []
        for name in self._purchasable_names():
            if self._is_titan_pending(name):
                loc = TITAN_TO_LOCATION.get(name)
            else:
                loc = WEAPON_TO_LOCATION.get(name) or GADGET_TO_LOCATION.get(name)
            if loc:
                locations.append(loc)
        return locations

    def mod_locations(self) -> list[str]:
        """Mod locations currently reachable, for hinting."""
        return [
            loc for (_weapon, _slot), loc in MOD_TO_LOCATION.items()
            if self._is_mod_location_accessible(loc)
        ]

    def _is_mod_location_accessible(self, loc: str) -> bool:
        return self._location_accessible(loc)

    def _mod_vendor_weapons(self) -> list[str]:
        """Weapons with at least one reachable mod location, owned or not."""
        weapons: list[str] = []
        for (weapon, _slot), loc in MOD_TO_LOCATION.items():
            if self._is_mod_location_accessible(loc) and weapon not in weapons:
                weapons.append(weapon)
        return weapons

    def _apply_mod_unlock_flags(self) -> None:
        """Write mod_unlock_N by reachability, not ownership. Also sets `unlocked`; close() reverts it."""
        reachable_weapons = set(self._mod_vendor_weapons())
        for (weapon, slot), loc in MOD_TO_LOCATION.items():
            reachable = self._is_mod_location_accessible(loc)
            unlock_attr = _SLOT_TO_UNLOCK_ATTR[slot]
            self.weapons.set_mod_unlock(weapon, unlock_attr, reachable)
            self.weapons.set(weapon, weapon in reachable_weapons)

    def _set_items(self, names: list[str]) -> None:
        self._items = []
        for name in names:
            self.add_weapon(name)

    def _set_weapon_view(self, purchases: bool) -> None:
        if self.native_plan is None:
            raise RuntimeError("Native vendor patch must be installed before opening the vendor")
        self.native_plan._validate(replacement=True)
        if self._pda_open:
            purchases = False
        self.show_purchasable_weapons = purchases
        self.pine.write_int32(self.native_plan.view_mode, 0 if purchases else 1)
        names = self._purchasable_names() if purchases else [
            name for name in self.weapons.weapons if self._is_weapon_ap_owned(name)]
        self._set_items(names)
        self.refresh(MenuStateValue.PDA if self._pda_open else MenuStateValue.WEAPONS_VENDOR)

    def pda_vendor(self) -> None:
        """Use native PDA ammo prices and restrictions, without purchase views or controls."""
        if not self._pda_open:
            self._pda_open = True
            self._weapon_vendor_open = True
            self._set_weapon_view(False)

    def weapon_vendor(self) -> None:
        """D-pad left shows AP checks, right shows owned-weapon ammo. Purchases come from NativeRuntime's journals."""
        if not self._weapon_vendor_open:
            self._weapon_vendor_open = True
            self._set_weapon_view(bool(self._purchasable_names()))
        controller = self.controller()
        if controller is not None:
            if controller.pressed(PauseSelectButtons.D_PAD_RIGHT) and self.show_purchasable_weapons:
                self._set_weapon_view(False)
            elif controller.pressed(PauseSelectButtons.D_PAD_LEFT) and not self.show_purchasable_weapons:
                self._set_weapon_view(True)
        if self._native_purchase_pending:
            self._native_purchase_pending = False
            if self.show_purchasable_weapons:
                self._set_weapon_view(bool(self._purchasable_names()))

    def close(self) -> None:
        """Reset the view. Weapon visits require no inventory restoration."""
        if self._mod_vendor_open:
            self.weapons.revert_unowned(self._is_weapon_ap_owned)
        self._weapon_vendor_open = False
        self._mod_vendor_open = False
        self._pda_open = False
        self.show_purchasable_weapons = True
        self._native_purchase_pending = False

    def _refresh_mod_vendor(self) -> None:
        """Rebuild the mod vendor's weapon list and unlock flags."""
        weapons_sold = self._mod_vendor_weapons()
        self.weapons.apply_vendor_locations(frozenset(weapons_sold))
        self._apply_mod_unlock_flags()
        self._set_items(weapons_sold)
        self.refresh(MenuStateValue.MOD_VENDOR)

    def mod_vendor(self) -> None:
        if not self._mod_vendor_open:
            self._mod_vendor_open = True
            self._refresh_mod_vendor()

        controller = self.controller()
        if controller is not None and controller.pressed(PauseSelectButtons.D_PAD_UP):
            self._refresh_mod_vendor()

        changed = self.weapons.check()

        for name in changed["weapons"]:
            if not self._is_weapon_ap_owned(name):
                self.weapons.weapons[name] = False

        newly_purchased = False
        for weapon, slot in changed["mods"]:
            loc = MOD_TO_LOCATION.get((weapon, slot))
            if loc:
                self.weapons.vendor_locations[loc] = True
                self.send_location(loc)
                newly_purchased = True

        if self._is_weapon_level_checks_enabled():
            for name, level in changed["levels"]:
                loc = WEAPON_LEVEL_LOOKUP.get((name, level))
                if loc:
                    self.send_location(loc)

        if newly_purchased:
            self._refresh_mod_vendor()

    def add_weapon(self, weapon: str) -> None:
        if weapon in _ITEM_IDS and weapon not in self._items:
            self._items.append(weapon)

    def force_refresh(self) -> None:
        """Rewrite the open vendor's item list immediately (debug command)."""
        if self._weapon_vendor_open:
            self._set_weapon_view(self.show_purchasable_weapons)
        elif self._mod_vendor_open:
            self._refresh_mod_vendor()

    def refresh(self, menu_value: MenuStateValue) -> None:
        """Write the item list then poke the menu update field. Ids go before the count, so a torn read never sees a
        count the array can't satisfy."""
        item_ids = [_ITEM_IDS[name] for name in self._items]
        for i, item_id in enumerate(item_ids):
            self.pine.write_bytes(address_maps.WEAPON_VENDOR_ITEMS + i * 4, item_id.to_bytes(4, "little"))
        for i in range(len(item_ids), MAX_VENDOR_SLOTS):
            self.pine.write_bytes(address_maps.WEAPON_VENDOR_ITEMS + i * 4, (0).to_bytes(4, "little"))
        self.pine.write_bytes(address_maps.WEAPON_VENDOR_SLOTS, len(item_ids).to_bytes(4, "little"))
        self.planet.menu.set(menu_value)

    def __repr__(self) -> str:
        return (
            f"VendorInventory(items={list(self._items)}, "
            f"weapon_open={self._weapon_vendor_open}, mod_open={self._mod_vendor_open}, "
            f"show_purchasable={self.show_purchasable_weapons}, "
            f"planet_id={self.planet.planet_id!r}, controller={self.controller()!r})"
        )
