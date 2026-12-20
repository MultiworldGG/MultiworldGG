from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions

locked_candy_box_location = CandyBox2LocationData(
    name="Lonely House: Locked Candy Box Acquired",
    id=4700,
    parent_region=CandyBox2Room.LONELY_HOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once lonely house is unlocked"
        ),
    ]
)

lonely_house_locations = [
    locked_candy_box_location
]