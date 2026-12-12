"""KH3 debug view; gameplay and file policy remain in client services."""

from tkinter import ttk

from .view import View
from .widgets import Tooltip


class DebugView(View):
    def __init__(self, app, frame):
        super().__init__(app, frame)
        self.slots = ttk.Frame(self._status_row("Saves"))
        self.slots.pack(side="left")
        self.highest_ap_index = ttk.Label(self._status_row("Highest AP Index"), text="-")
        self.highest_ap_index.pack(side="left", fill="x", expand=True)
        self.item_counts = ttk.Label(self._status_row("Received / Pending / Applied"), text="-")
        self.item_counts.pack(side="left", fill="x")
        self.counts_tooltip = Tooltip(self.item_counts,
            "Left to right: Received / Pending / Applied.\n"
            "Received: items received from Archipelago.\n"
            "Pending: items waiting to be applied in KH3.\n"
            "Applied: items recorded as applied by KH3.")
        self.slot_signature = None

    def _status_row(self, title):
        row = self.row()
        ttk.Label(row, text=title, width=30).pack(side="left", pady=4)
        return row

    async def refresh(self):
        snapshot = self.ctx._get_status_snapshot_service().build_snapshot()
        self.highest_ap_index.configure(text=snapshot.highest_ap_index)
        self.item_counts.configure(text=snapshot.item_counts)
        signature = tuple((s.text, s.is_current, s.is_last_loaded, s.tooltip) for s in snapshot.replay_slots)
        if signature != self.slot_signature:
            self.slot_signature = signature
            for child in self.slots.winfo_children():
                child.destroy()
            for text, current, loaded, tooltip in signature:
                style = " ".join(s for s, active in (("bold", current), ("italic", loaded)) if active) or "normal"
                label = ttk.Label(self.slots, text=text, font=(self.app.theme.family, 12, style))
                label.pack(side="left", padx=6)
                label.tooltip = Tooltip(label, tooltip)

