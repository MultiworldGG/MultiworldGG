from dataclasses import replace

from ..requirements import (
    EQUIPPED_SILK_SKILL_REQUIREMENTS,
    USABLE_SCUTTLEBRACE_REQUIREMENT,
    USABLE_SHARPDART_REQUIREMENT,
    req,
    technique_requirement_overrides,
)


TRICKS_ITEM = 'Tracker: Tricks outside your logic'
DIFFICULTIES = ('None', 'Easy', 'Moderate', 'Difficult', 'CBT')
TECHNIQUES = {
    'Smart Tool Usage': 'smart_tool_usage_logic',
    'Smart Skill Usage': 'smart_skill_usage_logic',
    'Silk Skill Stall': 'silk_skill_stall_logic',
    'Silk Soar Cancel': 'silk_soar_cancel_logic',
    'Shaman Scuttle Slide': 'shaman_scuttle_slide_logic',
    'Voltvessel Water Pogo': 'voltvessel_water_pogo',
    'Heal Stall': 'heal_stall_logic',
    'Damage Boost': 'damage_boost_logic',
    'Hazard Respawn': 'hazard_respawn_logic',
    'Scuttlebrace': 'scuttlebrace_logic',
    'Crest Pogo': 'crest_pogo_logic',
    'Naked Pogo': 'naked_pogo_logic',
    'Needle Strike': 'needle_strike_logic',
    'Enemy Pogo': 'enemy_pogo_logic',
    'Drill Crystal Pogo': 'drill_crystal_pogo_logic',
    'Flea Brew Stall': 'red_tool_stall_logic',
    'Flintslate Stall': 'red_tool_stall_logic',
    'Plasmium Phial Stall': 'red_tool_stall_logic',
    'Voltvessels Stall': 'red_tool_stall_logic',
    "Delver's Drill Stall": 'red_tool_stall_logic',
    'Silkshot (Original) Stall': 'red_tool_stall_logic',
}


def is_tracker(world):
    return bool(getattr(world.multiworld, 'generation_is_fake', False))


def trick_rules(world, requirements):
    result = {}

    def allow(name, alternatives, label, selected):
        if name not in requirements or not alternatives:
            return
        result[name] = (alternatives, f'Outside your logic. Needs {label}. Your setting: {selected}.')

    techniques = technique_requirement_overrides(4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4)
    for technique, option in TECHNIQUES.items():
        selected = int(getattr(world.options, option).value)
        for tier in range(selected + 1, 5):
            name = f'Technique: {technique} {tier}'
            allow(name, techniques[name], f'{DIFFICULTIES[tier]} {technique}', DIFFICULTIES[selected])

    selected = int(world.options.platforming_capability.value)
    for tier, label in ((1, 'Proficient Movement'), (2, 'Elite Ball Knowledge')):
        if selected < tier:
            allow('Option: ' + label, (req(crest=False),), label,
                  ('Normal', 'Proficient Movement', 'Elite Ball Knowledge')[selected])
    if not world.options.flea_brew_jump_logic:
        allow('Option: Flea Brew Jump Logic', (req(crest=False),), 'Flea Brew Jump', 'Off')
    if not world.options.sharpdart_logic:
        allow(USABLE_SHARPDART_REQUIREMENT,
              EQUIPPED_SILK_SKILL_REQUIREMENTS[USABLE_SHARPDART_REQUIREMENT], 'Sharpdart', 'Off')
    if not world.options.scuttlebrace_logic:
        allow(USABLE_SCUTTLEBRACE_REQUIREMENT,
              requirements[USABLE_SCUTTLEBRACE_REQUIREMENT], 'Scuttlebrace', 'None')
    return result


def apply_trick_rules(world, requirements):
    if not is_tracker(world):
        return
    descriptions = world._tracker_tricks = {}
    for name, (alternatives, description) in trick_rules(world, requirements).items():
        requirements[name] = tuple(
            replace(rule, all_of=(*rule.all_of, TRICKS_ITEM)) for rule in alternatives
        )
        descriptions[name] = description


def export_map_tricks(world, slot_data):
    from ..requirements import _export_requirement_group
    rules = trick_rules(world, world._silksong_native_abstract_requirements)
    slot_data['map_tricks'] = {
        'requirements': {name: _export_requirement_group(alternatives)
                         for name, (alternatives, _) in rules.items()},
        'descriptions': {name: description for name, (_, description) in rules.items()},
    }
    if not world.options.scuttlebrace_logic:
        slot_data['abstract_requirements'][USABLE_SCUTTLEBRACE_REQUIREMENT] = {'alternatives': []}
