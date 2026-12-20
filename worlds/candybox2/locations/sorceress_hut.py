from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_grow_lollipops, can_farm_lollipops

sorceress_hut_lollipop_location = CandyBox2LocationData(
    name="Sorceress' Hut: Inconspicuous Lollipop",
    id=1800,
    parent_region=CandyBox2Room.SORCERESS_HUT,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once sorceress' hut is unlocked"
        )
    ]
)
sorceress_hut_beginners_grimoire_location = CandyBox2LocationData(
    name="Sorceress' Hut: Beginner's Grimoire",
    id=1801,
    parent_region=CandyBox2Room.SORCERESS_HUT,
    rules=[
        CandyBox2RuleMethod(
            rule=can_grow_lollipops(),
            explanation="Requires that enough lollipops are planted in the lollipop farm for modest production"
        )
    ]
)
sorceress_hut_advanced_grimoire_location = CandyBox2LocationData(
    name="Sorceress' Hut: Advanced Grimoire",
    id=1802,
    parent_region=CandyBox2Room.SORCERESS_HUT,
    rules=[
        CandyBox2RuleMethod(
            rule=can_grow_lollipops(),
            explanation="Requires that enough lollipops are planted in the lollipop farm for modest production"
        )
    ]
)
sorceress_hut_cauldron_location = CandyBox2LocationData(
    name="Sorceress' Hut: Cauldron",
    id=1803,
    parent_region=CandyBox2Room.SORCERESS_HUT,
    rules=[
        CandyBox2RuleMethod(
            rule=can_grow_lollipops(),
            explanation="Requires that enough lollipops are planted in the lollipop farm for modest production"
        )
    ]
)
sorceress_hut_hat_location = CandyBox2LocationData(
    name="Sorceress' Sorceress' Hut: Sorceress' Hat",
    id=1804,
    parent_region=CandyBox2Room.SORCERESS_HUT,
    rules=[
        CandyBox2RuleMethod(
            rule=can_farm_lollipops(),
            explanation="Requires that enough lollipops are planted in the lollipop farm for significant production"
        )
    ]
)

sorceress_hut_locations = [
    sorceress_hut_lollipop_location,
    sorceress_hut_beginners_grimoire_location,
    sorceress_hut_advanced_grimoire_location,
    sorceress_hut_cauldron_location,
    sorceress_hut_hat_location
]