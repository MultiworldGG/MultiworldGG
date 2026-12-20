from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, has_at_least_chocolates, has_all_chocolates

# There's probably some work here to make these dynamic locations
# Maybe we can add more here for filler locations
bake_1_location = CandyBox2LocationData(
    name="Castle Bakehouse: Bake Pain au Chocolat 1",
    id=4900,
    parent_region=CandyBox2Room.CASTLE_BAKEHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=has_at_least_chocolates(9),
            explanation="Requires enough chocolates to ensure you cannot make a wrong choice"
        ),
    ]
)
bake_2_location = CandyBox2LocationData(
    name="Castle Bakehouse: Bake Pain au Chocolat 2",
    id=4901,
    parent_region=CandyBox2Room.CASTLE_BAKEHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=has_at_least_chocolates(10),
            explanation="Requires enough chocolates to ensure you cannot make a wrong choice"
        ),
    ]
)
bake_3_location = CandyBox2LocationData(
    name="Castle Bakehouse: Bake Pain au Chocolat 3",
    id=4902,
    parent_region=CandyBox2Room.CASTLE_BAKEHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=has_at_least_chocolates(11),
            explanation="Requires enough chocolates to ensure you cannot make a wrong choice"
        ),
    ]
)
bake_4_location = CandyBox2LocationData(
    name="Castle Bakehouse: Bake Pain au Chocolat 4",
    id=4903,
    parent_region=CandyBox2Room.CASTLE_BAKEHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=has_at_least_chocolates(12),
            explanation="Requires enough chocolates to ensure you cannot make a wrong choice"
        ),
    ]
)
bake_5_location = CandyBox2LocationData(
    name="Castle Bakehouse: Bake Pain au Chocolat 5",
    id=4904,
    parent_region=CandyBox2Room.CASTLE_BAKEHOUSE,
    rules=[
        CandyBox2RuleMethod(
            rule=has_all_chocolates(),
            explanation="Requires enough chocolates to ensure you cannot make a wrong choice"
        ),
    ]
)

bakehouse_locations = [
    bake_1_location,
    bake_2_location,
    bake_3_location,
    bake_4_location,
    bake_5_location,
]