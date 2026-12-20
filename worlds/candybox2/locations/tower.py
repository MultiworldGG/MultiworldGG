from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item


talking_candy_location = CandyBox2LocationData(
    name="The Tower: Take the Talking Candy",
    id=5000,
    parent_region=CandyBox2Room.TOWER,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                rule_item(CandyBox2ItemName.P_STONE) &
                rule_item(CandyBox2ItemName.L_STONE) &
                rule_item(CandyBox2ItemName.A_STONE) &
                rule_item(CandyBox2ItemName.Y_STONE)
            ),
            explanation="Requires that you have the PLAY stones to place in the tower"
        ),
    ]
)

tower_locations = [
    talking_candy_location
]