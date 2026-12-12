"""Monster Sanctuary plugins (.mspl).

A plugin is one ``.mspl`` file that both the apworld and the game mod load.
It is a zip archive (or, while developing, a folder whose name ends in
``.mspl``) with:

    manifest.json   id, name, version, author, description, priority
    data.json       declarative changes, read by both sides (optional)
    world/          a Python package with hooks for generation (optional)
    mod/*.dll       .NET assemblies the game mod loads (optional)

The apworld looks for plugins in a folder named ``msplugins`` next to the
apworld file (for an unpacked world: next to the world's folder). The
``MSPLUGINS_DIR`` environment variable points somewhere else instead.

Plugins are read when the world is imported, so the items, locations and
options they add are part of the world's data package. Each player can turn
plugins off with the ``disabled_plugins`` option. See docs/plugins.md.
"""
from __future__ import annotations

import importlib.abc
import importlib.util
import json
import logging
import os
import re
import sys
import zipfile
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from BaseClasses import ItemClassification

logger = logging.getLogger("Monster Sanctuary")

FOLDER_NAME = "msplugins"
EXTENSION = ".mspl"
API_VERSION = 1
MODULE_ROOT = "_msplugins"

# Generation steps a plugin's world package can hook, with the arguments the
# hook gets after ``world``. "before_<step>" hooks run before the base world
# does its part of that step, plain "<step>" hooks after it.
HOOKS: Dict[str, str] = {
    "generate_early": "",
    "create_regions": "regions: dict[str, Region]",
    "create_items": "pool: list[Item] (edit it in place; it is added to the item pool after the hooks)",
    "set_rules": "",
    "connect_entrances": "",
    "generate_basic": "",
    "pre_fill": "",
    "post_fill": "",
    "fill_slot_data": "slot_data: dict (edit it in place)",
    "generate_output": "output_directory: str",
}

_CLASSIFICATIONS = {
    "filler": ItemClassification.filler,
    "progression": ItemClassification.progression,
    "useful": ItemClassification.useful,
    "trap": ItemClassification.trap,
    "progression_skip_balancing": ItemClassification.progression_skip_balancing,
    "skip_balancing": ItemClassification.skip_balancing,
}

_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_.-]*$")


class PluginError(Exception):
    pass


# --------------------------------------------------------------------------
# Archive access
# --------------------------------------------------------------------------

class PluginArchive:
    """Read-only view of a .mspl zip file or .mspl folder."""

    def __init__(self, path: str):
        self.path = path
        self.is_dir = os.path.isdir(path)
        self._zip = None if self.is_dir else zipfile.ZipFile(path)
        if self.is_dir:
            names = []
            for root, _dirs, files in os.walk(path):
                for name in files:
                    full = os.path.join(root, name)
                    names.append(os.path.relpath(full, path).replace(os.sep, "/"))
            self._names = set(names)
        else:
            self._names = {n for n in self._zip.namelist() if not n.endswith("/")}

    def names(self) -> List[str]:
        return sorted(self._names)

    def has(self, name: str) -> bool:
        return name in self._names

    def has_dir(self, prefix: str) -> bool:
        prefix = prefix.rstrip("/") + "/"
        return any(n.startswith(prefix) for n in self._names)

    def read(self, name: str) -> bytes:
        if name not in self._names:
            raise FileNotFoundError(f"{name} not in {self.path}")
        if self.is_dir:
            with open(os.path.join(self.path, *name.split("/")), "rb") as file:
                return file.read()
        return self._zip.read(name)

    def read_json(self, name: str) -> Any:
        return json.loads(self.read(name).decode("utf-8-sig"))


