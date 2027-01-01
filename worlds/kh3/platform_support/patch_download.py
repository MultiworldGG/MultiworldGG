"""Transport for Patch Game assets. Callers verify the returned bytes against bundled pins."""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlsplit

from .download_tls import is_certificate_verification_error

logger = logging.getLogger("Client")


def _curl_download(url: str, size: int) -> bytes:
    import Utils

    # Never search the game directory or the current directory for curl.exe.
    if os.name == "nt":
        system_root = os.environ.get("SystemRoot")
        if not system_root or not Path(system_root).is_absolute():
            raise OSError("Windows system directory is unavailable")
        executable = Path(system_root) / "System32" / "curl.exe"
    else:
        executable = shutil.which("curl")
    if not executable:
        raise OSError("System curl is unavailable")
    env = dict(Utils.env_cleared_lib_path())
    env.pop("LD_LIBRARY_PATH", None)
    env.pop("LD_PRELOAD", None)
    with tempfile.TemporaryDirectory(prefix="kh3-download-") as temp:
        output = Path(temp) / "asset"
        command = [
            str(executable), "--disable", "--fail", "--silent", "--show-error",
            "--proto", "=https", "--proto-redir", "=https", "--location", "--max-redirs", "5",
            "--max-time", "60", "--max-filesize", str(size), "--output", str(output), "--", url,
        ]
        try:
            result = subprocess.run(
                command, check=False, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE, timeout=65, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired as exc:
            raise OSError("System curl timed out") from exc
        if result.returncode:
            detail = result.stderr.decode(errors="replace").strip()[:512]
            raise OSError(f"System curl failed ({result.returncode}): {detail}")
        with output.open("rb") as source:
            return source.read(size + 1)


def read_patch_asset(url: str, size: int, fetch: Callable[[str, int], bytes]) -> bytes:
    """Retry certificate verification failures once using the system TLS backend."""
    try:
        return fetch(url, size)
    except OSError as exc:
        # An explicit trust configuration must not be bypassed by another TLS backend.
        if not is_certificate_verification_error(exc) or any(
            key in os.environ for key in ("SSL_CERT_FILE", "SSL_CERT_DIR", "CURL_CA_BUNDLE")
        ):
            raise
        name = urlsplit(url).path.rsplit("/", 1)[-1]
        logger.warning("Certificate verification failed for %s. Retrying with system curl. %s", name, exc)
        try:
            return _curl_download(url, size)
        except OSError as retry_error:
            message = f"Certificate verification failed for {name}. HTTPS retry failed: {retry_error}"
            raise OSError(message) from retry_error
