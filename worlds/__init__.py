import importlib
import importlib.abc
import importlib.machinery
import logging
import os
import sys
import zipimport
import time
import dataclasses
import json
from pathlib import Path
from types import ModuleType
from typing import List, Sequence, Dict
from zipfile import ZipFile, BadZipFile
import threading

from NetUtils import DataPackage
from Utils import local_path, user_path, Version, version_tuple, core_version_tuple, tuplize_version, messagebox

local_folder = os.path.dirname(__file__)
user_folder = user_path("worlds") if user_path() != local_path() else user_path("custom_worlds")
try:
    os.makedirs(user_folder, exist_ok=True)
except OSError:  # can't access/write?
    user_folder = None

__all__ = [
    "network_data_package",
    "network_data_package_single_game",
    "AutoWorldRegister",
    "world_sources",
    "local_folder",
    "user_folder",
    "failed_world_loads",
    "ensure_worlds_loaded",
    "rebuild_world_caches",
]


failed_world_loads: dict[str, str] = {}

logger = logging.getLogger("Worlds")
logger.propagate = False
logger.setLevel(logging.INFO)

@dataclasses.dataclass(order=True)
class WorldSource:
    path: str  # typically relative path from this module
    is_zip: bool = False
    relative: bool = True  # relative to regular world import folder
    time_taken: float = -1.0
    version: Version = Version(0, 0, 0)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.path}, is_zip={self.is_zip}, relative={self.relative})"

    @property
    def resolved_path(self) -> str:
        if self.relative:
            return os.path.join(local_folder, self.path)
        return self.path

    def load(self) -> bool:
        try:
            start = time.perf_counter()
            importlib.import_module(f".{self.name}", "worlds")
            self.time_taken = time.perf_counter()-start
            return True

        except Exception:
            # A single world failing can still mean enough is working for the user, log and carry on
            import traceback
            import io
            file_like = io.StringIO()
            print(f"Could not load world {self}:", file=file_like)
            traceback.print_exc(file=file_like)
            file_like.seek(0)
            reason = file_like.read()
            logging.exception(reason)
            failed_world_loads[os.path.basename(self.path).rsplit(".", 1)[0]] = reason
            return False

    @property
    def name(self) -> str:
        return Path(self.path).stem

# AP_TEST_WORLDS scopes auto-loading to the named worlds; these are always loaded for the
# suite's fixtures but aren't themselves worlds under test.
_SUITE_FIXTURE_WORLDS = {"generic", "apquest", "debug"}
_test_worlds_env = os.environ.get("AP_TEST_WORLDS") if "pytest" in sys.modules or "unittest" in sys.modules else None
_requested_worlds = {name.strip() for name in _test_worlds_env.split(",") if name.strip()} if _test_worlds_env else None
test_worlds_filter = _requested_worlds | _SUITE_FIXTURE_WORLDS if _requested_worlds else None

# find potential world containers; custom worlds are .apworld-only, local built-ins may be folders
def _scan_world_sources() -> List[WorldSource]:
    scanned_world_sources: List[WorldSource] = []
    for folder in (folder for folder in (user_folder, local_folder) if folder):
        relative = folder == local_folder
        for entry in os.scandir(folder):
            # prevent loading of __pycache__ and allow _* for non-world folders, disable files/folders starting with "."
            if not entry.name.startswith(("_", ".")):
                if test_worlds_filter is not None and Path(entry.name).stem not in test_worlds_filter:
                    continue
                file_name = entry.name if relative else os.path.join(folder, entry.name)
                if entry.is_dir():
                    if not relative:
                        logging.warning(f"excluding {entry.name} from custom world sources because it is not an .apworld file")
                        continue
                    if os.path.isfile(os.path.join(entry.path, '__init__.py')):
                        scanned_world_sources.append(WorldSource(file_name, relative=relative))
                    elif os.path.isfile(os.path.join(entry.path, '__init__.pyc')):
                        scanned_world_sources.append(WorldSource(file_name, relative=relative))
                    else:
                        logging.warning(f"excluding {entry.name} from world sources because it has no __init__.py")
                elif entry.is_file() and entry.name.endswith(".apworld"):
                    scanned_world_sources.append(WorldSource(file_name, is_zip=True, relative=relative))
    scanned_world_sources.sort()
    return scanned_world_sources

world_sources: List[WorldSource] = _scan_world_sources()

