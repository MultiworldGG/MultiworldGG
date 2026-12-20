import time
from collections.abc import Callable
from typing import TYPE_CHECKING

from .states.base_state import BaseState
from .structs.game import QuickSelectStruct

if TYPE_CHECKING:
    from ..pypine import Pine

_ZERO_BYTES = bytes(4 * len(QuickSelectStruct.SLOT_ORDER))

_WRITE_COOLDOWN_S: float = 0.3


class QuickSelectState(BaseState):

    def __init__(self, pine: "Pine") -> None:
        super().__init__()
        self.pine = pine
        self._snapshot: dict[str, int] = dict.fromkeys(QuickSelectStruct.SLOT_ORDER, 0)
        self._polling = False
        self._write_time: float = 0.0
        self.on_save: Callable[[dict[str, int]], None] = lambda _: None
        self.is_ap_owned: Callable[[int], bool] = lambda _weapon_id: True

    def load(self, data: dict[str, int]) -> None:
        """Load a saved quick-select snapshot."""
        for name in QuickSelectStruct.SLOT_ORDER:
            if name in data:
                self._snapshot[name] = int(data[name])

    def push_save(self) -> None:
        """Push the snapshot to data storage; pushing every change would echo back as restores."""
        self.on_save(dict(self._snapshot))

    def freeze(self) -> None:
        """Stop updating the snapshot (planet transition or vendor open)."""
        self._polling = False

    def unfreeze(self) -> None:
        """Resume snapshot updates."""
        self._polling = True

    def check(self) -> None:
        """Re-read the wheel into the snapshot, except during the cooldown after our own write."""
        if not self._polling:
            return
        if time.monotonic() - self._write_time < _WRITE_COOLDOWN_S:
            return
        self.sync()
        if self._filter_unowned_slots():
            self.apply()

    def sync(self) -> None:
        raw = self.pine.read_bytes(QuickSelectStruct.BASE_ADDRESS, QuickSelectStruct.size())
        instance = QuickSelectStruct.from_bytes(raw)
        for name in QuickSelectStruct.SLOT_ORDER:
            self._snapshot[name] = getattr(instance, name)

    def _filter_unowned_slots(self) -> bool:
        """Clear slots holding items AP doesn't own; True if anything changed."""
        changed = False
        for name in QuickSelectStruct.SLOT_ORDER:
            weapon_id = self._snapshot[name]
            if weapon_id != 0 and not self.is_ap_owned(weapon_id):
                self._snapshot[name] = 0
                changed = True
        return changed

    def zero(self) -> None:
        """Zero all slots in memory and resume polling, keeping the snapshot for restore()."""
        self._write_time = time.monotonic()
        self.pine.write_bytes(QuickSelectStruct.BASE_ADDRESS, _ZERO_BYTES)
        self._polling = True

    def restore(self) -> None:
        """Write the snapshot regardless of polling. Call before unfreeze() so check() sees our values."""
        self._filter_unowned_slots()
        self._write_time = time.monotonic()
        instance = QuickSelectStruct()
        for name in QuickSelectStruct.SLOT_ORDER:
            setattr(instance, name, self._snapshot[name])
        self.pine.write_bytes(QuickSelectStruct.BASE_ADDRESS, bytes(instance))

    def apply(self) -> None:
        """Write the current snapshot back to memory, zeroing any empty slots."""
        if not self._polling:
            return
        self._write_time = time.monotonic()
        instance = QuickSelectStruct()
        for name in QuickSelectStruct.SLOT_ORDER:
            setattr(instance, name, self._snapshot[name])
        self.pine.write_bytes(QuickSelectStruct.BASE_ADDRESS, bytes(instance))
