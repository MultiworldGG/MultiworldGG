"""Status-sidecar loading and GUI snapshot composition for the KH3 client."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .presentation import (
    ClientStatusSnapshot,
    describe_highest_ap_index,
    display_pending_item_count,
)
from .replay_slot_presentation import ReplaySlotSelectionInput, build_replay_slot_summaries

PayloadReader = Callable[[str], Any]
LatestSaveLoadReader = Callable[[], Any]


class ClientStatusSnapshotService:
    """Read item counts and save-slot state for the Debug tab."""

    def __init__(
        self,
        *,
        protocol_payload_reader: PayloadReader,
        sidecar_payload_reader: PayloadReader,
        latest_save_load_reader: LatestSaveLoadReader,
        current_save_slot_file: str,
        display_save_slot_file: str,
    ) -> None:
        self.protocol_payload_reader = protocol_payload_reader
        self.sidecar_payload_reader = sidecar_payload_reader
        self.latest_save_load_reader = latest_save_load_reader
        self.current_save_slot_file = current_save_slot_file
        self.display_save_slot_file = display_save_slot_file

    def build_snapshot(self) -> ClientStatusSnapshot:
        delivery = self.protocol_payload_reader("item_delivery.json")
        summary = delivery.get("native_delivery_summary") if isinstance(delivery, dict) else None
        sidecar = self.sidecar_payload_reader
        slots = ReplaySlotSelectionInput(
            native_save_receipts=sidecar("runtime_save_receipts.json"),
            runtime_current_save_slot=sidecar(self.current_save_slot_file),
            runtime_display_save_slot=sidecar(self.display_save_slot_file),
            last_runtime_save_load_event=self.latest_save_load_reader(),
        )
        return ClientStatusSnapshot(
            replay_slots=build_replay_slot_summaries(slots),
            received_items=str(summary["received_count"]) if isinstance(summary, dict) else "-",
            highest_ap_index=describe_highest_ap_index(delivery),
            pending_items=display_pending_item_count(delivery),
            applied_items=str(summary["applied_count"]) if isinstance(summary, dict) else "-",
        )