class _PluginFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Imports ``_msplugins.<plugin>`` (and its submodules) from the plugin's
    ``world/`` folder, so a plugin's package can use relative imports."""

    def __init__(self):
        self.archives: Dict[str, PluginArchive] = {}

    def find_spec(self, fullname, path=None, target=None):
        parts = fullname.split(".")
        if parts[0] != MODULE_ROOT:
            return None
        if len(parts) == 1:
            return importlib.util.spec_from_loader(fullname, self, is_package=True)
        archive = self.archives.get(parts[1])
        if archive is None:
            return None
        base = "/".join(["world"] + parts[2:])
        if archive.has(base + "/__init__.py"):
            spec = importlib.util.spec_from_loader(fullname, self, is_package=True)
            spec.origin = f"{archive.path}/{base}/__init__.py"
            spec.submodule_search_locations = []
            return spec
        if archive.has(base + ".py"):
            spec = importlib.util.spec_from_loader(fullname, self, is_package=False)
            spec.origin = f"{archive.path}/{base}.py"
            return spec
        return None

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        parts = module.__name__.split(".")
        if len(parts) == 1:
            module.__path__ = []
            return
        archive = self.archives[parts[1]]
        base = "/".join(["world"] + parts[2:])
        name = base + "/__init__.py" if archive.has(base + "/__init__.py") else base + ".py"
        code = compile(archive.read(name), f"{archive.path}/{name}", "exec")
        module.__file__ = f"{archive.path}/{name}"
        exec(code, module.__dict__)


_finder = _PluginFinder()


# --------------------------------------------------------------------------
# What plugins add
# --------------------------------------------------------------------------

@dataclass
class PluginItem:
    plugin: str
    id: int
    name: str
    classification: ItemClassification
    count: int = 1
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PluginLocation:
    plugin: str
    id: int
    name: str
    region: str
    logic: Optional[str] = None
    progress_type: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PluginEvent:
    plugin: str
    name: str
    region: str
    item: str
    logic: Optional[str] = None


@dataclass
class Plugin:
    id: str
    name: str
    version: str
    path: str
    author: str = ""
    description: str = ""
    priority: int = 0
    manifest: Dict[str, Any] = field(default_factory=dict)
    data: Dict[str, Any] = field(default_factory=dict)
    archive: Optional[PluginArchive] = None
    module: Any = None
    has_mod: bool = False

    items: List[PluginItem] = field(default_factory=list)
    locations: List[PluginLocation] = field(default_factory=list)
    regions: List[str] = field(default_factory=list)
    connections: List[Tuple[str, str, Optional[str]]] = field(default_factory=list)
    entrance_logic: List[Tuple[str, str, str, str]] = field(default_factory=list)   # from, to, logic, mode
    location_logic: List[Tuple[str, str, str]] = field(default_factory=list)        # location, logic, mode
    disconnects: List[Tuple[str, str]] = field(default_factory=list)
    removed_locations: List[str] = field(default_factory=list)
    removed_items: List[str] = field(default_factory=list)
    item_counts: Dict[str, int] = field(default_factory=dict)
    item_tokens: Dict[str, Tuple[str, int]] = field(default_factory=dict)
    obstacle_tokens: Dict[str, str] = field(default_factory=dict)
    entry_requirements: Dict[str, str] = field(default_factory=dict)
    check_requirements: Dict[str, str] = field(default_factory=dict)
    events: List[PluginEvent] = field(default_factory=list)
    start_items: List[str] = field(default_factory=list)
    slot_data: Dict[str, Any] = field(default_factory=dict)
    options: Dict[str, type] = field(default_factory=dict)
    hooks: Dict[str, List[Callable]] = field(default_factory=dict)

    def summary(self) -> Dict[str, Any]:
        return {"name": self.name, "version": self.version}


