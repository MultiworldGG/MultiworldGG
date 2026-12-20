from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item, rule_room

solve_cyclops_puzzle_location = CandyBox2LocationData(
    name="Lighthouse: Solve Cyclops Puzzle",
    id=2500,
    parent_region=CandyBox2Room.LIGHTHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_room(CandyBox2Room.DRAGON),
            explanation="Can clear once the dragon can be visited"
        )
    ]
)

lighthouse_locations = [
    solve_cyclops_puzzle_location
]