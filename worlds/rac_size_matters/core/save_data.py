from dataclasses import asdict, dataclass, field

from ..data.weapons import WEAPON_MAX_LEVELS


@dataclass
class RAC5SaveData:
    """Playthrough state AP can't rebuild: quick-select loadout, equipped armour and weapon levels. Ownership always
    comes from items_received."""

    quick_select: dict[str, int] = field(default_factory=dict)
    armour_slots: dict[str, int] = field(default_factory=dict)
    weapon_state: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict | None) -> "RAC5SaveData":
        if not isinstance(data, dict):
            return cls()
        raw = data.get("weapon_state")
        levels = {
            name: value for name, value in raw.items()
            if name in WEAPON_MAX_LEVELS and type(value) is int and 0 <= value < WEAPON_MAX_LEVELS[name]
        } if isinstance(raw, dict) else {}
        return cls(
            quick_select=dict(data.get("quick_select") or {}),
            armour_slots=dict(data.get("armour_slots") or {}),
            weapon_state=levels,
        )


def highest_weapon_levels(*snapshots: dict[str, int]) -> dict[str, int]:
    """Highest level per weapon across `snapshots`; levels never go down, so a lower reading is stale."""
    levels: dict[str, int] = {}
    for snapshot in snapshots:
        for name, value in snapshot.items():
            if name not in WEAPON_MAX_LEVELS or type(value) is not int:
                continue
            if 0 <= value < WEAPON_MAX_LEVELS[name] and value > levels.get(name, -1):
                levels[name] = value
    return levels
