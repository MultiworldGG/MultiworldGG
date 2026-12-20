from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions


cave_exit_location = CandyBox2LocationData(
    name="Cave: Exit",
    id=1300,
    parent_region=CandyBox2Room.CAVE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available as soon as the cave is unlocked"
        )
    ]
)
cave_chocolate_bar_location = CandyBox2LocationData(
    name="Cave: Chocolate Bar",
    id=1301,
    parent_region=CandyBox2Room.CAVE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available as soon as the cave is unlocked"
        )
    ]
)
cave_heart_plug_location = CandyBox2LocationData(
    name="Cave: Heart Plug",
    id=1302,
    parent_region=CandyBox2Room.CAVE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available as soon as the cave is unlocked"
        )
    ]
)


cave_locations = [
    cave_exit_location,
    cave_chocolate_bar_location,
    cave_heart_plug_location,
]