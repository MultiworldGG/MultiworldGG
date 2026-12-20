from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions

pogo_stick_location = CandyBox2LocationData(
    name="The Mountains: Pogo Stick",
    id=500,
    parent_region=CandyBox2Room.POGO_STICK_SPOT,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once mountains are unlocked"
        ),
    ]
)

mountains_locations = [
    pogo_stick_location
]