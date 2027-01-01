# SPDX-License-Identifier: GPL-3.0-only
"""Standalone Tk player-options editor with compact rows and the client's blue accents."""

from pathlib import Path
import re
import tkinter as tk
from tkinter import filedialog, font, messagebox, simpledialog, ttk

import yaml

from Options import Choice, NamedRange, OptionCounter, OptionSet, PlandoItems, Range, Toggle
from ..Options import ExpMultiplier, KH3StatPoolMode
from ..yaml_options import (PlayerOptions, catalog, clamp_range_value, default_value, entry_label, is_random,
                           normalize_value, option_description)
from ..yaml_presets import BUILTIN_PRESETS, PresetStore, load_builtin_preset
from ..yaml_preview import estimate_pool, inactive_settings
from .theme import ACCENT, PRIMARY, Theme
from .widgets import Entry, Switch
from .yaml_tooltips import SharedTooltip, TooltipSurface
from .window import configure_window, suspend_redraw

BG = "#060708"
PANEL = "#0d1114"
FIELD = "#12171a"
TEXT = "#e1e6dc"
MUTED = "#8a938a"
LINE = "#273038"
BLUE = ACCENT
SELECTED = PRIMARY
BUILTIN_PRESET_PROMPT = "Built-in presets…"
SAVED_PRESET_PROMPT = "Saved settings…"


class AutoScrollbar(ttk.Scrollbar):
    """Show a packed scrollbar only when its content reports overflow."""

    def __init__(self, parent, content, *, orient="vertical"):
        self.vertical = orient == "vertical"
        super().__init__(parent, orient=orient, command=content.yview if self.vertical else content.xview)
        self.content = content
        content.configure(**{"yscrollcommand" if self.vertical else "xscrollcommand": self.set})

    def set(self, first, last):
        if float(first) <= 0 and float(last) >= 1:
            if self.winfo_manager():
                self.pack_forget()
        elif not self.winfo_manager():
            self.pack(side="right" if self.vertical else "bottom", fill="y" if self.vertical else "x",
                      before=self.content)
        super().set(first, last)


class PillSelector(ttk.Frame):
    """Native radio buttons with rounded faces and width-bounded wrapping."""

    def __init__(self, parent, choices, variable, command, toggle=None):
        super().__init__(parent, style="Selector.TFrame")
        self.buttons = []
        self.variable = variable
        for value, caption in choices:
            button = ttk.Radiobutton(self, text=caption, value=value, variable=variable,
                                     command=command, style="Pill.TRadiobutton")
            if toggle:
                def toggle_outcome(event, name=value):
                    toggle(name)
                    return "break"

                button.bind("<Shift-ButtonPress-1>", toggle_outcome)
                button.bind("<ButtonPress-3>", toggle_outcome)
                button.bind("<Shift-space>", toggle_outcome)
            self.buttons.append(button)

    def show_selection(self, value):
        multiple = isinstance(value, list) or value == "random"
        self.variable.set("" if multiple else str(value))
        if multiple:
            selected = {str(item) for item in value} if isinstance(value, list) else None
            for button in self.buttons:
                active = selected is None or str(button.cget("value")) in selected
                button.state(["selected" if active else "!selected"])

    def fit(self, width):
        if getattr(self, "fit_width", None) == width:
            return
        self.fit_width = width
        sizes = [(button.winfo_reqwidth(), button.winfo_reqheight()) for button in self.buttons]
        width = max(1, min(width, sum(size[0] for size in sizes) + 6))
        x = y = 3
        row_height = 0
        for button, (button_width, button_height) in zip(self.buttons, sizes):
            button_width = min(button_width, width - 6)
            if x > 3 and x + button_width > width - 3:
                x = 3
                y += row_height + 2
                row_height = 0
            button.place(x=x, y=y, width=button_width, height=button_height)
            x += button_width
            row_height = max(row_height, button_height)
        self.configure(width=width, height=y + row_height + 3)


def choice_labels(option):
    if issubclass(option, KH3StatPoolMode):
        return [(name, option.get_option_name(value)) for value, name in option.name_lookup.items()]
    if issubclass(option, ExpMultiplier):
        return [(name, option.get_option_name(value).replace("x", "×"))
                for value, name in option.name_lookup.items()]
    return [(name, "On" if name == "true" else "Off" if name == "false" else name.replace("_", " ").title())
            for name in option.name_lookup.values()]


def range_bounds(option, value):
    if isinstance(value, list):
        # AP's random-range syntax cannot encode negative endpoints. An
        # equal-weight list represents every integer in such an interval.
        if (all(type(item) is int and option.range_start <= item <= option.range_end for item in value)
                and value and value == list(range(value[0], value[-1] + 1))):
            return value[0], value[-1]
        return None
    if value in ("random", "random-low", "random-middle", "random-high"):
        return option.range_start, option.range_end
    if isinstance(value, str) and (bounds := re.fullmatch(r"random-range-(\d+)-(\d+)", value)):
        return tuple(map(int, bounds.groups()))
    return None


class RangeFields(ttk.Frame):
    """An inclusive interval with each spinbox bounded by its neighbor."""

    def __init__(self, parent, option, value, command):
        super().__init__(parent, style="Card.TFrame")
        self.option = option
        self.command = command
        self.fields = []
        for index, label in enumerate(("Min", "Max")):
            ttk.Label(self, text=label, style="CardMuted.TLabel").pack(side="left", padx=(6, 3))

            def commit(event=None, index=index):
                self.commit(index)

            field = ttk.Spinbox(self, width=5, wrap=False, command=commit)
            field.pack(side="left")
            field.bind("<FocusOut>", commit)
            field.bind("<Return>", commit)
            self.fields.append(field)
        self.bias = ttk.Label(self, style="CardMuted.TLabel")
        self.sync(value)

    def sync(self, value):
        self.bounds = range_bounds(self.option, value)
        minimum, maximum = self.bounds
        self.fields[0].configure(from_=self.option.range_start, to=maximum)
        self.fields[1].configure(from_=minimum, to=self.option.range_end)
        for field, number in zip(self.fields, self.bounds):
            if field.get() != str(number):
                field.set(number)
        if value in ("random-low", "random-middle", "random-high"):
            self.bias.configure(text=f"({value[7:]})")
            self.bias.pack(side="left", padx=(4, 0))
        else:
            self.bias.pack_forget()

    def commit(self, index):
        field = self.fields[index]
        previous = self.bounds[index]
        try:
            number = int(field.get())
        except ValueError:
            number = previous
        lower = self.option.range_start if index == 0 else self.bounds[0]
        upper = self.bounds[1] if index == 0 else self.option.range_end
        number = max(lower, min(upper, number))
        if field.get() != str(number):
            field.set(number)
        if number == previous:
            return
        minimum, maximum = self.bounds
        if index == 0:
            minimum = number
            self.fields[1].configure(from_=minimum)
        else:
            maximum = number
            self.fields[0].configure(to=maximum)
        self.bounds = minimum, maximum
        self.bias.pack_forget()
        # Archipelago represents intervals with negative endpoints as choice lists.
        value = list(range(minimum, maximum + 1)) if minimum < 0 else f"random-range-{minimum}-{maximum}"
        self.command(value)


