"""Native Epic Games Launcher on Linux, including its detached game lifetime."""
from __future__ import annotations

import logging
import os
import re
import select
import socket
import time
from collections.abc import Iterator
from pathlib import Path

from ..platform_support import epic_preview
from . import mom_installation as installer

logger = logging.getLogger("Client")
SECTION = rf"[Software\\Wine\\AppDefaults\\{installer.MOM_EXE}\\DllOverrides]"
VALUE = '"version"="native,builtin"'


def installations() -> Iterator[dict]:
    index = epic_preview.linux_preview_index()
    if not index:
        return
    # The same URI must resolve to one installation. Ignore stale or
    # incomplete Epic entries before considering Heroic registrations.
    for item in epic_preview.preview_manifests(index):
        try:
            match = installer._epic_install(item["InstallLocation"], item["LaunchExecutable"], item["AppName"])
        except (OSError, ValueError):
            continue
        if match:
            root, uri = match
            yield dict(launcher="epic", game_dir=str(root.resolve()), uri=uri)


def _registry(root: Path) -> Path:
    prefix = epic_preview.linux_proton_prefix(root / installer.MOM_EXE)
    if not prefix or not (prefix / "user.reg").is_file():
        raise RuntimeError("Open Melody of Memory once through the native Epic Games Launcher, "
                           "close it, then click Install MoM Mod again.")
    return prefix / "user.reg"


def _pidfd(pid: int) -> int:
    if hasattr(os, "pidfd_open"):
        return os.pidfd_open(pid)
    # Some bundled Python builds omit os.pidfd_open even on recent Linux.
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if not hasattr(libc, "pidfd_open"):
        raise RuntimeError("Native Epic MoM requires Linux pidfd support. Heroic can use a foreground runner.")
    fd = libc.pidfd_open(pid, 0)
    if fd < 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    return fd


def validate(recipe: dict) -> None:
    registry = _registry(Path(recipe["game_dir"]))
    _check_override(registry.read_bytes().decode("utf-8", "surrogateescape"))
    try:
        os.close(_pidfd(os.getpid()))
    except OSError as exc:
        raise RuntimeError("This system cannot track native Epic game exit with pidfd.") from exc


def _version_lines(text: str) -> dict[int, str]:
    from ..installer_support.platform_config import _wine_registry_line_header
    lines = {}
    in_section = False
    for index, line in enumerate(text.splitlines()):
        header = _wine_registry_line_header(line)
        if header:
            in_section = header.casefold() == SECTION.casefold()
        elif in_section and line.strip().casefold().startswith('"version"='):
            lines[index] = line.strip()
    return lines


def _check_override(text: str) -> bool:
    values = list(_version_lines(text).values())
    if not values:
        return False
    if len(values) == 1 and values[0].casefold() in (VALUE, '"version"="native"', '"version"="n,b"'):
        return True
    raise RuntimeError("An existing MoM version.dll override conflicts with MelonLoader. "
                       "Set it to native,builtin in this game's Proton prefix and retry.")


def _console_setting(data: bytes, *, hide: bool) -> bytes:
    """Change only MelonLoader's console switch. Leave comments and other settings intact."""
    section = re.search(rb"(?m)^[ \t]*\[console\][^\n]*(?:\n|$)", data)
    if not section:
        if not hide:
            return data
        return data + (b"\n" if data else b"") + b"[console]\nhide_console = true\n"
    start = section.end()
    next_section = re.search(rb"(?m)^[ \t]*\[", data[start:])
    end = start + next_section.start() if next_section else len(data)
    option = re.search(rb"(?m)^[ \t]*hide_console[ \t]*=[ \t]*(true|false)\b", data[start:end])
    if option:
        return data[:start + option.start(1)] + (b"true" if hide else b"false") + data[start + option.end(1):]
    if not hide:
        return data
    return data[:start].rstrip(b"\r\n") + b"\nhide_console = true\n" + data[start:]