class PluginAPI:
    """Handed to a plugin's ``register(api)``. Everything it adds belongs to
    that plugin and only applies to players who have the plugin on.

    Logic strings use the world's tokens: ``"DJ | BW & S"`` (see rules.py) plus
    any tokens plugins add with :meth:`add_item_token` / :meth:`add_obstacle_token`.
    """

    api_version = API_VERSION

    def __init__(self, plugin: Plugin):
        self.plugin = plugin
        self.logger = logging.getLogger(f"Monster Sanctuary plugin {plugin.id}")

    # -- items ------------------------------------------------------------
    def add_item(self, id: int, name: str, classification: str = "filler", count: int = 1, **data) -> None:
        """A new item. ``count`` copies go into the pool (0: none, e.g. for an
        item only placed by a hook). Extra keyword data is kept on the item
        (``groups`` adds it to item groups). The game mod only reads
        data.json, so what the item gives in game (``grant``) belongs there
        or in the plugin's C# code."""
        if classification not in _CLASSIFICATIONS:
            raise PluginError(f"item {name}: unknown classification {classification!r}")
        self.plugin.items.append(PluginItem(self.plugin.id, int(id), name, _CLASSIFICATIONS[classification], int(count), data))

    def set_item_count(self, name: str, count: int) -> None:
        """How many of an existing item go into the pool (0 removes it)."""
        self.plugin.item_counts[name] = int(count)

    def remove_item(self, name: str) -> None:
        self.plugin.removed_items.append(name)

    def add_start_item(self, name: str) -> None:
        """An item every player with this plugin starts with."""
        self.plugin.start_items.append(name)

    # -- locations ---------------------------------------------------------
    def add_location(self, id: int, name: str, region: str, logic: Optional[str] = None,
                     progress_type: Optional[str] = None, **data) -> None:
        """A new location in a region. ``progress_type``: "default",
        "priority" or "excluded". Where the check is in game (``chest``,
        ``gift``, ``pin``) belongs in data.json or the plugin's C# code: the
        game mod does not run Python."""
        self.plugin.locations.append(PluginLocation(self.plugin.id, int(id), name, region, logic, progress_type, data))

    def remove_location(self, name: str) -> None:
        """Takes an existing location out of the seed (the game keeps its vanilla item)."""
        self.plugin.removed_locations.append(name)

    def set_location_logic(self, location: str, logic: str, mode: str = "add") -> None:
        """mode "add": also needs ``logic``; "replace": only needs ``logic``
        (on top of the region being reachable)."""
        _check_mode(mode)
        self.plugin.location_logic.append((location, logic, mode))

    def add_event(self, name: str, region: str, item: str, logic: Optional[str] = None) -> None:
        """A locked event: ``item`` (a progression item with no id) is
        collected once ``region`` is reached and ``logic`` holds."""
        self.plugin.events.append(PluginEvent(self.plugin.id, name, region, item, logic))

    # -- regions -----------------------------------------------------------
    def add_region(self, name: str) -> None:
        self.plugin.regions.append(name)

    def connect(self, source: str, target: str, logic: Optional[str] = None, two_way: bool = False) -> None:
        self.plugin.connections.append((source, target, logic))
        if two_way:
            self.plugin.connections.append((target, source, logic))

    def disconnect(self, source: str, target: str) -> None:
        """Removes the base world's connection from ``source`` to ``target``."""
        self.plugin.disconnects.append((source, target))

    def set_entrance_logic(self, source: str, target: str, logic: str, mode: str = "replace") -> None:
        _check_mode(mode)
        self.plugin.entrance_logic.append((source, target, logic, mode))

    def set_area_requirement(self, area: str, entry: Optional[str] = None, checks: Optional[str] = None) -> None:
        """Area-wide rules (area = room name prefix, e.g. "MagmaChamber").
        ``entry`` goes on every entrance into the area's rooms, ``checks`` on
        every location there. Replaces the base world's rule for that area."""
        if entry is not None:
            self.plugin.entry_requirements[area] = entry
        if checks is not None:
            self.plugin.check_requirements[area] = checks

    # -- logic tokens --------------------------------------------------------
    def add_item_token(self, token: str, item: str, count: int = 1) -> None:
        """Lets logic strings say ``token`` for "has ``count`` × ``item``"."""
        self.plugin.item_tokens[token] = (item, int(count))

    def add_obstacle_token(self, token: str, obstacle: str) -> None:
        """Lets logic strings say ``token`` for "has a monster that clears
        ``obstacle``" (an exploration ability name, see ability_data.py)."""
        self.plugin.obstacle_tokens[token] = obstacle

    # -- options and slot data -------------------------------------------------
    def add_option(self, name: str, option: type) -> None:
        """A player option (an Options.Option subclass). Its value is sent to
        the game in slot data under ``plugin_options[<plugin id>][name]``."""
        self.plugin.options[name] = _home_option(self.plugin.id, name, option)

    def add_slot_data(self, key: str, value: Any) -> None:
        """Static slot data, sent under ``plugin_data[<plugin id>][key]``."""
        self.plugin.slot_data[key] = value

    # -- hooks ---------------------------------------------------------------
    def hook(self, step: str, function: Callable) -> Callable:
        """Calls ``function(world, ...)`` at a generation step (see HOOKS).
        Usable as a decorator: ``@api.on("set_rules")``."""
        base = step[len("before_"):] if step.startswith("before_") else step
        if base not in HOOKS:
            raise PluginError(f"unknown hook {step!r}; known: {', '.join(HOOKS)}")
        self.plugin.hooks.setdefault(step, []).append(function)
        return function

    def on(self, step: str) -> Callable[[Callable], Callable]:
        return lambda function: self.hook(step, function)

    # -- reading the plugin ------------------------------------------------------
    def read_file(self, name: str) -> bytes:
        """A file from inside the .mspl."""
        return self.plugin.archive.read(name)

    def read_json(self, name: str) -> Any:
        return self.plugin.archive.read_json(name)


