"""Saved pointers for a randomized vendor name."""

from dataclasses import dataclass


@dataclass
class VendorNamePatch:
    """Data class for the randomized vendor name."""
    address: int
    original: int
    replacement: int
