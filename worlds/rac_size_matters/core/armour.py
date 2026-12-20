from dataclasses import dataclass, replace
from enum import IntEnum, IntFlag

from ..locations.model import LocationView
from ..locations.shared import LOCATIONS
from ..pypine import Pine
from . import address_maps
from .states.base_state import BaseState

_BOOTS_MASK = 0xF0


class ArmourSet(IntEnum):
    """Value an equipped armour slot holds."""

    Wildfire = 1
    Sludge = 2
    Crystallix = 3
    Electroshock = 4
    MegaBomb = 5
    Hyperborean = 6
    Chameleon = 7


class ArmourPiece(IntFlag):
    """Armour pieces are bits in a byte: chestplate 0x01, helmet 0x02, gloves 0x04,
    boots 0x10 (any value with bit 4 set counts as boots equipped)."""

    NONE = 0
    CHESTPLATE = 0x01
    HELMET = 0x02
    GLOVES = 0x04
    BOOTS = 0x10
    ALL = 0x17

    @classmethod
    def from_raw(cls, value: int) -> "ArmourPiece":
        """Boots are any value with bit 4 set."""
        normalized = value & 0x0F
        if value & _BOOTS_MASK:
            normalized |= cls.BOOTS
        return cls(normalized)


@dataclass
class ArmourSnapshot:
    """Armour state; fields left as None are skipped by ArmourStruct.write()."""

    chestplate: ArmourSet | None = None
    helmet: ArmourSet | None = None
    gloves_left: ArmourSet | None = None
    gloves_right: ArmourSet | None = None
    boots_left: ArmourSet | None = None
    boots_right: ArmourSet | None = None
    wildfire: ArmourPiece | None = None
    sludge: ArmourPiece | None = None
    crystallix: ArmourPiece | None = None
    electroshock: ArmourPiece | None = None
    mega_bomb: ArmourPiece | None = None
    hyperborean: ArmourPiece | None = None
    chameleon: ArmourPiece | None = None

    @classmethod
    def read_bytes(cls, raw: bytes) -> "ArmourSnapshot":
        if len(raw) != 13:
            raise ValueError("Incomplete armour snapshot")
        slots = [ArmourSet(value) if value else None for value in raw[:6]]
        pieces = [ArmourPiece.from_raw(value) for value in raw[6:]]
        return cls(*slots, *pieces)

    def owned_mask(self) -> int:
        """One bit per armour set (in SET_FIELDS order) with any piece owned."""
        return sum(1 << i for i, name in enumerate(ArmourStruct.SET_FIELDS) if getattr(self, name))


class ArmourStruct:
    """Batched pine read/write over the full armour block."""

    BASE_ADDRESS = address_maps.Address("ARMOUR_BASE")
    pine: Pine | None = None
    GameState: ArmourSnapshot | None = None

    _fields_ = [
        ("chestplate", Pine.DataSize.INT8),
        ("helmet", Pine.DataSize.INT8),
        ("gloves_left", Pine.DataSize.INT8),
        ("gloves_right", Pine.DataSize.INT8),
        ("boots_left", Pine.DataSize.INT8),
        ("boots_right", Pine.DataSize.INT8),
        ("wildfire", Pine.DataSize.INT8),
        ("sludge", Pine.DataSize.INT8),
        ("crystallix", Pine.DataSize.INT8),
        ("electroshock", Pine.DataSize.INT8),
        ("mega_bomb", Pine.DataSize.INT8),
        ("hyperborean", Pine.DataSize.INT8),
        ("chameleon", Pine.DataSize.INT8),
    ]

    SLOT_FIELDS: tuple[str, ...] = (
        "chestplate",
        "helmet",
        "gloves_left",
        "gloves_right",
        "boots_left",
        "boots_right",
    )
    SET_FIELDS: tuple[str, ...] = (
        "wildfire",
        "sludge",
        "crystallix",
        "electroshock",
        "mega_bomb",
        "hyperborean",
        "chameleon",
    )

    @classmethod
    def _iter_fields(cls):
        """Yield (name, size, address) for each field, laid out back-to-back from BASE_ADDRESS."""
        offset = 0
        for name, size in cls._fields_:
            yield name, size, cls.BASE_ADDRESS + offset
            offset += size

    def read(self) -> None:
        """Read every field: a slot is None when unequipped, else its ArmourSet; sets are boots-normalized pieces."""
        self.GameState = ArmourSnapshot.read_bytes(self.pine.read_bytes(self.BASE_ADDRESS, 13))

    def write(self, snapshot: ArmourSnapshot) -> None:
        """Write only the fields set on `snapshot`."""
        writes = [
            (size, address, self.pine.to_bytes(int(value), size))
            for name, size, address in self._iter_fields()
            if (value := getattr(snapshot, name)) is not None
        ]
        self.pine.batch_write(writes)


