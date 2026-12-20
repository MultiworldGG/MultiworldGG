from typing import TYPE_CHECKING

from .structs.game import ChallengeModeStruct

if TYPE_CHECKING:
    from ..pypine import Pine


class ChallengeModeSlot:
    """Pine-backed accessor for ChallengeModeStruct's tier byte."""

    def __init__(self, field: str) -> None:
        self.field = field

    @property
    def address(self) -> int:
        # The game region is detected after this descriptor is constructed.
        return ChallengeModeStruct.address_of(self.field)

    def __get__(self, instance, owner) -> int | None:
        if instance is None:
            return None
        return instance.pine.read_int8(self.address)

    def __set__(self, instance, value: int) -> None:
        if instance is None:
            return
        instance.pine.write_int8(self.address, value)


class ChallengeModeState:
    """The game's Challenge Mode (NG+) tier byte."""

    tier = ChallengeModeSlot("tier")

    def __init__(self, pine: "Pine") -> None:
        self.pine = pine
        self._tier: int = 0

    def choose(self, value: int) -> None:
        """Store the tier without touching memory; setup() writes it once the game is connected."""
        self._tier = value

    def set_by_option(self, value: int) -> None:
        self.choose(value)
        self.tier = value

    def setup(self) -> None:
        """Rewrite the tier on every planet load in case a transition resets it."""
        self.tier = self._tier

    def __repr__(self) -> str:
        return f"ChallengeModeState(tier={self._tier})"
