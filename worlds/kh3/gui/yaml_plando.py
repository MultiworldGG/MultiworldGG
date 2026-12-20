# SPDX-License-Identifier: GPL-3.0-only
"""Exact local reward placements for the YAML Creator."""

from collections import Counter
import tkinter as tk
from tkinter import ttk

from ..yaml_options import normalize_placements
from ..yaml_preview import estimate_pool, preview_world
from .window import configure_window
from .yaml_creator import AutoScrollbar, BLUE, FIELD, SELECTED, TEXT


class SearchList(ttk.Frame):
    def __init__(self, parent, title, app):
        super().__init__(parent)
        ttk.Label(self, text=title, style="Eyebrow.TLabel").pack(anchor="w")
        self.query = tk.StringVar(self)
        self.search = ttk.Entry(self, textvariable=self.query)
        self.search.pack(fill="x", pady=(4, 6))
        self.box = tk.Listbox(self, activestyle="none", exportselection=False, background=FIELD, foreground=TEXT,
                              selectbackground=SELECTED, selectforeground=BLUE, highlightthickness=0,
                              borderwidth=0, width=25, height=8, font=app.fonts["small"])
        AutoScrollbar(self, self.box)
        AutoScrollbar(self, self.box, orient="horizontal")
        self.box.pack(fill="both", expand=True)
        self.query.trace_add("write", lambda *_: self.refresh(self.selected()))
        self.entries = {}
        self.visible = []

    def refresh(self, selected=None):
        words = self.query.get().casefold().split()
        self.visible = [key for key, label in self.entries.items() if all(w in label.casefold() for w in words)]
        self.box.delete(0, "end")
        if self.visible:
            self.box.insert("end", *(self.entries[key] for key in self.visible))
        if selected in self.visible:
            index = self.visible.index(selected)
            self.box.selection_set(index)
            self.box.see(index)

    def selected(self):
        selection = self.box.curselection()
        return self.visible[selection[0]] if selection else None


