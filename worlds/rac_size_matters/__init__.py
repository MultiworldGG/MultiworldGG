"""Archipelago world for Ratchet & Clank: Size Matters (PSP/PS2)"""
from worlds.LauncherComponents import (
    Component,
    SuffixIdentifier,
    Type,
    components,
    icon_paths,
    launch_subprocess,
)

from .world import RACSizeMatterWorld

__all__ = ["RACSizeMatterWorld"]


def run_client(*args: str):
    """Launch the R&C: Size Matters Archipelago client."""
    from .client import run_client as _run
    args = tuple(arg for arg in args if not arg.lower().endswith(".aprsm"))
    launch_subprocess(_run, name="RACSmClient", args=args)


components.append(Component(
    "Ratchet & Clank: Size Matters Client",
    func=run_client,
    component_type=Type.CLIENT,
    file_identifier=SuffixIdentifier(".aprsm"),
    icon="rsm_icon",
    description="Launch the Client for connecting to Ratchet & Clank: Size Matters",
))

icon_paths["rsm_icon"] = f"ap:{__name__}/images/Size_Matters_Icon.png"
