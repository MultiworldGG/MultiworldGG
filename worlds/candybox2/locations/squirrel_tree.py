from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies
from .structs import CandyBox2LocationData


squirrel_first_question_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's first question",
    id=4400,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)
squirrel_second_question_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's second question",
    id=4401,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)
squirrel_third_question_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's third question",
    id=4402,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)
squirrel_fourth_question_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's fourth question",
    id=4403,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)
squirrel_fifth_question_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's fifth question",
    id=4404,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)
squirrel_puzzle_location = CandyBox2LocationData(
    name="A Tree: The Squirrel's puzzle",
    id=4405,
    parent_region=CandyBox2Room.SQUIRREL_TREE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once the squirrel tree is unlocked"
        )
    ]
)

squirrel_tree_locations = [
    squirrel_first_question_location,
    squirrel_second_question_location,
    squirrel_third_question_location,
    squirrel_fourth_question_location,
    squirrel_fifth_question_location,
    squirrel_puzzle_location,
]