from .AutoWorld import AutoWorldRegister

_worlds_loaded = False
_worlds_loading = False
_current_loading_world: str | None = None
_worlds_load_lock = threading.Lock()
_worlds_load_owner_thread_id: int | None = None

network_data_package: DataPackage
network_data_package_single_game: Dict[str, DataPackage]

from ._world_cache import (
    has_launcher_cache,
    prepare_for_worlds_load,
    rebuild_world_caches,
    write_launcher_cache_if_missing,
)


def _load_loose_worlds() -> list[WorldSource]:
    apworlds: list[WorldSource] = []
    for world_source in world_sources:
        # load all loose files first:
        if world_source.is_zip:
            apworlds.append(world_source)
        else:
            _set_current_loading_world(Path(world_source.path).stem)
            world_source.load()

    for world_source in world_sources:
        if world_source.is_zip:
            continue
        # look for manifest
        manifest = {}
        for dirpath, dirnames, filenames in os.walk(world_source.resolved_path):
            for file in filenames:
                if file.endswith("archipelago.json"):
                    with open(os.path.join(dirpath, file), mode="r", encoding="utf-8") as manifest_file:
                        manifest = json.load(manifest_file)
                    break
            if manifest:
                break
        game = manifest.get("game")
        if game in AutoWorldRegister.world_types:
            AutoWorldRegister.world_types[game].world_version = tuplize_version(manifest.get("world_version", "0.0.0"))
            AutoWorldRegister.world_types[game].manifest = manifest
    return apworlds


_apworld_module_specs: dict[str, importlib.machinery.ModuleSpec] = {}

class _APWorldModuleFinder(importlib.abc.MetaPathFinder):
    def find_spec(
            self, fullname: str, _path: Sequence[str] | None, _target: ModuleType = None
    ) -> importlib.machinery.ModuleSpec | None:
        return _apworld_module_specs.get(fullname)


sys.meta_path.insert(0, _APWorldModuleFinder())


def _register_apworld_zip_spec(world_source: WorldSource) -> None:
    """Register the zip import spec for a single apworld so it can be imported."""
    world_name = Path(world_source.path).stem
    importer = zipimport.zipimporter(world_source.resolved_path)
    spec = importer.find_spec(f"worlds.{world_name}")
    if spec is not None:
        _apworld_module_specs[f"worlds.{world_name}"] = spec


def _set_current_loading_world(world_name: str | None) -> None:
    global _current_loading_world
    _current_loading_world = world_name


def _show_world_load_error(message: str) -> None:
    from Utils import is_kivy_running

    if is_kivy_running() and threading.current_thread() is not threading.main_thread():
        # The launcher loads worlds in a worker; Kivy dialogs must open on its UI thread.
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: messagebox("Couldn't load worlds", message, error=True), 0)
    else:
        messagebox("Couldn't load worlds", message, error=True)


