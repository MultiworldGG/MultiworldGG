"""Fetch the UE4SS release during Patch Game, before changing installed files."""

from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import re
import threading
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from .bridge_support.files import atomic_write_json, load_optional_json_file
from .installer_support.release_archive import verified_archive
from .platform_support.download_tls import create_download_ssl_context
from .platform_support.patch_download import read_patch_asset

logger = logging.getLogger("Client")
REPOSITORY = "ashandarei/ue4ss-goa"
RELEASE_API_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/tags/"
RELEASE_CONFIG_NAME = "ue4ss-release.json"
DLL_NAMES = ("UE4SS.dll", "dwmapi.dll")
NOTICE_FILES = ("KH3AP-Licenses/manifest.json", "KH3AP-Licenses/THIRD_PARTY_NOTICES.txt")
MAX_DLL_SIZE = 128 * 1024 * 1024
_CACHE_LOCK = threading.RLock()


def runtime_cache_path() -> Path:
    import Utils
    return Path(Utils.user_path("kh3", "cache", "ue4ss-status.json")).resolve()


def _load_cache(config: dict[str, Any]) -> dict[str, Any]:
    expected = {"format": "kh3_ue4ss_status_cache", "version": 3,
                "repository": REPOSITORY, "proxy_sha256": config.get("proxy_sha256"),
                "release_tag": config.get("release_tag"), "ue4ss_sha256": config.get("ue4ss_sha256"),
                "dll_sizes": config.get("dll_sizes"), "file_hashes": {}}
    cache = load_optional_json_file(runtime_cache_path())
    if not isinstance(cache, dict) or any(cache.get(key) != expected[key] for key in
                                         ("format", "version", "repository", "proxy_sha256",
                                          "release_tag", "ue4ss_sha256", "dll_sizes")):
        return expected
    if not isinstance(cache.get("file_hashes"), dict):
        cache["file_hashes"] = {}
    return cache


def _write_cache(cache: dict[str, Any]) -> None:
    try:
        atomic_write_json(runtime_cache_path(), cache)
    except OSError as exc:
        logger.debug("Could not save UE4SS status cache: %s", exc)


def _signature(path: Path) -> list[int] | None:
    try:
        stat = path.stat()
        return [stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size]
    except OSError:
        return None


def _file_key(path: Path) -> str:
    return os.path.normcase(str(path.resolve()))


def _cached_hash(path: Path, cache: dict[str, Any]) -> str | None:
    entry = cache["file_hashes"].get(_file_key(path))
    if isinstance(entry, dict) and entry.get("signature") == _signature(path):
        digest = entry.get("sha256")
        if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest):
            return digest
    return None


def _store_hash(path: Path, digest: str, cache: dict[str, Any]) -> None:
    hashes = cache["file_hashes"]
    hashes[_file_key(path)] = {"signature": _signature(path), "sha256": digest}
    # Bound cache growth when patching multiple installations.
    while len(hashes) > 24:
        del hashes[next(iter(hashes))]


def cached_file_states(config: dict[str, Any], win64: Path) -> dict[str, str]:
    """Compare file metadata and cached hashes against local pins without network or hashing."""
    with _CACHE_LOCK:
        cache = _load_cache(config)
    release = local_release(config)
    states = {}
    for name in DLL_NAMES:
        path = win64 / name
        signature = _signature(path)
        state = "missing" if signature is None else "installed"
        if signature is not None:
            expected = release["files"][name]
            digest = _cached_hash(path, cache)
            if signature[2] != expected["size"] or (digest is not None and digest != expected["sha256"]):
                state = "different"
        states[name] = state
    return states


def _installed_digest(path: Path, size: int) -> str | None:
    if not path.is_file() or path.stat().st_size != size:
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_installed(config: dict[str, Any], win64: Path, release: dict[str, Any]) -> None:
    # Skipped DLLs were hashed in stage_runtime. Verify copies before caching them.
    for name in release["downloaded"]:
        asset = release["files"][name]
        if _installed_digest(win64 / name, asset["size"]) != asset["sha256"]:
            raise ValueError(f"Installed DLL failed size/SHA-256 verification: {name}")
    with _CACHE_LOCK:
        cache = _load_cache(config)
        for name in release["downloaded"]:
            _store_hash(win64 / name, release["files"][name]["sha256"], cache)
        _write_cache(cache)


def _read_url(url: str, limit: int) -> bytes:
    request = urllib.request.Request(url, headers={
        "User-Agent": "KH3-Archipelago-Runtime",
        "Accept": "application/vnd.github+json" if url.startswith(RELEASE_API_URL) else "application/octet-stream",
    })
    context = create_download_ssl_context()
    with urllib.request.urlopen(request, timeout=60, context=context) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"UE4SS response exceeds its size limit: {url}")
    return data


