"""Scouted AP rewards keyed by the native purchase, never by its display icon."""
from dataclasses import dataclass

from ..core.notifications import item_text, player_text
from ..core.vendor import WEAPON_VENDOR_IDS
from ..locations import ALL_LOCATIONS, GADGET_TO_LOCATION, MOD_TO_LOCATION, TITAN_TO_LOCATION, WEAPON_TO_LOCATION


@dataclass(frozen=True)
class VendorReward:
    location_id: int
    item_id: int
    recipient_slot: int
    item_name: str
    recipient_name: str
    flags: int

    @property
    def progression(self):
        return bool(self.flags & 1)

    @property
    def trap(self):
        return bool(self.flags & 4)

    @property
    def title(self):
        return item_text(self.item_name, self.trap)

    @property
    def mod_description(self):
        kind = b"useful item" if self.progression else b"item"
        return kind + b" for " + player_text(self.recipient_name)

    @property
    def challenge_description(self):
        return b"Beat to unlock " + self.title + b" for " + player_text(self.recipient_name)


class VendorScouts:
    def __init__(self, location_ids):
        self.location_ids = dict(location_ids)
        self.locations = {}
        for kind, mapping in ((0, WEAPON_TO_LOCATION | GADGET_TO_LOCATION),
                              (2, TITAN_TO_LOCATION)):
            self.locations.update({(kind, WEAPON_VENDOR_IDS[key]): location_ids[name]
                                   for key, name in mapping.items() if name in location_ids})
        self.allowed = set(self.locations.values()) | {
            location_ids[name] for name in MOD_TO_LOCATION.values() if name in location_ids}
        self.allowed.update(location_ids[name] for name, location in ALL_LOCATIONS.items()
                            if name in location_ids and location.completed.source in ("challenges", "skyboard"))
        self.rewards = {}

    def request(self, server_locations):
        return {"cmd": "LocationScouts", "locations": sorted(self.allowed & set(server_locations)),
                "create_as_hint": 0}

    def update(self, items, item_name, player_name):
        for item in items:
            if item.location in self.allowed:
                self.rewards[item.location] = VendorReward(
                    item.location, item.item, item.player,
                    item_name(item.item, item.player), player_name(item.player), item.flags)

    def for_purchase(self, kind, native_id):
        return self.rewards.get(self.locations.get((kind, native_id)))

    def for_location(self, name):
        return self.rewards.get(self.location_ids.get(name))