@dataclass(frozen=True, slots=True)
class ArmourPickup:
    set_key: str
    piece: ArmourPiece
    name: str
    planet: str


ARMOUR_PICKUPS = tuple(
    ArmourPickup(location.completed.key, ArmourPiece(location.completed.mask), location.name, location.planet)
    for location in LOCATIONS
    if location.completed.source == "armour"
)
ARMOUR_FLAG_TO_LOCATION = LocationView(
    LOCATIONS,
    lambda location: location.completed.source == "armour",
    key=lambda location: (location.completed.key, ArmourPiece(location.completed.mask)),
    value=lambda location: location.name,
)



class ArmourInventory(BaseState):
    """ap_armour is what AP granted, the only real ownership; game_armour is what was physically picked up this playthrough."""

    def __init__(self, pine: Pine) -> None:
        super().__init__()
        self.pine = pine
        self.struct = ArmourStruct()
        self.struct.pine = pine
        self.ap_armour: ArmourSnapshot = ArmourSnapshot()
        self.game_armour: ArmourSnapshot = ArmourSnapshot()

    def read(self) -> ArmourSnapshot:
        """Batched read of the full armour block."""
        self.struct.read()
        return self.struct.GameState

    def sync_equipped(self, data: dict[str, int]) -> None:
        """Write an Archipelago data-storage dict into the equipped slots."""
        fields = {name: int(value) for name, value in data.items() if name in ArmourStruct.SLOT_FIELDS}
        self.struct.write(ArmourSnapshot(**fields))

    def set_ap_armour(self, data: dict[str, int]) -> None:
        """Replace ap_armour from an AP data-storage dict without writing memory."""
        fields = {
            name: ArmourPiece.from_raw(int(value)) for name, value in data.items() if name in ArmourStruct.SET_FIELDS
        }
        self.ap_armour = ArmourSnapshot(**fields)

    def record_pickup(self, pieces: dict[str, ArmourPiece]) -> None:
        """Merge new pickups into game_armour so check() doesn't report them again."""
        merged = {name: (getattr(self.game_armour, name) or ArmourPiece.NONE) | piece for name, piece in pieces.items()}
        self.game_armour = replace(self.game_armour, **merged)

    def check(self) -> dict[str, ArmourPiece]:
        """Bits in memory not yet accounted for by ap_armour or game_armour, per set."""
        current = self.read()
        new_pieces: dict[str, ArmourPiece] = {}
        for name in ArmourStruct.SET_FIELDS:
            raw = int(getattr(current, name) or 0)
            known = int(getattr(self.ap_armour, name) or 0) | int(getattr(self.game_armour, name) or 0)
            new_bits = raw & ~known
            if new_bits:
                new_pieces[name] = ArmourPiece(new_bits)
        if new_pieces:
            self.record_pickup(new_pieces)
        return new_pieces

    def apply_full(self) -> None:
        """Write ap_armour to memory."""
        fields = {name: (getattr(self.ap_armour, name) or ArmourPiece.NONE) for name in ArmourStruct.SET_FIELDS}
        self.struct.write(ArmourSnapshot(**fields))

    def apply_collected_only(self) -> None:
        """Show only game_armour during the death sequence; apply_full() restores AP ownership on respawn."""
        fields = {name: (getattr(self.game_armour, name) or ArmourPiece.NONE) for name in ArmourStruct.SET_FIELDS}
        self.struct.write(ArmourSnapshot(**fields))

    def clear_unlocked(self) -> None:
        """Zero every unlocked-set byte so the next pickup reads as a clean 0->1."""
        self.struct.write(ArmourSnapshot(**dict.fromkeys(ArmourStruct.SET_FIELDS, ArmourPiece.NONE)))

    def __repr__(self) -> str:
        return f"ArmourInventory(ap={self.ap_armour!r}, game={self.game_armour!r})"