class YamlCreator:
    def __init__(self, preset_directory=None):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("Kingdom Hearts III · YAML Creator")
        self.root.geometry("1180x850")
        self.root.minsize(960, 680)
        self.font_size = 12
        self.theme = Theme(self.root, font_size=self.font_size)
        self.font_specs = {"normal": (0, "normal"), "bold": (0, "bold"),
                           "small": (-1, "normal"), "small_bold": (-1, "bold"),
                           "heading": (7, "bold"), "mono": (0, "normal")}
        self.fonts = {name: font.Font(root=self.root, family="Consolas" if name == "mono" else self.theme.family,
                                      size=self.font_size + offset, weight=weight)
                      for name, (offset, weight) in self.font_specs.items()}
        configure_window(self.root)
        self._style()
        self.row_icons = {name: self.theme.icon(name) for name in ("reset", "help")}
        self.tooltip_surface = TooltipSurface(self.root)
        self.model = PlayerOptions()
        self.review = None
        self.presets = PresetStore(preset_directory)
        self.saved_player_name = self.presets.load_player_name()
        self.model.name = self.saved_player_name
        self.active_preset = None
        self.current_group = next(iter(self.model.groups))
        self.pending_name_save = None
        self.pending_search = None
        self.pending_estimate = None
        self.inactive = {}
        self.editors = {}
        self.rows = {}
        self.visible_frames = ()
        self.showing_groups = False
        self.dirty_rows = set()
        self.rendering = False
        self.updating_controls = False
        self.name = tk.StringVar(self.root, value=self.model.name)
        self.search = tk.StringVar(self.root)
        self.changed_only = tk.BooleanVar(self.root)
        self.status = tk.StringVar(self.root)
        self.zoom_text = tk.StringVar(self.root, value=f"Zoom {self.font_size} pt")
        self.preset_name = tk.StringVar(self.root, value=SAVED_PRESET_PROMPT)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._build()
        self._refresh_presets()
        self.root.update_idletasks()
        self.name.trace_add("write", self._name_changed)
        self.search.trace_add("write", self._schedule_search)
        self.show_group(self.current_group)
        self._settings_changed()
        self.root.bind("<Control-s>", lambda _: self.save_preset())
        self.root.bind("<Control-Shift-S>", lambda _: self.export_file())
        self.root.bind("<Control-o>", lambda _: self.import_file())
        self.root.bind("<Control-f>", lambda _: self.search_entry.focus_set())
        self.root.bind("<MouseWheel>", self._wheel)
        self.root.bind("<Button-4>", self._wheel)
        self.root.bind("<Button-5>", self._wheel)
        self.root.deiconify()

    def _style(self):
        self.root.configure(background=BG)
        style = self.theme.style
        style.configure(".", font=self.fonts["normal"])
        self.root.option_add("*Text.font", self.fonts["normal"])
        self.root.option_add("*TCombobox*Listbox.font", self.fonts["normal"])
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Eyebrow.TLabel", foreground=BLUE, font=self.fonts["small_bold"])
        style.configure("Section.TLabel", foreground=TEXT, font=self.fonts["heading"])
        style.configure("Card.TFrame", background=PANEL)
        style.configure("Card.TLabel", background=PANEL, foreground=TEXT)
        style.configure("CardTitle.TLabel", background=PANEL, foreground=TEXT,
                        font=self.fonts["bold"])
        style.configure("CardMuted.TLabel", background=PANEL, foreground=MUTED)
        style.configure("TEntry", fieldbackground=FIELD, bordercolor=LINE, foreground=TEXT)
        style.configure("TCombobox", fieldbackground=FIELD, background=FIELD, foreground=TEXT,
                        arrowcolor=BLUE, bordercolor=LINE, padding=6)
        style.map("TCombobox", fieldbackground=[("readonly", FIELD)],
                  foreground=[("readonly", TEXT)], selectbackground=[("readonly", FIELD)],
                  selectforeground=[("readonly", TEXT)], background=[("active", SELECTED)])
        self.root.option_add("*TCombobox*Listbox.background", FIELD)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", SELECTED)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        track = self.theme._pill(FIELD, LINE, radius=12)
        style.element_create("Yaml.Selector.border", "image", track, border=12, padding=0,
                             width=24, height=24, sticky="nsew")
        style.layout("Selector.TFrame", [("Yaml.Selector.border", {"sticky": "nsew"})])
        normal = self.theme._pill(FIELD, FIELD, radius=10)
        selected = self.theme._pill(SELECTED, BLUE, radius=10)
        hover = self.theme._pill(SELECTED, SELECTED, radius=10)
        style.element_create("Yaml.Pill.border", "image", normal, ("selected", selected),
                             ("active", hover), border=10, padding=0, width=20, height=20, sticky="nsew")
        style.layout("Pill.TRadiobutton", [("Yaml.Pill.border", {"sticky": "nsew", "children": [
            ("Radiobutton.padding", {"sticky": "nsew", "children": [
                ("Radiobutton.focus", {"sticky": "nsew", "children": [
                    ("Radiobutton.label", {"sticky": "nsew"})]})]})]})])
        style.configure("Pill.TRadiobutton", background=PANEL, foreground=TEXT,
                        font=self.fonts["small_bold"], padding=(9, 3), anchor="center")
        style.map("Pill.TRadiobutton", foreground=[("selected", "#ffffff"), ("!selected", "#eef2f7")],
                  background=[("active", PANEL), ("!active", PANEL)])
        style.configure("TCheckbutton", background=BG, foreground=TEXT)
        style.map("TCheckbutton", background=[("active", BG)])
        style.configure("Card.TCheckbutton", background=PANEL, padding=(0, 2))
        style.map("Card.TCheckbutton", background=[("active", PANEL), ("!active", PANEL)])
        style.configure("Card.Switch.TCheckbutton", background=PANEL, padding=(0, 2))
        style.map("Card.Switch.TCheckbutton", background=[("active", PANEL), ("!active", PANEL)])
        style.configure("TSpinbox", fieldbackground=FIELD, foreground=TEXT, padding=4, arrowcolor=BLUE)
        self.category_font = self.fonts["normal"]
        style.configure("Category.Treeview", background=BG, fieldbackground=BG, foreground="#cbd5df",
                        font=self.category_font, rowheight=self.category_font.metrics("linespace") + 12,
                        borderwidth=0, relief="flat", bordercolor=BG, lightcolor=BG, darkcolor=BG)
        style.map("Category.Treeview", background=[("selected", SELECTED), ("!selected", BG)],
                  foreground=[("selected", "#ffffff"), ("!selected", "#cbd5df")])
        style.layout("Category.Treeview.Item", [("Treeitem.padding", {"sticky": "nsew", "children": [
            ("Treeitem.text", {"sticky": "w"})]})])
        style.configure("Category.Treeview.Item", padding=(10, 0))

    def button(self, parent, text, command, *, primary=False):
        return tk.Button(parent, text=text, command=command, relief="flat", borderwidth=0,
                         background=PRIMARY if primary else FIELD,
                         foreground=TEXT, activebackground=SELECTED,
                         activeforeground=TEXT, padx=16, pady=10, cursor="hand2",
                         font=self.fonts["bold" if primary else "normal"])

    def icon_button(self, parent, name, command):
        return tk.Button(parent, image=self.row_icons[name],
                         text="Reset to default" if name == "reset" else "Help", command=command,
                         relief="flat", borderwidth=0, highlightthickness=0, background=FIELD,
                         activebackground=SELECTED, padx=4, pady=0, cursor="hand2", takefocus=True)

    def tooltip(self, widget, text):
        return SharedTooltip(widget, text, self.tooltip_surface)

    def _build(self):
        actions = ttk.Frame(self.root, padding=(26, 16, 26, 18))
        self.actions = actions
        actions.pack(fill="x")
        player_name = Entry(actions, textvariable=self.name, placeholder="Player name", width=22)
        player_name.placeholder_label.configure(background=FIELD)
        player_name.pack(side="left")
        self.button(actions, "Start Generation", self.start_generation, primary=True).pack(side="right", padx=(8, 0))
        self.button(actions, "Export YAML", self.export_file).pack(side="right")
        self.button(actions, "Preview", self.preview).pack(side="right", padx=8)
        self.button(actions, "Import YAML", self.import_file).pack(side="right")
        self.button(actions, "Reset", self.reset).pack(side="right", padx=8)
        self._build_estimate()
        body = ttk.Frame(self.root, padding=(26, 0, 26, 0))
        body.pack(fill="both", expand=True)
        sidebar = ttk.Frame(body, width=235)
        sidebar.pack(side="left", fill="y", padx=(0, 22))
        self.builtin_preset_picker = ttk.Combobox(sidebar, values=tuple(BUILTIN_PRESETS), state="readonly", width=26)
        self.builtin_preset_picker.set(BUILTIN_PRESET_PROMPT)
        self.builtin_preset_picker.pack(fill="x", pady=(0, 6))
        self.builtin_preset_picker.bind("<<ComboboxSelected>>", self.apply_builtin_preset)
        descriptions = "\n\n".join(f"{name} — {description}" for name, (description, _) in BUILTIN_PRESETS.items())
        self.builtin_preset_picker.tooltip = self.tooltip(self.builtin_preset_picker, descriptions)
        self.preset_picker = ttk.Combobox(sidebar, textvariable=self.preset_name, state="readonly", width=26)
        self.preset_picker.pack(fill="x")
        self.preset_picker.bind("<<ComboboxSelected>>", self.load_preset)
        self.preset_picker.tooltip = self.tooltip(self.preset_picker, "Load saved settings. Your player name stays the same.")
        preset_actions = ttk.Frame(sidebar)
        preset_actions.pack(fill="x", pady=(6, 14))
        save = self.button(preset_actions, "Save", self.save_preset)
        save_as = self.button(preset_actions, "Save as…", lambda: self.save_preset(as_new=True))
        self.delete_preset_button = self.button(preset_actions, "Delete", self.delete_preset)
        self.delete_preset_button.configure(state="disabled", disabledforeground=MUTED)
        for index, button in enumerate((save, save_as, self.delete_preset_button)):
            button.configure(padx=9, pady=7)
            button.pack(side="left", fill="x", expand=True, padx=(6 if index else 0, 0))
        self.search_entry = Entry(sidebar, textvariable=self.search, placeholder="Search ...", width=26)
        self.search_entry.placeholder_label.configure(background=FIELD)
        self.search_entry.pack(fill="x")
        self.search_entry.tooltip = self.tooltip(self.search_entry, "Search every category by name or description (Ctrl+F).")
        ttk.Checkbutton(sidebar, text="Changed settings only", variable=self.changed_only,
                        command=self.render).pack(anchor="w", pady=(8, 12))
        navigation = ttk.Frame(sidebar)
        navigation.pack(fill="both", expand=True)
        self.nav = ttk.Treeview(navigation, show="tree", selectmode="browse", style="Category.Treeview", height=1)
        self.nav_scroll = AutoScrollbar(navigation, self.nav)
        self.nav.pack(side="left", fill="both", expand=True)
        category_width = max(self.category_font.measure(self.group_label(group)) for group in self.model.groups) + 24
        self.nav.column("#0", width=category_width, minwidth=category_width, stretch=True)
        for group in self.model.groups:
            self.nav.insert("", "end", iid=group, text=self.group_label(group))
        self.nav.bind("<<TreeviewSelect>>", self._select_group)
        main = ttk.Frame(body)
        main.pack(side="left", fill="both", expand=True)
        self.heading = ttk.Label(main, style="Section.TLabel")
        self.heading.pack(anchor="w")
        self.summary = ttk.Label(main, style="Muted.TLabel")
        self.summary.pack(anchor="w", pady=(4, 14))
        viewport = ttk.Frame(main)
        viewport.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(viewport, background=BG, highlightthickness=0)
        self.settings_scroll = AutoScrollbar(viewport, self.canvas)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.cards = ttk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window(0, 0, window=self.cards, anchor="nw")
        self.cards.bind("<Configure>", self._sync_scrollregion)
        self.canvas.bind("<Configure>", self._resize)
        footer = ttk.Frame(self.root, padding=(26, 12))
        footer.pack(fill="x")
        self.zoom_out = self.button(footer, "−", lambda: self.change_zoom(-1))
        self.zoom_out.configure(padx=8, pady=3)
        self.zoom_out.pack(side="left")
        ttk.Label(footer, textvariable=self.zoom_text, style="Muted.TLabel").pack(side="left", padx=8)
        self.zoom_in = self.button(footer, "+", lambda: self.change_zoom(1))
        self.zoom_in.configure(padx=8, pady=3)
        self.zoom_in.pack(side="left")
        ttk.Label(footer, textvariable=self.status, style="Muted.TLabel").pack(side="left", padx=(18, 0))
        self.empty_label = ttk.Label(self.cards, text="No matching settings.", style="Muted.TLabel")

    def _build_estimate(self):
        strip = ttk.Frame(self.root, style="Card.TFrame", padding=(8, 6))
        strip.pack(fill="x", padx=26, pady=(0, 12))
        self.estimate_labels = {}
        titles = ("Est. checks", "Fixed", "Shuffled", "Progression", "Useful", "Filler", "Traps")
        for column, title in enumerate(titles):
            strip.columnconfigure(column, weight=1, uniform="pool")
            caption = ttk.Label(strip, text=title, style="CardMuted.TLabel", font=self.fonts["small"])
            caption.grid(row=0, column=column)
            value = ttk.Label(strip, text="…", style="CardTitle.TLabel", foreground=BLUE if column in (0, 2) else TEXT)
            value.grid(row=1, column=column)
            self.estimate_labels[title] = value
            if title == "Fixed":
                self.fixed_widgets = (caption, value)
            for widget in (caption, value):
                widget.tooltip = self.tooltip(widget, "Estimating this player's checks and item pool…")
                if title == "Fixed":
                    widget.configure(cursor="hand2")
                    widget.bind("<Button-1>", lambda _: self._manage_placements())
        self.estimate_strip = strip

    def _settings_changed(self):
        inactive = inactive_settings(self.model.values)
        for key in self.inactive.keys() | inactive.keys():
            if key not in self.rows or inactive.get(key) == self.inactive.get(key):
                continue
            label = self.rows[key]["label"]
            title = self.model.types[key].display_name
            if key in inactive:
                label.configure(text=f"{title}\n{inactive[key]}", style="CardMuted.TLabel")
            else:
                label.configure(text=title, style="CardTitle.TLabel")
        self.inactive = inactive
        if self.pending_estimate is not None:
            self.root.after_cancel(self.pending_estimate)
        self.pending_estimate = self.root.after(180, self._update_estimate)

    def _update_estimate(self):
        self.pending_estimate = None
        try:
            pool = estimate_pool(self.model.values)
        except Exception as exc:
            # Partial numbers and incompatible settings must not block editing.
            text = ["—"] * len(self.estimate_labels)
            note = f"Estimate unavailable. {exc}"
        else:
            text = [f"{pool.checks:,}" + (" *" if pool.sampled else ""),
                    f"{pool.checks - pool.shuffled:,}", f"{pool.shuffled:,}"]
            for count in (pool.progression, pool.useful, pool.filler, pool.traps):
                text.append(f"{count:,} · {count / max(1, pool.shuffled):.1%}")
            note = (f"{pool.checks - pool.shuffled - pool.planned} built-in rewards and {pool.planned} planned rewards. "
                    "Percentages use only this player's shuffled items before multiworld placement. "
                    "Junk rewards stay local and are excluded from the AP check total.")
            if pool.sampled:
                note += "\n* One sample of random settings or music chest placements. Your seed may differ."
        for label, value in zip(self.estimate_labels.values(), text):
            label.configure(text=value)
        for widget in self.estimate_strip.winfo_children():
            widget.tooltip.text = note + ("\nClick to manage placements." if widget in self.fixed_widgets else "")

    def _manage_placements(self):
        from .yaml_plando import PlandoDialog
        PlandoDialog(self)

    def change_zoom(self, step):
        size = max(8, min(20, self.font_size + step))
        if size == self.font_size:
            return
        self.font_size = size
        self.rendering = True
        for name, (offset, _) in self.font_specs.items():
            self.fonts[name].configure(size=size + offset)
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            font.nametofont(name, root=self.root).configure(size=size)
        self.theme.style.configure("Category.Treeview", rowheight=self.category_font.metrics("linespace") + 12)
        category_width = max(self.category_font.measure(self.group_label(group)) for group in self.model.groups) + 24
        self.nav.column("#0", width=category_width, minwidth=category_width)
        for row in self.rows.values():
            row["frame"].grid_rowconfigure(0, minsize=0)
            if row["selector"] is not None:
                row["selector"].fit_width = None
        self.tooltip_surface.invalidate()
        self.zoom_text.set(f"Zoom {size} pt")
        self.zoom_out.configure(state="disabled" if size == 8 else "normal")
        self.zoom_in.configure(state="disabled" if size == 20 else "normal")
        self.root.update_idletasks()
        self.root.minsize(max(960, self.actions.winfo_reqwidth()), 680)
        self.render(reset_scroll=False)

    @staticmethod
    def group_label(group):
        return group.removeprefix("KH3 ").replace("Enemy and Party Pools", "Enemies & party")

    def _resize(self, event):
        self.canvas.itemconfigure(self.canvas_window, width=event.width)
        if not self.rendering:
            self._fit_rows(event.width)
            self._sync_scrollregion()

    def _sync_scrollregion(self, *_):
        if not self.rendering:
            content_height = self.cards.winfo_reqheight()
            viewport_height = self.canvas.winfo_height()
            self.canvas.configure(scrollregion=(0, 0, self.canvas.winfo_width(),
                                               max(content_height, viewport_height)))
            if content_height <= viewport_height:
                self.canvas.yview_moveto(0)

    def _fit_rows(self, width):
        for selector in getattr(self, "pill_selectors", []):
            selector.fit(max(160, width - 370))
        # Controls must have their final requested widths before labels wrap.
        self.cards.update_idletasks()
        for label, controls in getattr(self, "row_labels", []):
            wrap_width = max(140, width - controls.winfo_reqwidth() - 60)
            if getattr(label, "wrap_width", None) != wrap_width:
                label.configure(wraplength=wrap_width)
                label.wrap_width = wrap_width

    def _wheel(self, event):
        if event.widget.winfo_toplevel() != self.root or isinstance(event.widget, (tk.Listbox, ttk.Treeview, ttk.Spinbox, ttk.Combobox)):
            return
        if self.cards.winfo_reqheight() <= self.canvas.winfo_height():
            return "break"
        steps = (-1 if getattr(event, "num", 0) == 4 else
                 1 if getattr(event, "num", 0) == 5 else -int(event.delta / 120))
        first, last = self.canvas.yview()
        if (steps < 0 and first <= 0) or (steps > 0 and last >= 1):
            return "break"
        self.canvas.yview_scroll(steps, "units")
        return "break"

    def _name_changed(self, *_):
        self.model.name = self.name.get()
        if self.pending_name_save is not None:
            self.root.after_cancel(self.pending_name_save)
            self.pending_name_save = None
        if self.model.name != self.saved_player_name:
            self.pending_name_save = self.root.after(350, self._save_player_name)

    def _save_player_name(self):
        self.pending_name_save = None
        name = self.name.get()
        try:
            self.presets.save_player_name(name)
        except (OSError, UnicodeError) as exc:
            self.status.set(f"Could not save player name: {exc}")
        else:
            self.saved_player_name = name

    def _schedule_search(self, *_):
        if self.pending_search is not None:
            self.root.after_cancel(self.pending_search)
        self.pending_search = self.root.after(120, self.render)

    def _select_group(self, _):
        selection = self.nav.selection()
        if selection and (selection[0] != self.current_group or self.search.get()):
            self.show_group(selection[0])

    def show_group(self, group):
        self.current_group = group
        self.search.set("")
        if self.nav.selection() != (group,):
            self.nav.selection_set(group)
        self.nav.focus(group)
        self.nav.see(group)
        self.render()

    def render(self, *, reset_scroll=True):
        with suspend_redraw(self.canvas) as batched:
            try:
                self._render(reset_scroll=reset_scroll, batched=batched)
            finally:
                self.rendering = False

    def _render(self, *, reset_scroll, batched):
        if self.pending_search is not None:
            self.root.after_cancel(self.pending_search)
            self.pending_search = None
        self.rendering = True
        first_layout = not self.rows
        # Build each option once, then retain it across navigation and searches.
        # Model replacements update existing controls. Rebuild only when the
        # control type changes, e.g. a fixed value becomes weighted or random.
        for group, options in self.model.groups.items():
            for key, option in options.items():
                if key not in self.rows or key in self.dirty_rows:
                    if key in self.rows and self._sync_row(key, option):
                        continue
                    self.editors.pop(key, None)
                    self.rows[key] = self._card(key, option, group, row=self.rows.get(key))
        self.dirty_rows.clear()
        if first_layout:
            # Warm every row while the top-level window is still hidden, so
            # a broad first search also has no first-use layout cost.
            self.row_labels = [(row["label"], row["controls"]) for row in self.rows.values()]
            self.pill_selectors = [row["selector"] for row in self.rows.values() if row["selector"] is not None]
            self._fit_rows(self.canvas.winfo_width())
        query = self.search.get().strip().casefold()
        all_groups = bool(query or self.changed_only.get())
        groups = self.model.groups if all_groups else {self.current_group: self.model.groups[self.current_group]}
        visible = []
        for group, options in groups.items():
            for key, option in options.items():
                if query and query not in self.rows[key]["search_text"]:
                    continue
                if self.changed_only.get() and self.model.values[key] == default_value(option):
                    continue
                row = self.rows[key]
                visible.append(row)
        visible_frames = tuple(row["frame"] for row in visible)
        layout_changed = visible_frames != self.visible_frames or all_groups != self.showing_groups
        if layout_changed:
            if not batched:
                self.canvas.itemconfigure(self.canvas_window, state="hidden")
            for frame in self.visible_frames:
                if frame.winfo_exists():
                    frame.pack_forget()
            self.empty_label.pack_forget()
            for row in visible:
                row["frame"].pack(fill="x", pady=(0, 4))
                if all_groups:
                    row["group"].pack(anchor="w")
                else:
                    row["group"].pack_forget()
            self.visible_frames = visible_frames
            self.showing_groups = all_groups
        self.row_labels = [(row["label"], row["controls"]) for row in visible]
        self.pill_selectors = [row["selector"] for row in visible if row["selector"] is not None]
        self.canvas.itemconfigure(self.canvas_window, width=self.canvas.winfo_width())
        self._fit_rows(self.canvas.winfo_width())
        self.heading.configure(text="Search results" if query else "Changed settings" if self.changed_only.get()
                               else self.group_label(self.current_group))
        self.summary.configure(text=f"{len(visible)} settings")
        if not visible:
            self.empty_label.pack(anchor="w", pady=20)
        self.cards.update_idletasks()
        self.rendering = False
        self._sync_scrollregion()
        if reset_scroll:
            self.canvas.yview_moveto(0)
        if layout_changed and not batched:
            self.canvas.itemconfigure(self.canvas_window, state="normal")

    def _set(self, key, value):
        if self.updating_controls:
            return
        try:
            value = normalize_value(self.model.types[key], value)
        except Exception:
            pass  # Keep partially typed numbers visible; validate again on export.
        self.model.values[key] = value
        self.dirty_rows.add(key)
        self._settings_changed()
        self.status.set("")

    @staticmethod
    def _control_kind(option, value):
        if option is PlandoItems:
            return "plando"
        if issubclass(option, (OptionSet, OptionCounter)):
            return "picker"
        if isinstance(value, list) and issubclass(option, (Choice, Range, Toggle)) and option.supports_weighting:
            if issubclass(option, Choice) and len(set(value)) == len(value) and all(
                    str(item) in option.name_lookup.values() for item in value):
                return "choice"
            if issubclass(option, Range) and range_bounds(option, value) is not None:
                return "random"
            return "outcomes"
        if issubclass(option, Range) and is_random(value) and range_bounds(option, value) is not None:
            return "random"
        if issubclass(option, Choice) and not isinstance(value, dict) and (option.supports_weighting or value != "random"):
            return "choice"
        if issubclass(option, (Toggle, Choice)) and value == "random":
            return "random"
        if isinstance(value, dict):
            return "weighted"
        return "value"

    def _sync_row(self, key, option):
        """Apply a new model value without recreating the row or firing edits."""
        row = self.rows[key]
        value = self.model.values[key]
        if row["kind"] != self._control_kind(option, value):
            return False
        self.updating_controls = True
        try:
            if row["kind"] == "plando":
                self._show_placements(row, value)
            elif row["kind"] == "picker":
                caption = f"{len(value)} selected…"
                if row["picker"].cget("text") != caption:
                    row["picker"].configure(text=caption)
                row["picker"].tooltip.text = ", ".join(entry_label(option, name) for name in value) if value else "Choose entries"
            elif row["kind"] == "choice":
                row["selector"].show_selection(value)
                row["random"].set(isinstance(value, list) or value == "random")
            elif row["kind"] == "value":
                variable = self.editors[key]
                desired = bool(value) if issubclass(option, Toggle) else str(value)
                if variable.get() != desired:
                    variable.set(desired)
                if row["switch"] is not None:
                    caption = "  On" if value else "  Off"
                    if row["switch"].cget("text") != caption:
                        row["switch"].configure(text=caption)
            elif row["range_fields"] is not None:
                row["range_fields"].sync(value)
        finally:
            self.updating_controls = False
        return True

    def _card(self, key, option, group, *, row=None):
        if row is not None:
            # Keep the option's established height when a shorter random or
            # weighted label replaces its spinner, switch or wrapped pills.
            height = max(row["controls"].winfo_reqheight(), row["label"].master.winfo_reqheight(),
                         row["frame"].grid_rowconfigure(0)["minsize"])
            row["frame"].grid_rowconfigure(0, minsize=height)
            for child in row["editor"].winfo_children():
                child.destroy()
            return self._populate_editor(key, option, row)
        card = ttk.Frame(self.cards, style="Card.TFrame", padding=(12, 7))
        card.columnconfigure(0, weight=1)
        title = ttk.Frame(card, style="Card.TFrame")
        title.grid(row=0, column=0, sticky="w", padx=(0, 14))
        label = ttk.Label(title, text=option.display_name, style="CardTitle.TLabel", wraplength=240)
        label.pack(anchor="w")
        description = option_description(option)
        if issubclass(option, Choice) and option.supports_weighting:
            description += "\n\nShift-click or right-click choices to add or remove outcomes. Each highlighted choice has an equal chance."
        label.tooltip = self.tooltip(label, description + "\n\nDefault: " + self._default_label(option))
        group_label = ttk.Label(title, text=self.group_label(group), style="CardMuted.TLabel")
        controls = ttk.Frame(card, style="Card.TFrame")
        controls.grid(row=0, column=1, sticky="e")
        reset = self.icon_button(controls, "reset", lambda: self.reset_option(key))
        reset.pack(side="right", padx=(10, 0))
        reset.tooltip = self.tooltip(reset, "Reset to default: " + self._default_label(option))
        help_button = self.icon_button(controls, "help", lambda: messagebox.showinfo(option.display_name, description, parent=self.root))
        help_button.pack(side="right", padx=(8, 0))
        help_button.tooltip = self.tooltip(help_button, description)
        random = None
        random_button = None
        if issubclass(option, (Toggle, Choice, Range)):
            random = tk.BooleanVar(self.root)
            random_button = ttk.Checkbutton(controls, text="Random", variable=random, style="Card.TCheckbutton",
                                            command=lambda: self._randomize(key, random.get()))
            random_button.pack(side="right", padx=(14, 0))
        editor = ttk.Frame(controls, style="Card.TFrame")
        editor.pack(side="left")
        row = {"frame": card, "label": label, "controls": controls, "group": group_label,
               "editor": editor, "reset": reset, "help": help_button, "random": random,
               "random_button": random_button,
               "search_text": f"{key} {option.display_name} {description} {group}".casefold()}
        return self._populate_editor(key, option, row)

    def _populate_editor(self, key, option, row):
        controls = row["editor"]
        selector = picker = switch = range_fields = None
        value = self.model.values[key]
        kind = self._control_kind(option, value)
        if row["random"] is not None:
            row["random"].set(kind in ("random", "outcomes") or
                              kind == "choice" and (isinstance(value, list) or value == "random"))
        if kind == "plando":
            picker = self.button(controls, "Manage placements…", self._manage_placements, primary=True)
            picker.pack(side="left")
            row["placements"] = ttk.Label(row["frame"], style="CardMuted.TLabel", justify="left")
            row["placements"].grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 2))
            row["placements"].bind("<Configure>", lambda event: event.widget.configure(
                wraplength=max(160, event.width - 4)))
            self._show_placements(row, value)
        elif issubclass(option, (OptionSet, OptionCounter)):
            count = len(value)
            picker = self.button(controls, f"{count} selected…", lambda: self.pick_entries(key))
            picker.configure(pady=3, padx=10)
            picker.pack(side="left")
            picker.tooltip = self.tooltip(picker, ", ".join(entry_label(option, name) for name in value) if count else "Choose entries")
        elif kind == "choice":
            variable = tk.StringVar(self.root)
            self.editors[key] = variable
            selector = PillSelector(controls, choice_labels(option), variable,
                                    lambda: self._choose(key, variable.get()),
                                    (lambda name: self._choose(key, name, extend=True)) if option.supports_weighting else None)
            selector.show_selection(value)
            selector.pack(side="left")
        elif kind == "random" and issubclass(option, Range) and option.supports_weighting:
            range_fields = RangeFields(controls, option, value, lambda bounds: self._set(key, bounds))
            range_fields.pack(side="left")
        elif kind == "random":
            ttk.Label(controls, text="Randomized", style="CardMuted.TLabel").pack(side="left")
        elif kind in ("weighted", "outcomes"):
            caption = "Edit weighted choices" if kind == "weighted" else "Edit outcomes"
            self.button(controls, caption, lambda: self.edit_weights(key)).pack(side="left")
        else:
            variable = tk.StringVar(self.root, value=str(value).lower() if isinstance(value, bool) else str(value))
            self.editors[key] = variable
            if issubclass(option, Toggle):
                enabled = tk.BooleanVar(self.root, value=bool(value))
                self.editors[key] = enabled
                switch = Switch(controls, text="On" if enabled.get() else "Off", variable=enabled)
                switch.configure(style="Card.Switch.TCheckbutton")

                def toggle():
                    self._set(key, enabled.get())
                    switch.configure(text="  On" if enabled.get() else "  Off")

                switch.configure(command=toggle)
                switch.pack(side="left")
            elif issubclass(option, Range):
                spin = ttk.Spinbox(controls, from_=option.range_start, to=option.range_end, textvariable=variable, width=6)
                spin.pack(side="left")
                variable.trace_add("write", lambda *_, k=key, v=variable: self._set(k, v.get()))
                spin.bind("<FocusOut>", lambda _, k=key: self._commit_range(k))
                spin.bind("<Return>", lambda _, k=key: self._commit_range(k))
                spin.tooltip = self.tooltip(spin, f"Range: {option.range_start} – {option.range_end}")
                if issubclass(option, NamedRange) and key != "battle_level_offset":
                    for name, number in option.special_range_names.items():
                        preset = self.button(controls, name.replace("_", " ").title(), lambda n=number, v=variable: v.set(str(n)))
                        preset.configure(pady=3, padx=6)
                        preset.pack(side="left", padx=4)
            else:
                ttk.Entry(controls, textvariable=variable, width=35).pack(side="left")
                variable.trace_add("write", lambda *_, k=key, v=variable: self._set(k, v.get()))
        row.update(selector=selector, kind=kind, picker=picker, switch=switch, range_fields=range_fields)
        return row

    @staticmethod
    def _show_placements(row, entries):
        lines = [f"{entry['location']}  →  {entry['item']}" + ("" if entry["from_pool"] else "  (extra)")
                 for entry in entries]
        row["placements"].configure(text="\n".join(lines) or
                                    "Choose rewards for checks in your world or review built-in fixed rewards.")

    def _choose(self, key, name, *, extend=False):
        value = name
        if extend:
            names = self.model.types[key].name_lookup.values()
            current = self.model.values[key]
            if current == "random":
                selected = set(names)
            elif isinstance(current, list):
                selected = {str(item) for item in current}
            else:
                selected = {str(current)}
            selected.symmetric_difference_update([name])
            if not selected:
                return
            outcomes = [item for item in names if item in selected]
            value = outcomes[0] if len(outcomes) == 1 else outcomes
        self._set(key, value)
        self._refresh_option(key)

    @staticmethod
    def _default_label(option):
        value = default_value(option)
        if value in ([], {}):
            return "None selected"
        if isinstance(value, bool):
            return "On" if value else "Off"
        if issubclass(option, ExpMultiplier):
            return option.get_option_name(option.default).replace("x", "×")
        return str(value).replace("_", " ")

    def _randomize(self, key, enabled):
        self._set(key, "random" if enabled else default_value(self.model.types[key]))
        self._refresh_option(key)

    def _commit_range(self, key):
        fields = self.rows[key]["range_fields"]
        if fields is not None:
            fields.commit(0)
            fields.commit(1)
            return
        value = clamp_range_value(self.model.types[key], self.model.values[key])
        if value != self.model.values[key]:
            self._set(key, value)
        variable = self.editors.get(key)
        if variable is not None and type(value) is int and variable.get() != str(value):
            variable.set(str(value))

    def _commit_ranges(self):
        for key, option in self.model.types.items():
            if issubclass(option, Range):
                self._commit_range(key)

    def reset_option(self, key):
        self._set(key, default_value(self.model.types[key]))
        self._refresh_option(key)

    def _refresh_option(self, key):
        if self.changed_only.get():
            self.render(reset_scroll=False)
            return
        row = self.rows[key]
        option = self.model.types[key]
        if not self._sync_row(key, option):
            self.editors.pop(key, None)
            self._card(key, option, "", row=row)
        self.dirty_rows.discard(key)
        self.pill_selectors = [candidate["selector"] for candidate in self.rows.values()
                               if candidate["frame"] in self.visible_frames and candidate["selector"] is not None]
        if row["selector"] is not None:
            row["selector"].fit(max(160, self.canvas.winfo_width() - 370))
        self.cards.update_idletasks()
        wrap_width = max(140, self.canvas.winfo_width() - row["controls"].winfo_reqwidth() - 60)
        if getattr(row["label"], "wrap_width", None) != wrap_width:
            row["label"].configure(wraplength=wrap_width)
            row["label"].wrap_width = wrap_width

    def pick_entries(self, key):
        option = self.model.types[key]
        counter = issubclass(option, OptionCounter)
        selected = dict(self.model.values[key]) if counter else {name: 1 for name in self.model.values[key]}
        dialog = tk.Toplevel(self.root)
        dialog.title(option.display_name)
        dialog.geometry("760x620")
        dialog.transient(self.root)
        dialog.grab_set()
        body = ttk.Frame(dialog, padding=20)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text=option.display_name, style="Section.TLabel").pack(anchor="w")
        query = tk.StringVar(dialog)
        ttk.Entry(body, textvariable=query).pack(fill="x", pady=(0, 8))
        lists = ttk.Frame(body)
        lists.pack(fill="both", expand=True)
        category = tk.StringVar(dialog, value="All")
        song_catalog = getattr(option, "song_catalog", None)
        entry_categories = {}
        if song_catalog:
            entry_categories.update((song["key"], "Songs") for song in song_catalog["songs"])
            entry_categories.update((group["key"], group["kind"].title()) for group in song_catalog["groups"])
        boxes = []
        for heading in ("Available", "Selected"):
            column = ttk.Frame(lists)
            column.pack(side="left", fill="both", expand=True, padx=(0, 8))
            header = ttk.Frame(column)
            header.pack(fill="x", pady=6)
            ttk.Label(header, text=heading, style="Eyebrow.TLabel").pack(side="left")
            if heading == "Available" and song_catalog:
                ttk.Combobox(header, textvariable=category, state="readonly", width=10,
                             values=("All", "Songs", "Source", "Theme", "World")).pack(side="right")
            box = tk.Listbox(column, selectmode="extended", exportselection=False, background=FIELD,
                             foreground=TEXT, selectbackground=SELECTED, selectforeground=BLUE,
                             highlightthickness=0, borderwidth=0, width=28, font=self.fonts["small"])
            AutoScrollbar(column, box)
            box.pack(fill="both", expand=True)
            boxes.append(box)
        available, chosen = boxes
        entries = catalog(option)
        visible = []
        chosen_names = []
        error = tk.StringVar(dialog)

        def refresh_available(*_):
            visible[:] = [name for name in entries
                          if (category.get() == "All" or entry_categories.get(name) == category.get())
                          and query.get().casefold() in entry_label(option, name).casefold()]
            available.delete(0, "end")
            for name in visible:
                available.insert("end", entry_label(option, name))

        def refresh_chosen():
            top = chosen.index("@0,0")
            # A selection edit can change the index of the first visible entry.
            anchor = next((name for name in chosen_names[top:] if name in selected), None) if top > 0 else None
            chosen_names[:] = sorted(selected, key=lambda name: entry_label(option, name).casefold())
            chosen.delete(0, "end")
            for name in chosen_names:
                label = entry_label(option, name)
                chosen.insert("end", f"{selected[name]} × {label}" if counter else label)
            if top > 0:
                chosen.yview(chosen_names.index(anchor) if anchor is not None else top)

        def add(indices):
            try:
                number = max(1, min(999, int(amount.get()))) if counter else 1
                if counter:
                    amount.set(str(number))
            except ValueError:
                error.set("Enter a whole number from 1 to 999.")
                return
            error.set("")
            for index in indices:
                selected[visible[index]] = number
            available.selection_clear(0, "end")
            refresh_chosen()

        def remove(indices):
            for index in indices:
                selected.pop(chosen_names[index], None)
            available.selection_clear(0, "end")
            refresh_chosen()

        def activate_entry(event, action):
            box = event.widget
            index = box.nearest(event.y)
            bounds = box.bbox(index)
            if bounds is not None:
                _, top, _, height = bounds
                if top <= event.y < top + height:
                    action((index,))
            return "break"

        def apply():
            try:
                value = normalize_value(option, selected if counter else sorted(selected))
            except Exception as exc:
                error.set(str(exc))
                return
            self._set(key, value)
            dialog.destroy()
            self.render(reset_scroll=False)

        ttk.Label(body, textvariable=error, foreground="#ffb1bb", wraplength=680).pack(fill="x", pady=(8, 0))
        row = ttk.Frame(body)
        row.pack(fill="x", pady=(12, 0))
        amount = tk.StringVar(dialog, value="1")
        if counter:
            ttk.Label(row, text="Count").pack(side="left", padx=(0, 5))
            ttk.Spinbox(row, from_=1, to=999, textvariable=amount, width=5).pack(side="left", padx=(0, 8))
        self.button(row, "Add / set count" if counter else "Add",
                    lambda: add(available.curselection())).pack(side="left")
        self.button(row, "Remove", lambda: remove(chosen.curselection())).pack(side="left", padx=6)
        self.button(row, "Apply", apply, primary=True).pack(side="right")
        self.button(row, "Cancel", dialog.destroy).pack(side="right", padx=6)
        if key.endswith(("_blacklist", "_whitelist")):
            available.configure(activestyle="none")
            chosen.configure(activestyle="none")
            available.bind("<Double-Button-1>", lambda event: activate_entry(event, add))
            chosen.bind("<Double-Button-1>", lambda event: activate_entry(event, remove))
        query.trace_add("write", refresh_available)
        category.trace_add("write", refresh_available)
        refresh_available()
        refresh_chosen()

    def edit_weights(self, key):
        dialog = tk.Toplevel(self.root)
        dialog.title(self.model.types[key].display_name)
        dialog.transient(self.root)
        dialog.grab_set()
        text = tk.Text(dialog, width=60, height=16, background=FIELD, foreground=TEXT)
        text.pack(padx=20, pady=20)
        text.insert("1.0", yaml.safe_dump(self.model.values[key], sort_keys=False))
        error = tk.StringVar(dialog)
        ttk.Label(dialog, textvariable=error, foreground="#ffb1bb", wraplength=560).pack(fill="x", padx=20, pady=(0, 10))

        def apply():
            try:
                value = normalize_value(self.model.types[key], yaml.safe_load(text.get("1.0", "end")))
            except Exception as exc:
                error.set(str(exc))
                return
            self._set(key, value)
            dialog.destroy()
            self.render()
        self.button(dialog, "Apply", apply, primary=True).pack(pady=(0, 20))

    def _export_text(self):
        self._commit_ranges()
        try:
            return self.model.export_text()
        except Exception as exc:
            self._show_review(self.model.draft_text(), exc)
            return None

    def _show_review(self, content, error=None):
        from .yaml_review import YamlReview
        if self.review is not None:
            self.review.close()
        self.review = YamlReview(self, content, error)

    def preview(self):
        content = self._export_text()
        if content is None:
            return
        self._show_review(content)

    def export_file(self):
        content = self._export_text()
        if content is None:
            return
        filename = re.sub(r'[^\w .-]', "_", self.model.name).strip(" .") or "Player"
        path = filedialog.asksaveasfilename(parent=self.root, title="Export KH3 player YAML",
                                          initialfile=f"{filename}.yaml", defaultextension=".yaml",
                                          filetypes=[("YAML", "*.yaml *.yml")])
        if not path:
            return
        try:
            Path(path).write_text(content, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Could not save YAML", str(exc), parent=self.root)
            return
        self.status.set(f"Saved {Path(path).name}")

    def start_generation(self):
        content = self._export_text()
        if content is not None:
            from .yaml_generation import GenerationDialog
            GenerationDialog(self, content, self.model.name.strip() or "Player")

    def _refresh_presets(self):
        try:
            self.preset_picker.configure(values=self.presets.names())
        except OSError as exc:
            self.status.set(f"Could not list saved settings: {exc}")

    def _select_saved_preset(self, name):
        self.active_preset = name
        self.preset_name.set(name or SAVED_PRESET_PROMPT)
        self.delete_preset_button.configure(state="normal" if name else "disabled")

    def apply_builtin_preset(self, _=None):
        name = self.builtin_preset_picker.get()
        self.builtin_preset_picker.set(BUILTIN_PRESET_PROMPT)
        candidate = load_builtin_preset(name)
        candidate.name = self.name.get()
        self._select_saved_preset(None)
        self._replace_model(candidate)
        self.status.set(f"Loaded the {name} preset.")

    def save_preset(self, *, as_new=False):
        self._commit_ranges()
        try:
            self.model.validated_values()
        except Exception as exc:
            self._show_review(self.model.draft_text(), exc)
            return
        name = None if as_new else self.active_preset
        if name is None:
            name = simpledialog.askstring("Save settings", "Preset name", parent=self.root)
        if name is None:
            return
        try:
            if as_new or self.active_preset is None:
                if name.strip().casefold() in {item.casefold() for item in self.presets.names()}:
                    raise ValueError("That preset already exists. Select it and use Save to update it, or choose another name.")
            saved_name = self.presets.save(name, self.model)
        except Exception as exc:
            messagebox.showerror("Could not save settings", str(exc), parent=self.root)
            return
        self._select_saved_preset(saved_name)
        self._refresh_presets()
        self.status.set(f"Saved {saved_name}")

    def load_preset(self, _=None):
        name = self.preset_name.get()
        try:
            candidate = self.presets.load(name)
        except Exception as exc:
            self.preset_name.set(self.active_preset or SAVED_PRESET_PROMPT)
            try:
                content = self.presets._path(name).read_text(encoding="utf-8-sig")
            except (OSError, ValueError):
                self.status.set(f"Could not load settings: {exc}")
                return
            self._show_review(content, exc)
            return
        candidate.name = self.name.get()
        self._select_saved_preset(name)
        self._replace_model(candidate)
        self.status.set(f"Loaded {name}")

    def delete_preset(self):
        name = self.active_preset
        if name is None:
            return
        try:
            self.presets.delete(name)
        except Exception as exc:
            messagebox.showerror("Could not delete settings", str(exc), parent=self.root)
            return
        self._select_saved_preset(None)
        self._refresh_presets()
        self.status.set(f"Deleted {name}")

    def _replace_model(self, candidate):
        self.model = candidate
        self.dirty_rows.update(self.rows)
        self.name.set(candidate.name)
        self.render()
        self._settings_changed()

    def import_file(self):
        path = filedialog.askopenfilename(parent=self.root, title="Import KH3 player YAML",
                                         filetypes=[("YAML", "*.yaml *.yml")])
        if not path:
            return
        try:
            content = Path(path).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            self.status.set(f"Could not read YAML: {exc}")
            return
        try:
            candidate = PlayerOptions.from_text(content)
        except Exception as exc:
            self._show_review(content, exc)
            return
        self._select_saved_preset(None)
        self._replace_model(candidate)
        self.status.set(f"Loaded {Path(path).name}")

    def reset(self):
        self._select_saved_preset(None)
        self.model = PlayerOptions()
        self.model.name = ""
        self.dirty_rows.update(self.rows)
        self.name.set(self.model.name)
        self.changed_only.set(False)
        self.show_group(next(iter(self.model.groups)))
        self._settings_changed()
        self.status.set("Restored default settings.")

    def close(self):
        if self.pending_estimate is not None:
            self.root.after_cancel(self.pending_estimate)
        if self.pending_name_save is not None:
            self.root.after_cancel(self.pending_name_save)
        if self.name.get() != self.saved_player_name:
            self._save_player_name()
        if self.pending_search is not None:
            self.root.after_cancel(self.pending_search)
        self.root.destroy()


def launch(*args):
    app = YamlCreator()
    app.root.mainloop()
