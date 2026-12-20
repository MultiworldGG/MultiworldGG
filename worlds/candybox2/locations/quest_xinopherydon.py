from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item, can_fly, has_weapon, can_brew, can_jump


quest_xinopherydon_clear_location = CandyBox2LocationData(
    name="Xinopherydon Quest: Xinopherydon Defeated",
    id=4000,
    parent_region=CandyBox2Room.QUEST_THE_XINOPHERYDON,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_fly() &
                (
                    has_weapon(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) |
                    rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS)
                )
            ),
            explanation="Requires that you can reach the xinopherydon by flying and have a casting weapon to be able to defeat it"
        ),
        CandyBox2RuleMethod(
            rule=(
                (
                    can_brew(False) &
                    can_jump()
                ) & (
                    has_weapon(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) |
                    rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS)
                )
            ),
            explanation="Requires that you can reach the xinopherydon with an antigrav potion and have a casting weapon to be able to defeat it"
        ),
    ]
)
quest_xinopherydon_unicorn_horn_location = CandyBox2LocationData(
    name="Xinopherydon Quest: Unicorn Horn Acquired",
    id=4001,
    parent_region=CandyBox2Room.QUEST_THE_XINOPHERYDON,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_fly()
            ),
            explanation="Requires that you can clear the platforming challenge by flying"
        ),
        CandyBox2RuleMethod(
            rule=(
                can_brew(False) &
                can_jump()
            ),
            explanation="Requires that you can clear the platforming challenge using an antigrav potion"
        ),
    ]
)

quest_xinopherydon_locations = [
    quest_xinopherydon_clear_location,
    quest_xinopherydon_unicorn_horn_location,
]