class PlandoDialog:
    def __init__(self, app):
        self.app = app
        app._commit_ranges()
        self.entries = list(app.model.values["plando_items"])
        self.editing = None
        self.fixed = {}
        self.available = []
        self.counts = Counter()
        window = self.window = tk.Toplevel(app.root)
        window.title("Plando · Fixed rewards")
        window.transient(app.root)
        configure_window(window)
        window.geometry("980x740")
        window.minsize(760, 600)
        body = ttk.Frame(window, padding=18)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="Plando", style="Section.TLabel").pack(anchor="w")
        ttk.Label(body, text="Choose a check and its reward in your own world. Hosts must enable item plando.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 10))
        lists = ttk.Frame(body)
        lists.pack(fill="both", expand=True)
        lists.columnconfigure(0, weight=3)
        lists.columnconfigure(1, weight=2)
        lists.rowconfigure(0, weight=1)
        self.locations = SearchList(lists, "Search checks", app)
        self.items = SearchList(lists, "Search items · copies left", app)
        self.locations.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.items.grid(row=0, column=1, sticky="nsew")
        actions = ttk.Frame(body)
        actions.pack(fill="x", pady=8)
        self.extra = tk.BooleanVar(window)
        ttk.Checkbutton(actions, text="Add an extra copy", variable=self.extra).pack(side="left")
        self.add = app.button(actions, "Add placement", self.place, primary=True)
        self.add.pack(side="right")
        self.cancel_edit = app.button(actions, "Cancel edit", self.reset_editor)
        self.cancel_edit.pack(side="right", padx=8)
        table_frame = ttk.Frame(body)
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(table_frame, columns=("location", "item", "source"), show="headings",
                                  height=6, selectmode="browse")
        for key, title, width in (("location", "Check", 430), ("item", "Reward", 230), ("source", "Source", 105)):
            self.table.heading(key, text=title, anchor="w")
            self.table.column(key, width=width, minwidth=80)
        self.table.tag_configure("fixed", foreground="#909ba6")
        AutoScrollbar(table_frame, self.table)
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", lambda _: self.update_actions())
        self.table.bind("<Double-1>", lambda _: self.edit())
        self.status = tk.StringVar(window)
        ttk.Label(body, textvariable=self.status, wraplength=710, style="Muted.TLabel").pack(anchor="w", pady=8)
        footer = ttk.Frame(body)
        footer.pack(fill="x")
        self.edit_button = app.button(footer, "Edit", self.edit)
        self.edit_button.pack(side="left")
        self.remove_button = app.button(footer, "Remove", self.remove)
        self.remove_button.pack(side="left", padx=8)
        self.apply_button = app.button(footer, "Apply", self.apply, primary=True)
        self.apply_button.pack(side="right")
        app.button(footer, "Cancel", window.destroy).pack(side="right", padx=8)
        self.note = "Built-in rewards are read-only. Each extra copy can leave another item unplaced."
        try:
            world, sampled = preview_world(app.model.values)
            for loc in world.multiworld.get_locations(1):
                if loc.address is None:
                    continue
                if loc.item:
                    self.fixed[loc.name] = loc.item.name
                elif loc.name not in world.location_name_groups:
                    self.available.append(loc.name)
            self.available.sort(key=str.casefold)
            self.counts.update(item.name for item in world.multiworld.itempool
                               if item.name not in world.item_name_groups and
                               item.name not in world.options.non_local_items.value)
            if sampled:
                self.note += " Random settings show one sample and may roll differently."
        except Exception as exc:
            self.note = f"Cannot preview these settings. {exc}"
        self.refresh_table()
        window.bind("<Escape>", lambda _: window.destroy())
        window.grab_set()
        self.locations.search.focus_set()

    def refresh_table(self):
        self.table.delete(*self.table.get_children())
        for index, entry in enumerate(self.entries):
            self.table.insert("", "end", iid=str(index), values=(
                entry["location"], entry["item"], "Pool" if entry["from_pool"] else "Extra copy"))
        for name, item in sorted(self.fixed.items()):
            self.table.insert("", "end", values=(name, item, "Built-in"), tags=("fixed",))
        self.reset_editor()
        self.update_actions()

    def selected(self):
        selection = self.table.selection()
        if selection and selection[0].isdigit():
            return int(selection[0])
        return None

    def update_actions(self):
        state = "normal" if self.selected() is not None else "disabled"
        self.edit_button.configure(state=state)
        self.remove_button.configure(state=state)

    def reset_editor(self, index=None):
        self.editing = index
        entry = self.entries[index] if index is not None else {}
        self.extra.set(not entry.get("from_pool", True))
        self.add.configure(text="Update placement" if entry else "Add placement")
        self.cancel_edit.configure(state="normal" if entry else "disabled")
        self.apply_button.configure(state="disabled" if entry else "normal")
        self.status.set(self.note)
        used = [row for i, row in enumerate(self.entries) if i != index]
        taken = {row["location"] for row in used}
        remaining = self.counts.copy()
        remaining.subtract(row["item"] for row in used if row["from_pool"])
        self.locations.entries = {name: name for name in self.available if name not in taken}
        self.items.entries = {name: f"{name}  ×{max(0, remaining[name])}" for name in sorted(remaining, key=str.casefold)}
        for field, key in ((self.locations, "location"), (self.items, "item")):
            field.query.set("")
            field.refresh(entry.get(key))

    def edit(self):
        index = self.selected()
        if index is not None:
            self.reset_editor(index)

    def remove(self):
        index = self.selected()
        if index is not None:
            self.entries.pop(index)
            self.refresh_table()

    def validate(self, entries):
        try:
            if entries:
                estimate_pool({**self.app.model.values, "plando_items": normalize_placements(entries)})
        except Exception as exc:
            self.status.set(str(exc))
            return False
        return True

    def place(self):
        item, location = self.items.selected(), self.locations.selected()
        if not item or not location:
            self.status.set("Select a check and an item from the search results.")
            return
        entries = self.entries.copy()
        index = len(entries) if self.editing is None else self.editing
        entries[index:index + 1] = [dict(location=location, item=item, from_pool=not self.extra.get(), force=True)]
        if self.validate(entries):
            self.entries = entries
            self.refresh_table()
            self.table.selection_set(str(index))
            self.table.see(str(index))

    def apply(self):
        if self.validate(self.entries):
            self.app._set("plando_items", self.entries)
            self.app._refresh_option("plando_items")
            self.window.destroy()
