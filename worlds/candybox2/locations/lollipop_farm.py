from .structs import CandyBox2DynamicLocationGenerator
from ..regions import CandyBox2Room
from ..rules import CandyBox2RuleMethod, HasCount, RuleCountInequality, can_grow_lollipops, can_farm_lollipops

class CandyBox2LollipopFarmDynamicLocation(CandyBox2DynamicLocationGenerator):
    def is_valid(self, index: int):
        if index <= 0:
            return False

        if index <= 100:
            return True

        if index <= 100000:
            if index % 1000 == 0:
                return True

        return False

    def location_name(self, index: int):
        return f"Lollipop Farm: Planted {index} Lollipops"

    def base_id(self):
        return 10000000

    def max_index(self):
        return 100000

    def location_rule(self, index: int):
        if index < 9:
            return [CandyBox2RuleMethod(
                rule=HasCount("lollipop", index, RuleCountInequality.GREATER_THAN_OR_EQUAL_TO),
                explanation="Requires at least this many lollipops to be planted"
            )]

        if index <= 100:
            return [CandyBox2RuleMethod(
                rule=can_grow_lollipops(),
                explanation="Requires that enough lollipops are planted in the lollipop farm for modest production"
            )]

        return [CandyBox2RuleMethod(
            rule=can_farm_lollipops(),
            explanation="Requires that enough lollipops are planted in the lollipop farm for significant production"
        )]

    def parent_region(self, index: int) -> "CandyBox2Room":
        return CandyBox2Room.LOLLIPOP_FARM

lollipop_farm_dynamic_generator = CandyBox2LollipopFarmDynamicLocation()

lollipop_farm_filler_locations = [*lollipop_farm_dynamic_generator.location_data()]

lollipop_farm_locations = [
    *lollipop_farm_filler_locations
]