def _home_option(plugin_id: str, name: str, option: type) -> type:
    """Archipelago only unpickles option classes found in a module whose name
    ends in "options" (WebHost generation pickles them), so every plugin
    option class also lives in this world's options module."""
    from . import options as options_module
    class_name = "Plugin_" + re.sub(r"[^A-Za-z0-9_]", "_", f"{plugin_id}__{name}")
    option.__module__ = options_module.__name__
    option.__qualname__ = class_name
    option.__name__ = class_name
    setattr(options_module, class_name, option)
    return option


def _check_mode(mode: str) -> None:
    if mode not in ("add", "replace"):
        raise PluginError(f"mode must be 'add' or 'replace', not {mode!r}")


# --------------------------------------------------------------------------
# data.json -> the same API
# --------------------------------------------------------------------------

def _option_from_data(plugin_id: str, spec: Dict[str, Any]) -> type:
    from Options import Choice, Range, Toggle, DefaultOnToggle, FreeText

    kind = spec.get("type", "toggle")
    attrs: Dict[str, Any] = {
        "__doc__": spec.get("description", spec.get("display_name", spec["name"])),
        "display_name": spec.get("display_name", spec["name"]),
        "__module__": __name__,
    }
    if kind == "toggle":
        base = DefaultOnToggle if spec.get("default") else Toggle
    elif kind == "range":
        base = Range
        attrs["range_start"] = int(spec["min"])
        attrs["range_end"] = int(spec["max"])
        attrs["default"] = int(spec.get("default", spec["min"]))
    elif kind == "choice":
        base = Choice
        choices = spec["choices"]
        if isinstance(choices, list):
            choices = {name: number for number, name in enumerate(choices)}
        for name, number in choices.items():
            attrs[f"option_{name}"] = int(number)
        default = spec.get("default", next(iter(choices)))
        attrs["default"] = choices[default] if isinstance(default, str) else int(default)
    elif kind == "text":
        base = FreeText
        attrs["default"] = str(spec.get("default", ""))
    else:
        raise PluginError(f"option {spec['name']}: unknown type {kind!r} (toggle, range, choice, text)")
    class_name = "Plugin" + "".join(part.capitalize() for part in re.split(r"[^A-Za-z0-9]", f"{plugin_id}_{spec['name']}") if part)
    return type(class_name, (base,), attrs)


def _apply_data(api: PluginAPI, data: Dict[str, Any]) -> None:
    for item in data.get("items", []):
        extra = {k: v for k, v in item.items() if k not in ("id", "name", "classification", "count")}
        api.add_item(item["id"], item["name"], item.get("classification", "filler"), item.get("count", 1), **extra)
    for name, count in data.get("item_counts", {}).items():
        api.set_item_count(name, count)
    for name in data.get("remove_items", []):
        api.remove_item(name)
    for name in data.get("start_items", []):
        api.add_start_item(name)

    for name in data.get("regions", []):
        api.add_region(name if isinstance(name, str) else name["name"])
    for link in data.get("connections", []):
        api.connect(link["from"], link["to"], link.get("logic"), link.get("two_way", False))
    for link in data.get("disconnect", []):
        api.disconnect(link["from"], link["to"])
    for rule in data.get("entrance_logic", []):
        api.set_entrance_logic(rule["from"], rule["to"], rule["logic"], rule.get("mode", "replace"))

    for location in data.get("locations", []):
        extra = {k: v for k, v in location.items() if k not in ("id", "name", "region", "logic", "progress_type")}
        api.add_location(location["id"], location["name"], location["region"], location.get("logic"),
                         location.get("progress_type"), **extra)
    for name in data.get("remove_locations", []):
        api.remove_location(name)
    for rule in data.get("location_logic", []):
        api.set_location_logic(rule["location"], rule["logic"], rule.get("mode", "add"))
    for event in data.get("events", []):
        api.add_event(event["name"], event["region"], event["item"], event.get("logic"))

    tokens = data.get("tokens", {})
    for token, value in tokens.get("items", {}).items():
        item, count = (value, 1) if isinstance(value, str) else value
        api.add_item_token(token, item, count)
    for token, obstacle in tokens.get("obstacles", {}).items():
        api.add_obstacle_token(token, obstacle)
    for area, rule in data.get("area_requirements", {}).items():
        api.set_area_requirement(area, rule.get("entry"), rule.get("checks"))

    for spec in data.get("options", []):
        api.add_option(spec["name"], _option_from_data(api.plugin.id, spec))
    for key, value in data.get("slot_data", {}).items():
        api.add_slot_data(key, value)


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

