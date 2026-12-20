from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item, has_all_chocolates, has_weapon


enchant_red_gloves_location = CandyBox2LocationData(
    name="Wishing Well: Red Enchanted Gloves",
    id=3100,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.LEATHER_GLOVES) & has_all_chocolates(),
            explanation="Requires leather gloves for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_pink_gloves_location = CandyBox2LocationData(
    name="Wishing Well: Pink Enchanted Gloves",
    id=3101,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.LEATHER_GLOVES) & has_all_chocolates(),
            explanation="Requires leather gloves for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_summoning_tribal_spear_location = CandyBox2LocationData(
    name="Wishing Well: Summoning Tribal Spear",
    id=3200,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=has_weapon(CandyBox2ItemName.TRIBAL_SPEAR) & has_all_chocolates(),
            explanation="Requires tribal spear for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_monkey_wizard_staff_location = CandyBox2LocationData(
    name="Wishing Well: Enchanted Monkey Wizard Staff",
    id=3300,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=has_weapon(CandyBox2ItemName.MONKEY_WIZARD_STAFF) & has_all_chocolates(),
            explanation="Requires monkey wizard staff for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_knight_body_armour_location = CandyBox2LocationData(
    name="Wishing Well: Enchanted Knight Body Armour",
    id=3400,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.KNIGHT_BODY_ARMOUR) & has_all_chocolates(),
            explanation="Requires knight body armour for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_jasper_crown_location = CandyBox2LocationData(
    name="Wishing Well: Octopus King Crown with Jaspers",
    id=3500,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN) & has_all_chocolates(),
            explanation="Requires octopus king crown for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_obsidian_crown_location = CandyBox2LocationData(
    name="Wishing Well: Octopus King Crown with Obsidian",
    id=3501,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN) & has_all_chocolates(),
            explanation="Requires octopus king crown for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)
enchant_giant_spoon_location = CandyBox2LocationData(
    name="Wishing Well: Giant Spoon of Doom",
    id=3600,
    parent_region=CandyBox2Room.WISHING_WELL,
    rules=[
        CandyBox2RuleMethod(
            rule=has_weapon(CandyBox2ItemName.GIANT_SPOON) & has_all_chocolates(),
            explanation="Requires giant spoon for base enchantment and all chocolates to ensure you can't spend it on the wrong thing"
        )
    ]
)

wishing_well_locations = [
    enchant_red_gloves_location,
    enchant_pink_gloves_location,
    enchant_summoning_tribal_spear_location,
    enchant_monkey_wizard_staff_location,
    enchant_knight_body_armour_location,
    enchant_jasper_crown_location,
    enchant_obsidian_crown_location,
    enchant_giant_spoon_location
]