def _load_apworlds(apworlds: list[WorldSource]) -> None:
    from .Files import APWorldContainer, InvalidDataError

    core_compatible: list[tuple[WorldSource, APWorldContainer]] = []

    def fail_world(game_name: str, reason: str, add_as_failed_to_load: bool = True) -> None:
        if add_as_failed_to_load:
            failed_world_loads[game_name] = reason
        logging.warning(reason)

    for apworld_source in apworlds:
        _set_current_loading_world(Path(apworld_source.path).stem)
        apworld: APWorldContainer = APWorldContainer(apworld_source.resolved_path)
        # populate metadata
        try:
            apworld.read()
        except InvalidDataError as e:
            if version_tuple < (0, 7, 300):
                logging.error(
                    f"Invalid or missing manifest file for {apworld_source.resolved_path}. "
                    "This apworld will stop working with MultiworldGG ~v0.7.300."
                )
                logging.error(e)
            else:
                err_message = f"{e}\nAffected world source: {apworld_source.resolved_path}"
                fail_world(apworld_source.name, err_message)
                if sys.stdout:
                    e.add_note(f"Affected world source: {apworld_source.resolved_path}")
                    raise
                else:
                    _show_world_load_error(err_message)
                    sys.exit(1)
        except BadZipFile as e:
            err_message = (f"The world source {apworld_source.resolved_path} is not a valid zip. "
                           "It is likely either corrupted, or was packaged incorrectly.")

            fail_world(apworld_source.name, err_message)
            if sys.stdout:
                raise RuntimeError(err_message) from e
            else:
                _show_world_load_error(err_message)
                sys.exit(1)

        if apworld.minimum_ap_version and apworld.minimum_ap_version > version_tuple:
            fail_world(apworld.game,
                       f"Did not load {apworld_source.path} "
                       f"as its minimum core version {apworld.minimum_ap_version} "
                       f"is higher than current core version {version_tuple}.")
        elif apworld.maximum_ap_version and apworld.maximum_ap_version < core_version_tuple:
            fail_world(apworld.game,
                       f"Did not load {apworld_source.path} "
                       f"as its maximum core version {apworld.maximum_ap_version} "
                       f"is lower than current core version {core_version_tuple}.")
        else:
            core_compatible.append((apworld_source, apworld))
    # load highest version first
    core_compatible.sort(
        key=lambda element: element[1].world_version if element[1].world_version else Version(0, 0, 0),
        reverse=True)

    for apworld_source, apworld in core_compatible:
        _set_current_loading_world(apworld.game or Path(apworld_source.path).stem)
        if apworld.game and apworld.game in AutoWorldRegister.world_types:
            world_type = AutoWorldRegister.world_types[apworld.game]
            world_file = os.path.normcase(os.path.abspath(getattr(world_type, "__file__", "")))
            apworld_path = os.path.normcase(os.path.abspath(apworld_source.resolved_path))
            if world_file != apworld_path and not world_file.startswith(apworld_path + os.sep):
                continue
        else:
            _register_apworld_zip_spec(apworld_source)

            apworld_source.load()
        if apworld.game in AutoWorldRegister.world_types:
            # world could fail to load at this point
            if apworld.world_version:
                AutoWorldRegister.world_types[apworld.game].world_version = apworld.world_version

            assert apworld.path
            with ZipFile(apworld.path, "r") as zf:
                manifest = apworld.read_contents(zf)
            # version/compatible_version shouldn't be needed by world, makes it consistent with folder world
            manifest.pop("version", None)
            manifest.pop("compatible_version", None)
            AutoWorldRegister.world_types[apworld.game].manifest = manifest

def _build_network_data_packages() -> None:
    global network_data_package
    global network_data_package_single_game

    # Snapshot the worlds under test, excluding fixture worlds unless explicitly requested.
    if _requested_worlds:
        AutoWorldRegister.testable_worlds = {
            game: world for game, world in AutoWorldRegister.world_types.items()
            if Path(world.__file__).parent.name in _requested_worlds
        }
    else:
        AutoWorldRegister.testable_worlds = dict(AutoWorldRegister.world_types)

    logger.info("Datapackage")
    network_data_package = {
        "games": {world_name: world.get_data_package_data() for world_name, world in AutoWorldRegister.world_types.items()},
    }

    network_data_package_single_game = {
        game_name: {"games": {game_name: pkg_data}}
        for game_name, pkg_data in network_data_package["games"].items()
    }


def ensure_worlds_loaded(write_launcher_cache: bool = True) -> None:
    global _worlds_loaded
    global _worlds_loading
    global _worlds_load_owner_thread_id

    if _worlds_loaded:
        return

    current_thread_id = threading.get_ident()
    if _worlds_loading and _worlds_load_owner_thread_id == current_thread_id:
        # Guard re-entrant calls from the same loader thread.
        return

    with _worlds_load_lock:
        if _worlds_loaded:
            return

        _worlds_load_owner_thread_id = current_thread_id
        _worlds_loading = True
        _set_current_loading_world(None)
        try:
            prepare_for_worlds_load()

            failed_world_loads.clear()
            apworlds = _load_loose_worlds()
            if apworlds:
                _load_apworlds(apworlds)
            _build_network_data_packages()

            _worlds_loaded = True
        finally:
            _set_current_loading_world(None)
            _worlds_loading = False
            _worlds_load_owner_thread_id = None
            write_launcher_cache_if_missing(write_launcher_cache)


def __getattr__(name: str):
    if name in {"network_data_package", "network_data_package_single_game"}:
        if name in globals():
            return globals()[name]

        if _worlds_loading:
            raise RuntimeError(
                f"Requested worlds.{name} while worlds are loading. "
                "This access during import can deadlock world initialization."
            )

        ensure_worlds_loaded()
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
