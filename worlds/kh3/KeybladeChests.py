"""Seed-owned Keyblade chest requirements."""

from __future__ import annotations

from .Data import (
    PORTAL_KEYBLADE_ITEM_NAMES,
    RANDOMIZED_KEYBLADE_ITEM_NAMES,
    WORLD_LOCATION_POOL_OPTIONS,
    chest_source_key,
    randomized_skein_worlds,
    resolve_item_runtime_token,
)
from .LogicData import SHARED_SKEIN_CHESTS
from .Options import KH3LocationPoolMode, PortalUnlocks, resolve_portal_unlocks

KEYBLADE_CHEST_FIELDS = (
    "keyblade_chest_keyblade", "keyblade_chest_token", "keyblade_chest_native",
)


def assign_keyblade_chests(rng, locations: list[dict], options, slot_data: dict | None = None,
                           *, portal_unlock_items: dict[str, str] | None = None) -> None:
    """Melody selection runs first, so converted chests override Chestsanity."""
    enabled = bool(options.chestsanity.value)
    candidates = {}
    for row in locations:
        for field in KEYBLADE_CHEST_FIELDS:
            row.pop(field, None)
        if not enabled or row.get("type") != "treasure" or "mom_song_id" in row:
            continue
        source_key = chest_source_key(row)
        if source_key in SHARED_SKEIN_CHESTS:
            randomized = bool(randomized_skein_worlds(options))
        else:
            world_option = WORLD_LOCATION_POOL_OPTIONS.get(row.get("world"))
            randomized = (
                world_option is not None
                and int(getattr(options, world_option).value) == KH3LocationPoolMode.option_randomize
            )
        if randomized:
            candidates[source_key] = row
    # Keep chest keys separate from the active world-door keys. In character
    # mode those same door Keyblades instead become the chest requirements.
    mode = options.portal_unlocks.value
    if portal_unlock_items is None:
        portal_unlock_items = resolve_portal_unlocks(mode, (slot_data or {}).get("mixed_portal_unlocks"))
    if mode == PortalUnlocks.option_party_members:
        pool = RANDOMIZED_KEYBLADE_ITEM_NAMES & PORTAL_KEYBLADE_ITEM_NAMES
    else:
        pool = RANDOMIZED_KEYBLADE_ITEM_NAMES.difference(portal_unlock_items.values())
    blades = sorted(pool - {"Pandora's Power", "Ultima Weapon"})
    saved = None
    if slot_data is not None:
        selected = [r for r in slot_data.get("bridge", {}).get("locations", [])
                    if any(f in r for f in KEYBLADE_CHEST_FIELDS)]
        saved = {(r.get("source_table"), r.get("source_id")): r for r in selected}
        if len(saved) != len(selected) or saved.keys() != candidates.keys():
            raise ValueError("Invalid Chestsanity chest assignments in tracker slot data.")
    for source_key, row in sorted(candidates.items()):
        blade = saved[source_key].get("keyblade_chest_keyblade") if saved is not None else rng.choice(blades)
        if blade not in blades:
            raise ValueError("Invalid Chestsanity Keyblade.")
        # No eligible chest key is required to open its world, so even its
        # native Keyblade needs an explicit chest lock.
        expected = dict(zip(KEYBLADE_CHEST_FIELDS, (blade, resolve_item_runtime_token(blade), False)))
        if saved is not None and (any(saved[source_key].get(k) != v for k, v in expected.items())
                                 or type(saved[source_key].get("keyblade_chest_native")) is not bool):
            raise ValueError("Invalid Chestsanity Keyblade identity in tracker slot data.")
        row.update(expected)