def configure_loader(root: Path) -> None:
    """Epic starts Proton outside our environment. Scope the proxy to MoM only."""
    from ..installer_support.platform_config import _replace_or_add_wine_registry_value
    with installer.install_lock(root):
        installer.require_closed(root)
        registry = _registry(root)
        state = installer.read_state(root)
        if not state or state["status"] != "installed":
            raise RuntimeError("Install MoM Mod before configuring Epic.")
        # Wine's console can block MelonLoader during the .NET download or
        # assembly generation. File logging stays enabled.
        config = installer.safe_path(root, "UserData/Loader.cfg")
        previous = config.read_bytes() if config.exists() else b""
        hidden = _console_setting(previous, hide=True)
        if hidden != previous:
            state.setdefault("epic_hide_console", "modified" if config.exists() else "created")
            installer.atomic_write_json(installer.safe_path(root, f"{installer.STATE_DIR}/installation.json"), state)
            installer.atomic_bytes(config, hidden)
        original = registry.read_bytes()
        text = original.decode("utf-8", "surrogateescape")
        if _check_override(text):
            return
        updated, _ = _replace_or_add_wine_registry_value(text, SECTION, "version", "native,builtin", str(int(time.time())))
        # Journal ownership before the atomic write. Never restore the whole
        # registry on uninstall because Wine may have made unrelated changes.
        state["epic_version_override"] = str(registry)
        installer.atomic_write_json(installer.safe_path(root, f"{installer.STATE_DIR}/installation.json"), state)
        if registry.read_bytes() != original:
            raise RuntimeError("The MoM Proton registry changed during setup. Close MoM and retry.")
        installer.atomic_bytes(registry, updated.encode("utf-8", "surrogateescape"))


def restore_loader(root: Path, state: dict) -> None:
    if state.get("epic_hide_console"):
        config = installer.safe_path(root, "UserData/Loader.cfg")
        if config.is_file():
            data = config.read_bytes()
            if state["epic_hide_console"] == "created" and data == _console_setting(b"", hide=True):
                config.unlink()
            elif (restored := _console_setting(data, hide=False)) != data:
                installer.atomic_bytes(config, restored)
    if not state.get("epic_version_override"):
        return
    prefix = epic_preview.linux_proton_prefix(root / installer.MOM_EXE)
    if not prefix or str(prefix / "user.reg") != state["epic_version_override"]:
        return
    registry = prefix / "user.reg"
    if not registry.is_file():
        return
    original = registry.read_bytes()
    text = original.decode("utf-8", "surrogateescape")
    owned = _version_lines(text)
    if list(owned.values()) != [VALUE]:
        return
    output = text.splitlines(keepends=True)
    del output[next(iter(owned))]
    if registry.read_bytes() == original:
        installer.atomic_bytes(registry, "".join(output).encode("utf-8", "surrogateescape"))


def _running_pid() -> int | None:
    from ..platform_support.process_status import _get_process_status_linux_proc
    return _get_process_status_linux_proc(installer.MOM_EXE).get("pid")


def _matches_game(pid: int, root: Path, prefix: Path) -> bool:
    # Wine exposes the Windows image in argv[0]. Neither a launcher with
    # the image in its arguments nor another copy of MoM owns this request.
    proc = Path("/proc") / str(pid)
    try:
        first = (proc / "cmdline").read_bytes().split(b"\0", 1)[0]
        name = os.fsdecode(first).replace("\\", "/")
        if len(name) >= 3 and name[1:3] == ":/" and name[0].isalpha():
            path = prefix / "dosdevices" / name[:2].lower() / name[3:]
        else:
            path = proc / "cwd" / name
        return path.samefile(root / installer.MOM_EXE)
    except OSError:
        return False


def launch_and_track(root: Path, recipe: dict, connection: socket.socket, *, timeout: float = 60) -> int:
    from ..platform_support.game_launch import _open_launch_uri
    rows = [row for row in installations() if row["game_dir"] == str(root)]
    if len(rows) != 1 or rows[0]["uri"] != recipe["uri"] or recipe["game_dir"] != str(root):
        raise RuntimeError("The Epic MoM registration changed. Detect MoM and run Install MoM Mod again.")
    prefix = _registry(root).parent
    if _running_pid() is not None:
        raise RuntimeError("Close Melody of Memory before starting a new challenge.")
    if not _open_launch_uri(rows[0]["uri"], description="Epic Games Launcher (MoM)"):
        raise RuntimeError("Could not open the native Epic Games Launcher for MoM.")

    # Epic returns no game handle. Scan only during this pending launch,
    # then block on the game's pidfd for its entire lifetime, including crashes.
    deadline = time.monotonic() + timeout
    while (remaining := deadline - time.monotonic()) > 0:
        pid = _running_pid()
        if pid is not None:
            try:
                fd = _pidfd(pid)
            except ProcessLookupError:
                raise RuntimeError("MoM exited during startup.") from None
            if _matches_game(pid, root, prefix):
                logger.info("Tracking native Epic MoM process %s in %s", pid, root)
                return fd
            os.close(fd)
            raise RuntimeError("Epic launched a different MoM executable. Check MoM Dir and its Proton prefix.")
        if select.select([connection], [], [], min(remaining, 0.5))[0]:
            raise RuntimeError("KH3 disconnected during Epic MoM startup.")
    raise RuntimeError("Epic did not start MoM within the launch timeout. Check the launcher and your sign-in.")
