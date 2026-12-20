from enum import IntEnum

from ...constants import (
    Rac5Planets,
    Rac5SkillPoints,
)
from ...locations.model import LocationView
from ...locations.shared import LOCATIONS
from ..address_maps.us_addresses import PLANET_ADDRESSES  # Canonical catalog addresses.

_METALIS_BASE: int = PLANET_ADDRESSES[0x04].clank_challenge_base
_DAYNI_BASE: int = PLANET_ADDRESSES[0x08].clank_challenge_base
_KALIDON_SKY: int = PLANET_ADDRESSES[0x03].skyboard_base
_OO_SKY: int = PLANET_ADDRESSES[0x06].skyboard_base


class ChallengeSection(IntEnum):
    """The three independently-unlockable clank challenge sections on a planet."""

    DERBY = 0
    GADGETBOT_TOSS = 1
    GADGETBOT = 2


CLANK_SECTION_UNLOCK_ADDRESSES: dict[str, dict[ChallengeSection, int]] = {
    Rac5Planets.METALIS: {
        ChallengeSection.DERBY: _METALIS_BASE,
        ChallengeSection.GADGETBOT_TOSS: _METALIS_BASE + 1,
        ChallengeSection.GADGETBOT: _METALIS_BASE + 2,
    },
    Rac5Planets.DAYNI_MOON: {
        ChallengeSection.DERBY: _DAYNI_BASE,
        ChallengeSection.GADGETBOT_TOSS: _DAYNI_BASE + 1,
        ChallengeSection.GADGETBOT: _DAYNI_BASE + 2,
    },
}


_CHALLENGES = tuple(
    sorted(
        (location for location in LOCATIONS if location.completed.source == "challenges"),
        key=lambda location: location.check_order,
    )
)
_SKYBOARD = tuple(
    sorted(
        (location for location in LOCATIONS if location.completed.source == "skyboard"),
        key=lambda location: location.check_order,
    )
)


CHALLENGE_ADDRESS_MAP = LocationView(
    _CHALLENGES,
    lambda location: "challenge" in location.categories,
    key=lambda location: location.completed.key,
    value=lambda location: location.name,
)
ALL_CLANK_ADDRESS_MAP = LocationView(
    _CHALLENGES, key=lambda location: location.completed.key, value=lambda location: location.name
)
COUNT_BASED_CHALLENGE_ADDRS = frozenset(
    location.completed.key for location in _CHALLENGES if location.completed.increasing
)
METALIS_CHALLENGE_NAMES = frozenset(location.name for location in _CHALLENGES if location.planet == Rac5Planets.METALIS)
DAYNI_MOON_CHALLENGE_NAMES = frozenset(
    location.name for location in _CHALLENGES if location.planet == Rac5Planets.DAYNI_MOON
)
GLADIATOR_FAILSAFE = {
    Rac5Planets.METALIS: Rac5SkillPoints.METALIS_GLADIATOR,
    Rac5Planets.DAYNI_MOON: Rac5SkillPoints.DAYNI_MOON_GLADIATOR,
}
SKYBOARD_ADDRESS_MASK_MAP = LocationView(
    _SKYBOARD,
    key=lambda location: (location.completed.key, location.completed.mask),
    value=lambda location: location.name,
)
# The adjacent byte counts attempts, including losses. Neither byte is an
# unlock bitfield: never write attempts or wins just to make a race available.