def _release_tag(config: dict[str, Any]) -> str:
    """Resolve only the release explicitly selected by this APWorld."""
    tag = config.get("release_tag")
    if config.get("repository") != REPOSITORY:
        raise ValueError("UE4SS release configuration has an unexpected repository")
    if not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", tag):
        raise ValueError("UE4SS release configuration has no valid pinned tag")
    return tag


def release_url(config: dict[str, Any]) -> str:
    return RELEASE_API_URL + _release_tag(config)


def local_release(config: dict[str, Any]) -> dict[str, Any]:
    """Patch Game needs only the exact release metadata shipped with this client."""
    tag = _release_tag(config)
    sizes = config.get("dll_sizes")
    proxies = config.get("proxy_sha256")
    if not isinstance(sizes, dict) or not isinstance(proxies, dict):
        raise ValueError("Missing UE4SS DLL pins")
    files = {}
    for name in DLL_NAMES:
        digest = config.get("ue4ss_sha256") if name == "UE4SS.dll" else proxies.get(name)
        size = sizes.get(name)
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid SHA-256 for {name}")
        if type(size) is not int or not 0 < size <= MAX_DLL_SIZE:
            raise ValueError(f"Invalid pinned size for {name}")
        files[name] = {"size": size, "sha256": digest,
                       "url": f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}"}
    return {"tag": tag, "files": files}


def pinned_release(config: dict[str, Any]) -> dict[str, Any]:
    """Online release verification for build tooling only."""
    release = json.loads(_read_url(release_url(config), 1024 * 1024))
    return _normalize_release(release, config)


def _normalize_release(release: Any, config: dict[str, Any]) -> dict[str, Any]:
    expected = local_release(config)
    if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
        raise ValueError("UE4SS pinned release is not a published stable release")
    tag = release.get("tag_name")
    if not isinstance(tag, str) or not tag:
        raise ValueError("UE4SS release is missing its tag")
    if tag != config["release_tag"]:
        raise ValueError("UE4SS release differs from this APWorld's pinned tag")
    assets = release.get("assets")
    if not isinstance(assets, list):
        raise ValueError("UE4SS release is missing its assets")
    for name, pin in expected["files"].items():
        matches = [asset for asset in assets if isinstance(asset, dict) and asset.get("name") == name]
        if len(matches) != 1:
            raise ValueError(f"UE4SS release {tag} must contain exactly one {name}")
        asset = matches[0]
        if (type(asset.get("size")) is not int or asset["size"] != pin["size"]
                or asset.get("browser_download_url") != pin["url"]
                or asset.get("digest") != "sha256:" + pin["sha256"]):
            raise ValueError(f"UE4SS release {tag}: {name} differs from this APWorld's pinned DLL")
    return {**expected, "manifest": release}


def release_notices(config: dict[str, Any]) -> dict[str, bytes]:
    tag = _release_tag(config)
    url = f"https://github.com/{REPOSITORY}/releases/download/{tag}/KH3AP-Licenses-{tag}.zip"
    data = verified_archive(url, config.get("notices_size"), config.get("notices_sha256"),
                            _read_url, runtime_cache_path().parent, patch_asset=True)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {name: archive.read(name) for name in NOTICE_FILES}


def stage_runtime(config: dict[str, Any], win64: Path, staging: Path) -> dict[str, Any]:
    """Download and verify every needed DLL before the installer writes anything."""
    with _CACHE_LOCK:
        cache = _load_cache(config)
    release = local_release(config)
    downloaded = []
    skipped = []
    logger.info("UE4SS: checking release %s from %s.", release["tag"], REPOSITORY)
    for name, asset in release["files"].items():
        target = win64 / name
        # Metadata is only a status hint. Explicit repair must check the bytes.
        digest = _installed_digest(target, asset["size"])
        if digest is not None:
            _store_hash(target, digest, cache)
        if digest == asset["sha256"]:
            skipped.append(name)
            continue
        logger.info("UE4SS: staging %s (%s bytes).", name, asset["size"])
        data = read_patch_asset(asset["url"], asset["size"], _read_url)
        if len(data) != asset["size"] or hashlib.sha256(data).hexdigest() != asset["sha256"]:
            raise ValueError(f"UE4SS download failed size/SHA-256 verification: {name}")
        (staging / name).write_bytes(data)
        downloaded.append(name)
    with _CACHE_LOCK:
        _write_cache(cache)
    return {**release, "downloaded": downloaded, "skipped": skipped}