LOADED: List[Plugin] = []
ERRORS: List[str] = []
_by_id: Dict[str, Plugin] = {}


def plugin_folder() -> Optional[str]:
    """``msplugins`` next to the apworld (or next to the unpacked world folder)."""
    override = os.environ.get("MSPLUGINS_DIR")
    if override:
        return override
    here = os.path.abspath(os.path.dirname(__file__))
    parts = here.replace("\\", "/").split("/")
    for index in range(len(parts) - 1, -1, -1):
        if parts[index].lower().endswith(".apworld"):
            return os.path.join("/".join(parts[:index]) or "/", FOLDER_NAME)
    return os.path.join(os.path.dirname(here), FOLDER_NAME)


def _read_plugin(path: str) -> Plugin:
    archive = PluginArchive(path)
    if not archive.has("manifest.json"):
        raise PluginError("no manifest.json")
    manifest = archive.read_json("manifest.json")
    plugin_id = str(manifest.get("id", "")).strip().lower()
    if not _ID_PATTERN.match(plugin_id):
        raise PluginError(f"manifest id {plugin_id!r} must be lowercase letters, digits, '_', '-' or '.'")
    api_version = int(manifest.get("api_version", API_VERSION))
    if api_version > API_VERSION:
        raise PluginError(f"needs plugin API {api_version}; this apworld has {API_VERSION}")
    data = archive.read_json("data.json") if archive.has("data.json") else {}
    return Plugin(
        id=plugin_id,
        name=str(manifest.get("name", plugin_id)),
        version=str(manifest.get("version", "0")),
        path=path,
        author=str(manifest.get("author", "")),
        description=str(manifest.get("description", "")),
        priority=int(manifest.get("priority", 0)),
        manifest=manifest,
        data=data,
        archive=archive,
        has_mod=archive.has_dir("mod"),
    )


def _register(plugin: Plugin) -> None:
    api = PluginAPI(plugin)
    _apply_data(api, plugin.data)
    if plugin.archive.has("world/__init__.py"):
        module_key = re.sub(r"[^a-z0-9_]", "_", plugin.id)
        _finder.archives[module_key] = plugin.archive
        if _finder not in sys.meta_path:
            sys.meta_path.insert(0, _finder)
        name = f"{MODULE_ROOT}.{module_key}"
        for loaded in [m for m in sys.modules if m == name or m.startswith(name + ".")]:
            del sys.modules[loaded]
        module = importlib.import_module(name)
        plugin.module = module
        if hasattr(module, "register"):
            module.register(api)
        for step in list(HOOKS) + [f"before_{s}" for s in HOOKS]:
            function = getattr(module, step, None)
            if callable(function):
                api.hook(step, function)


