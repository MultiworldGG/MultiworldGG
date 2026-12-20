from collections.abc import Callable
from typing import TYPE_CHECKING

from . import address_maps

if TYPE_CHECKING:
    from ..pypine import Pine

MAX_PLAYER_BOLTS = 20_000_000


class PlayerBoltInventory:
    """Spendable bolt count with gain multiplier."""

    def __init__(self, pine: "Pine") -> None:
        self.pine = pine
        self.multiplier: int = 1
        self._prev: int | None = None
        self.on_change: Callable[[int], None] = lambda delta: None

    def get(self) -> int:
        return self.pine.read_int32(address_maps.PLAYER_BOLT_COUNT)

    def set(self, value: int) -> None:
        self.pine.write_int32(address_maps.PLAYER_BOLT_COUNT, max(0, min(value, MAX_PLAYER_BOLTS)))

    def rebaseline(self, value: int | None = None) -> None:
        """Rebaseline apply_boost(); call after writing PLAYER_BOLT_COUNT directly."""
        self._prev = value if value is not None else self.get()

    def apply_boost(self) -> None:
        """Multiply ordinary bolt gains since the last reading."""
        current = self.get()
        if self._prev is None:
            self._prev = current
            return
        diff = current - self._prev
        if diff <= 0:
            self._prev = current
            if diff:
                self.on_change(diff)
            return
        if self.multiplier > 1:
            boosted = min(self._prev + diff * self.multiplier, MAX_PLAYER_BOLTS)
            self.set(boosted)
            diff = boosted - self._prev
            self._prev = boosted
        else:
            self._prev = current
        self.on_change(diff)

    def __repr__(self) -> str:
        return f"PlayerBoltInventory(prev={self._prev}, multiplier={self.multiplier})"
