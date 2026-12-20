from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies
from .structs import CandyBox2LocationData


shop_top_lollipop_location = CandyBox2LocationData(
    name="Shop: Top Lollipop",
    id=100,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)
shop_centre_lollipop_location = CandyBox2LocationData(
    name="Shop: Centre Lollipop",
    id=101,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)
shop_bottom_lollipop_location = CandyBox2LocationData(
    name="Shop: Bottom Lollipop",
    id=102,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)
shop_chocolate_bar_location = CandyBox2LocationData(
    name="Shop: Chocolate Bar",
    id=103,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=can_farm_candies(),
            explanation="Requires that you have enough a significant amount of candy production to purchase"
        )
    ]
)
shop_time_ring_location = CandyBox2LocationData(
    name="Shop: Time Ring",
    id=104,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)
shop_candy_merchant_hat_location = CandyBox2LocationData(
    name="Shop: Candy Merchant's Hat",
    id=105,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=can_farm_candies(),
            explanation="Requires that you have enough a significant amount of candy production to purchase"
        )
    ]
)
shop_leather_gloves_location = CandyBox2LocationData(
    name="Shop: Leather Gloves",
    id=106,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)
shop_leather_boots_location = CandyBox2LocationData(
    name="Shop: Leather Boots",
    id=107,
    parent_region=CandyBox2Room.VILLAGE_SHOP,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once shop is unlocked"
        )
    ]
)

village_shop_locations = [
    shop_top_lollipop_location,
    shop_centre_lollipop_location,
    shop_bottom_lollipop_location,
    shop_chocolate_bar_location,
    shop_time_ring_location,
    shop_candy_merchant_hat_location,
    shop_leather_gloves_location,
    shop_leather_boots_location
]