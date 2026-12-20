from ...locations.model import LocationView
from ...locations.shared import LOCATIONS

_MISSIONS = tuple(
    sorted(
        (location for location in LOCATIONS if location.completed.source == "missions"),
        key=lambda location: location.check_order,
    )
)
MISSION_COMPLETE_MAP = LocationView(
    _MISSIONS,
    key=lambda location: (location.completed.key, location.completed.mask),
    value=lambda location: location.name,
)
VALIDATED_MISSION_MAP = MISSION_COMPLETE_MAP
LOCATION_TO_PLANET_ID = LocationView(_MISSIONS, value=lambda location: location.completed.planet_id)
