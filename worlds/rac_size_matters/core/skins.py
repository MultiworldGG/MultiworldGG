import random
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

from . import address_maps
from .structs.game import SkinStruct

if TYPE_CHECKING:
    from ..pypine import Pine


@dataclass(frozen=True)
class SkinData:
    unlock_mask: int
    equip_id:    int


class Skin(Enum):
    """Unlock mask / equip id pairs for each single-player skin. Multiplayer skins come from the
    standalone skins patch, outside the client."""
    DEFAULT          = SkinData(unlock_mask=0x01, equip_id=0x00)
    PIRATE_RATCHET   = SkinData(unlock_mask=0x02, equip_id=0x01)
    GODZILLA_RATCHET = SkinData(unlock_mask=0x04, equip_id=0x02)
    TRASH_RATCHET    = SkinData(unlock_mask=0x08, equip_id=0x03)
    SWIM_RATCHET     = SkinData(unlock_mask=0x10, equip_id=0x04)
    KANGA_RATCHET    = SkinData(unlock_mask=0x20, equip_id=0x05)
    HIRO_RATCHET     = SkinData(unlock_mask=0x40, equip_id=0x06)

    @property
    def unlock_mask(self) -> int:
        return self.value.unlock_mask

    @property
    def equip_id(self) -> int:
        return self.value.equip_id


SKIN_BY_EQUIP_ID: dict[int, Skin] = {s.equip_id: s for s in Skin}
ALL_SKINS_UNLOCK_MASK: int = 0x7F
MULTIPLAYER_SKIN_NAMES: tuple[str, ...] = (
    "Multiplayer Ratchet", "Snowman", "HotBot", "Qwark", "Ninja", "Training Bot", "Nurse",
    "Technomite", "Dan", "Low Rider Ratchet", "Samurai Ratchet", "Kangaroo Ratchet", "Tuxedo Ratchet",
)
FIRST_MULTIPLAYER_EQUIP_ID: int = 7
# The menu stores an equip id; the save keeps the loaded hero model id separately.
# Multiplayer skins added by the standalone PNACH use the same id for both.
MODEL_IDS: tuple[int, ...] = (
    0, 5, 4, 6, 3, 1, 2,
    *range(FIRST_MULTIPLAYER_EQUIP_ID, FIRST_MULTIPLAYER_EQUIP_ID + len(MULTIPLAYER_SKIN_NAMES)),
)
MODEL_ID_SAVE_ADDRESS: int = 0x1F4C77E
# The PNACH points the hero descriptor table at this offset inside the hero buffer.
PNACH_DESCRIPTORS_OFFSET: int = 0x74800


def skin_name(equip_id: int) -> str:
    if equip_id >= FIRST_MULTIPLAYER_EQUIP_ID:
        return MULTIPLAYER_SKIN_NAMES[equip_id - FIRST_MULTIPLAYER_EQUIP_ID]
    return SKIN_BY_EQUIP_ID[equip_id].name.replace("_", " ").title()


class SkinSlot:
    """One SkinStruct field (unlocked bitmask or equipped id)."""

    def __init__(self, field: str) -> None:
        self.field = field

    @property
    def address(self):
        return SkinStruct.address_of(self.field)

    def __get__(self, instance, owner) -> int | None:
        if instance is None:
            return None
        return instance.pine.read_int8(self.address)

    def __set__(self, instance, value: int) -> None:
        if instance is None:
            return
        instance.pine.write_int8(self.address, value)


class SkinInventory:
    """Equips a chosen skin through the save's skin bytes; the game loads it on the next planet load."""

    unlocked = SkinSlot("unlocked")
    equipped = SkinSlot("equipped")

    def __init__(self, pine: "Pine") -> None:
        self.pine = pine
        self._equip_id = Skin.DEFAULT.equip_id
        self._pending = False

    def get(self) -> Skin:
        return SKIN_BY_EQUIP_ID.get(self.equipped, Skin.DEFAULT)

    def choose(self, skin: Skin) -> None:
        """Queue a skin without touching memory; setup() writes it once the game is connected."""
        self._choose_equip_id(skin.equip_id)

    def _choose_equip_id(self, equip_id: int) -> None:
        self._equip_id = equip_id
        self._pending = True

    def choose_by_option(self, value: int) -> None:
        self.choose(SKIN_BY_EQUIP_ID.get(value, Skin.DEFAULT))

    def set(self, skin: Skin) -> None:
        self.choose(skin)
        self.setup()

    def setup(self) -> None:
        """Rewrite a chosen skin after a save load could replace it; then leave the menu choice alone."""
        self.unlocked = ALL_SKINS_UNLOCK_MASK
        if self._pending:
            self.equipped = self._equip_id
            self.pine.write_int8(address_maps.save_address(MODEL_ID_SAVE_ADDRESS), MODEL_IDS[self._equip_id])

    def multiplayer_skins_installed(self) -> bool:
        buffer = self.pine.read_int32(address_maps.HERO_BUFFER_POINTER)
        if buffer == 0:
            return False
        return self.pine.read_int32(address_maps.HERO_DESCRIPTORS_POINTER) == buffer + PNACH_DESCRIPTORS_OFFSET

    def randomize(self, rng: random.Random | None = None) -> int:
        """Pick a different skin, including multiplayer skins when the standalone PNACH is loaded."""
        count = len(MODEL_IDS) if self.multiplayer_skins_installed() else len(Skin)
        current = self.equipped
        choice = (rng or random).choice([equip_id for equip_id in range(count) if equip_id != current])
        self._choose_equip_id(choice)
        self.setup()
        return choice

    def planet_ready(self) -> None:
        self.setup()
        self._pending = False

    def __repr__(self) -> str:
        return f"SkinInventory(skin={skin_name(self._equip_id)}, pending={self._pending})"
