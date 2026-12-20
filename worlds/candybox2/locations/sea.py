from ..items import CandyBox2ItemName
from ..rules import CandyBox2RuleMethod, sea_entrance, can_beat_sharks, rule_item, can_cast, CandyBox2Castable, \
    rule_location
from ..regions import CandyBox2Room
from .structs import CandyBox2LocationData, CandyBox2DynamicLocationGenerator


sponge_location = CandyBox2LocationData(
    name="The Sea: Get Sponge",
    id=4500,
    parent_region=CandyBox2Room.QUEST_THE_SEA,
    rules=[
        CandyBox2RuleMethod(
            rule=sea_entrance(),
            explanation="Requires that you have enough stamina to survive the first bits of the sea"
        )
    ]
)
shell_powder_location = CandyBox2LocationData(
    name="The Sea: Get Shell Powder",
    id=4501,
    parent_region=CandyBox2Room.QUEST_THE_SEA,
    rules=[
        CandyBox2RuleMethod(
            rule=sea_entrance(),
            explanation="Requires that you have enough stamina to survive the first bits of the sea"
        )
    ]
)
red_fin_location = CandyBox2LocationData(
    name="The Sea: Get Red Fin",
    id=4502,
    parent_region=CandyBox2Room.QUEST_THE_SEA,
    rules=[
        CandyBox2RuleMethod(
            rule=(can_beat_sharks() & rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS)),
            explanation="Requires that you are strong enough to survive until the Red Shark spawns"
        )
    ]
)
green_fin_location = CandyBox2LocationData(
    name="The Sea: Get Green Fin",
    id=4503,
    parent_region=CandyBox2Room.QUEST_THE_SEA,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_beat_sharks() &
                can_cast(CandyBox2Castable.ERASE_MAGIC) &
                rule_item(CandyBox2ItemName.PINK_ENCHANTED_GLOVES) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS)
            ),
            explanation="Requires that you are strong enough to survive until the Green Shark spawns"
        )
    ]
)
purple_fin_location = CandyBox2LocationData(
    name="The Sea: Get Purple Fin",
    id=4504,
    parent_region=CandyBox2Room.QUEST_THE_SEA,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_beat_sharks() &
                rule_item(CandyBox2ItemName.HEART_PENDANT) &
                rule_item(CandyBox2ItemName.HEART_PLUG) &
                can_cast(CandyBox2Castable.ERASE_MAGIC) &
                rule_item(CandyBox2ItemName.PINK_ENCHANTED_GLOVES) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                rule_item(CandyBox2ItemName.UNICORN_HORN) &
                rule_item(CandyBox2ItemName.SPONGE)
            ),
            explanation="Requires that you are strong enough to survive until the Purple Shark spawns"
        )
    ]
)


class CandyBox2SeaDynamicLocation(CandyBox2DynamicLocationGenerator):
    def is_valid(self, index: int):
        if index <= 0:
            return False

        if index <= 4000:
            if index % 50 == 0:
                return True

        return False

    def location_name(self, index: int):
        return f"The Sea: Travel {index}m"

    def base_id(self):
        return 20000000

    def max_index(self):
        return 4000

    def location_rule(self, index: int):
        # Based off an initial distance of 1000m
        # Red fin appears at about 150m
        red_fin_appears_at = 1100
        # Green fin appears at about 700m
        green_fin_appears_at = 1650
        # Purple fin appears at about 2500m
        purple_fin_appears_at = 3450

        if index > (purple_fin_appears_at - green_fin_appears_at) / 2:
            return [CandyBox2RuleMethod(
                rule=rule_location(purple_fin_location),
                explanation="Requires that you are strong enough to survive until the Purple Shark spawns"
            )]
        elif index > (green_fin_appears_at - red_fin_appears_at) / 2:
            return [CandyBox2RuleMethod(
                rule=rule_location(green_fin_location),
                explanation="Requires that you are strong enough to survive until the Green Shark spawns"
            )]
        elif index > red_fin_appears_at / 2:
            return [CandyBox2RuleMethod(
                rule=rule_location(purple_fin_location),
                explanation="Requires that you are strong enough to survive until the Red Shark spawns"
            )]
        else:
            return [CandyBox2RuleMethod(
                rule=rule_location(purple_fin_location),
                explanation="Requires that you are strong enough to survive until the Purple Shark spawns"
            )]

    def parent_region(self, index: int) -> "CandyBox2Room":
        return CandyBox2Room.QUEST_THE_SEA

sea_dynamic_generator = CandyBox2SeaDynamicLocation()

sea_filler_locations = [*sea_dynamic_generator.location_data()]

sea_locations = [
    sponge_location,
    shell_powder_location,
    red_fin_location,
    green_fin_location,
    purple_fin_location,
    *sea_filler_locations
]