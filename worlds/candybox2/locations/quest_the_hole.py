from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, weapon_is_at_least, rule_item, armor_is_at_least, can_escape_hole, can_fly, \
    can_brew, can_jump


quest_the_hole_tribal_warrior_defeated_location = CandyBox2LocationData(
    name="Hole: Tribal Warrior Defeated",
    id=3700,
    parent_region=CandyBox2Room.QUEST_THE_HOLE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_escape_hole() &
                weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat a Tribal Warrior and can also escape the hole if you get trapped"
        )
    ]
)
quest_the_hole_desert_fortress_key_location = CandyBox2LocationData(
    name="Hole: Right Chest Opened",
    id=3701,
    parent_region=CandyBox2Room.QUEST_THE_HOLE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_escape_hole() &
                can_fly()
            ),
            explanation="Requires that you can jump to the chest and can also escape the hole if you get trapped"
        ),
        CandyBox2RuleMethod(
            rule=(
                can_escape_hole() &
                can_brew(False) &
                rule_item(CandyBox2ItemName.SPONGE)
            ),
            explanation="Requires that you can brew an antigrav potion to float over the top of the spikes leading to the chest, and have a way to escape"
        )
    ]
)
quest_the_hole_heart_pendant_location = CandyBox2LocationData(
    name="Hole: Top Chest Opened",
    id=3702,
    parent_region=CandyBox2Room.QUEST_THE_HOLE,
    rules=[
        CandyBox2RuleMethod(
            rule=can_jump(),
            explanation="Requires that you can jump to the chest"
        )
    ]
)
quest_the_hole_black_magic_grimoire_location = CandyBox2LocationData(
    name="Hole: Left Chest Opened",
    id=3703,
    parent_region=CandyBox2Room.QUEST_THE_HOLE,
    rules=[
        CandyBox2RuleMethod(
            rule=can_escape_hole() & rule_item(CandyBox2ItemName.SPONGE),
            explanation="Requires that you can fit in the pipe leading to the chest, and have a way to escape"
        )
    ]
)
quest_the_hole_four_chocolate_bars_location = CandyBox2LocationData(
    name="Hole: Bottom Chest Opened",
    id=3704,
    parent_region=CandyBox2Room.QUEST_THE_HOLE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_escape_hole() &
                weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the Tribal Warriors and can also escape"
        )
    ]
)

quest_the_hole_locations = [
    quest_the_hole_tribal_warrior_defeated_location,
    quest_the_hole_desert_fortress_key_location,
    quest_the_hole_heart_pendant_location,
    quest_the_hole_black_magic_grimoire_location,
    quest_the_hole_four_chocolate_bars_location,
]