def _check_conflicts(plugin: Plugin, base_items: Dict[str, int], base_locations: Dict[str, int]) -> None:
    item_names = dict(base_items)
    item_ids = {v: k for k, v in base_items.items()}
    location_names = dict(base_locations)
    location_ids = {v: k for k, v in base_locations.items()}
    for other in LOADED:
        for item in other.items:
            item_names[item.name] = item.id
            item_ids[item.id] = item.name
        for location in other.locations:
            location_names[location.name] = location.id
            location_ids[location.id] = location.name
    for item in plugin.items:
        if item.name in item_names or item.id in item_ids:
            raise PluginError(f"item {item.name!r} ({item.id}) clashes with {item_ids.get(item.id, item.name)!r}")
        item_names[item.name] = item.id
        item_ids[item.id] = item.name
    for location in plugin.locations:
        if location.name in location_names or location.id in location_ids:
            raise PluginError(f"location {location.name!r} ({location.id}) clashes with "
                              f"{location_ids.get(location.id, location.name)!r}")
        location_names[location.name] = location.id
        location_ids[location.id] = location.name
    existing_options = set()
    for other in LOADED:
        existing_options |= set(other.options)
    for name in plugin.options:
        if name in existing_options or not name.isidentifier():
            raise PluginError(f"option name {name!r} is taken or not a valid name")


def load_plugins(base_items: Dict[str, int], base_locations: Dict[str, int],
                 folder: Optional[str] = None) -> List[Plugin]:
    """Reads every .mspl in the plugin folder. A broken plugin is skipped
    (and logged) without affecting the others."""
    LOADED.clear()
    ERRORS.clear()
    _by_id.clear()
    folder = folder or plugin_folder()
    if not folder or not os.path.isdir(folder):
        return LOADED

    found = []
    for entry in sorted(os.listdir(folder)):
        if entry.lower().endswith(EXTENSION):
            path = os.path.join(folder, entry)
            try:
                found.append(_read_plugin(path))
            except Exception as error:
                ERRORS.append(f"{entry}: {error}")
                logger.error("Monster Sanctuary plugin %s was not loaded: %s", entry, error)

    found.sort(key=lambda p: (-p.priority, p.id))
    for plugin in found:
        try:
            if plugin.id in _by_id:
                raise PluginError(f"id {plugin.id!r} is already used by {os.path.basename(_by_id[plugin.id].path)}")
            _register(plugin)
            _check_conflicts(plugin, base_items, base_locations)
        except Exception as error:
            ERRORS.append(f"{os.path.basename(plugin.path)}: {error}")
            logger.error("Monster Sanctuary plugin %s was not loaded: %s", os.path.basename(plugin.path), error)
            continue
        LOADED.append(plugin)
        _by_id[plugin.id] = plugin
        logger.info("Monster Sanctuary plugin loaded: %s %s (%s)", plugin.name, plugin.version, plugin.id)
    return LOADED


def get(plugin_id: str) -> Optional[Plugin]:
    return _by_id.get(plugin_id)


# --------------------------------------------------------------------------
# Applying plugins to one player's world
# --------------------------------------------------------------------------

def active(world) -> List[Plugin]:
    return getattr(world, "active_plugins", [])


def choose_active(world) -> None:
    disabled = set(world.options.disabled_plugins.value) if hasattr(world.options, "disabled_plugins") else set()
    world.active_plugins = [p for p in LOADED if p.id not in disabled]
    if world.active_plugins:
        names = ", ".join(f"{p.name} {p.version}" for p in world.active_plugins)
        logger.info("Monster Sanctuary player %s uses plugins: %s", world.player_name, names)


def run_hook(world, step: str, *args) -> None:
    for plugin in active(world):
        for function in plugin.hooks.get(step, []):
            try:
                function(world, *args)
            except Exception as error:
                raise PluginError(f"plugin {plugin.id}: {step} hook failed: {error}") from error


def removed_locations(world) -> set:
    return {name for p in active(world) for name in p.removed_locations}


def item_count(world, name: str, default: int) -> int:
    count = default
    for plugin in active(world):
        if name in plugin.removed_items:
            count = 0
        if name in plugin.item_counts:
            count = plugin.item_counts[name]
    return count


def register_tokens(rule_factory) -> None:
    """Adds every loaded plugin's logic tokens to the rule factory. Tokens
    only mean something once used, so adding all of them is harmless."""
    for plugin in LOADED:
        for token, (item, count) in plugin.item_tokens.items():
            rule_factory.item_table[token] = (item, count)
        for token, obstacle in plugin.obstacle_tokens.items():
            rule_factory.obstacle_table[token] = obstacle
    rule_factory._cache.clear()


