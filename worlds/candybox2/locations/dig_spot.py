from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions

dig_spot_location = CandyBox2LocationData(
    name="Secret Treasure Spot: X marks the spot!",
    id=4600,
    parent_region=CandyBox2Room.DIG_SPOT,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once dig spot is unlocked"
        ),
    ]
)

dig_spot_locations = [
    dig_spot_location
]