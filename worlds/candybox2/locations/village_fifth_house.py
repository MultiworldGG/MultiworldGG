from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions
from .structs import CandyBox2LocationData


lollipop_on_bookshelf_location = CandyBox2LocationData(
    name="Fifth House: Lollipop on bookshelf",
    id=200,
    parent_region=CandyBox2Room.VILLAGE_FURNISHED_HOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once fifth house is unlocked"
        )
    ]
)
lollipop_in_bookshelf_location = CandyBox2LocationData(
    name="Fifth House: Lollipop in bookshelf",
    id=201,
    parent_region=CandyBox2Room.VILLAGE_FURNISHED_HOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once fifth house is unlocked"
        )
    ]
)
lollipop_under_rug_location = CandyBox2LocationData(
    name="Fifth House: Lollipop under rug",
    id=202,
    parent_region=CandyBox2Room.VILLAGE_FURNISHED_HOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once fifth house is unlocked"
        )
    ]
)

village_fifth_house_locations = [
    lollipop_on_bookshelf_location,
    lollipop_in_bookshelf_location,
    lollipop_under_rug_location
]