def apply_regions(world, regions: dict) -> None:
    """Regions, connections and locations from the world's active plugins.
    Runs after the base world has built its regions and locations."""
    from BaseClasses import LocationProgressType, Region
    from .items import MonsterSanctuaryItem
    from .locations import MonsterSanctuaryLocation
    from .rules import rf

    player = world.player
    for plugin in active(world):
        for name in plugin.regions:
            if name in regions:
                raise PluginError(f"plugin {plugin.id}: region {name} already exists")
            region = Region(name, player, world.multiworld)
            world.multiworld.regions.append(region)
            regions[name] = region

    def need(plugin, name):
        if name not in regions:
            raise PluginError(f"plugin {plugin.id}: no region named {name!r}")
        return regions[name]

    for plugin in active(world):
        for source, target in plugin.disconnects:
            region = need(plugin, source)
            for exit_ in [e for e in region.exits if e.connected_region and e.connected_region.name == target]:
                region.exits.remove(exit_)
                exit_.connected_region.entrances.remove(exit_)
        for source, target, logic in plugin.connections:
            need(plugin, source), need(plugin, target)
            rf.connect(regions, source, target, player, logic)

    excluded_areas = world.excluded_areas()
    for plugin in active(world):
        for location_def in plugin.locations:
            region = need(plugin, location_def.region)
            if location_def.region.split("_", 1)[0] in excluded_areas:
                continue
            location = MonsterSanctuaryLocation(player, location_def.name, location_def.id, region)
            if location_def.progress_type:
                location.progress_type = LocationProgressType[location_def.progress_type.upper()]
            region.locations.append(location)
            world.location_count += 1
        for event_def in plugin.events:
            region = need(plugin, event_def.region)
            event = MonsterSanctuaryLocation(player, event_def.name, None, region)
            event.place_locked_item(MonsterSanctuaryItem(event_def.item, ItemClassification.progression, None, player))
            region.locations.append(event)


def apply_rules(world) -> None:
    """Location, event and entrance logic from the world's active plugins."""
    from .logic_export import note_add, note_set
    from .rules import rf

    player = world.player
    multiworld = world.multiworld
    existing = {location.name for location in multiworld.get_locations(player)}

    def location_rule(plugin, name, logic, mode):
        if name not in existing:
            return  # e.g. in an area this player left out
        location = multiworld.get_location(name, player)
        rule = rf.build_rule(logic, player)
        (note_set if mode == "replace" else note_add)(location, rule, logic)

    for plugin in active(world):
        for location_def in plugin.locations:
            if location_def.logic:
                location_rule(plugin, location_def.name, location_def.logic, "add")
        for event_def in plugin.events:
            if event_def.logic:
                location_rule(plugin, event_def.name, event_def.logic, "add")
        for name, logic, mode in plugin.location_logic:
            location_rule(plugin, name, logic, mode)
        for source, target, logic, mode in plugin.entrance_logic:
            region = multiworld.get_region(source, player)
            exits = [e for e in region.exits if e.connected_region and e.connected_region.name == target]
            if not exits:
                raise PluginError(f"plugin {plugin.id}: no connection from {source} to {target}")
            rule = rf.build_rule(logic, player)
            for exit_ in exits:
                (note_set if mode == "replace" else note_add)(exit_, rule, logic)


def area_requirements(world, entry: Dict[str, str], checks: Dict[str, str]) -> Tuple[Dict[str, str], Dict[str, str]]:
    entry, checks = dict(entry), dict(checks)
    for plugin in active(world):
        entry.update(plugin.entry_requirements)
        checks.update(plugin.check_requirements)
    return entry, checks


def slot_data(world, data: Dict[str, Any]) -> None:
    plugins = {}
    options = {}
    extra = {}
    for plugin in active(world):
        plugins[plugin.id] = plugin.summary()
        values = {}
        for name in plugin.options:
            value = getattr(world.options, name).value
            values[name] = sorted(value) if isinstance(value, (set, frozenset)) else value
        if values:
            options[plugin.id] = values
        if plugin.slot_data:
            extra[plugin.id] = plugin.slot_data
    data["plugins"] = plugins
    data["plugin_options"] = options
    data["plugin_data"] = extra
