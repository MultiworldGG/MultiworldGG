from __future__ import annotations

import json
import pkgutil
from dataclasses import replace

from Options import OptionError
from .locations import canonicalize_location_name

CATALOGUE = tuple(json.loads(pkgutil.get_data(__package__, 'npc_souls.json')))
for row in CATALOGUE:
    row['checks'] = [canonicalize_location_name(name) for name in row['checks']]
    if 'alternatives' in row:
        row['alternatives'] = {canonicalize_location_name(name): rules for name, rules in row['alternatives'].items()}
    if 'act_3_fallbacks' in row:
        row['act_3_fallbacks'] = [canonicalize_location_name(name) for name in row['act_3_fallbacks']]
BY_NAME = {row['name']: row for row in CATALOGUE}

SHUFFLED_TURN_INS = {
    'Wish: Bone Bottom Repairs': 'Flick',
    'Wish: A Lifesaving Bridge': 'Flick',
    'Wish: An Icon of Hope': 'Flick',
    'Wish: Building Up Songclave': 'Caretaker',
    'Wish: Strengthening Songclave': 'Caretaker',
    'Wish: Fine Pins': 'Caretaker',
    'Wish: Cloaks of the Choir': 'Sherma',
}
SHUFFLED_FOLLOWUPS = {
    'Room Event: event:mapper/reviewed:bone-bottom-bridge-constructed': 'Flick',
    'Room Event: event:mapper/reviewed:bone-bottom-statue-constructed': 'Flick',
}


def needs_soul(world, npc, name, field):
    moved = SHUFFLED_TURN_INS if field == 'checks' else SHUFFLED_FOLLOWUPS
    return not (world.options.shuffle_wish_offers and moved.get(name) == npc)


def item_name(npc):
    return BY_NAME[npc].get('item', 'Soul of ' + npc)


def soul_requirement(world, npc):
    from .boss_souls import SETH_SOUL, progressive_seth
    return (SETH_SOUL, 2) if npc == "Seth" and progressive_seth(world) else (item_name(npc), 1)


def enabled_npcs(world):
    if not world.options.npc_souls:
        return ()
    passthrough = getattr(world.multiworld, 're_gen_passthrough', {}).get(world.game)
    if passthrough is not None:
        validate_slot_data(passthrough)
        return tuple(passthrough.get('npc_soul_npcs', ()))
    act = int(world.get_content_scope().removeprefix("act_"))
    mode = 'steel_soul' if world.is_steel_soul() else 'classic'
    return tuple(row["name"] for row in CATALOGUE
                 if not row.get("legacy") and row.get("act", 1) <= act
                 and row.get('game_mode', mode) == mode)


def validate_slot_data(data):
    names = data.get('npc_soul_npcs', [])
    if (not isinstance(names, list) or any(not isinstance(n, str) for n in names)
            or len(set(names)) != len(names) or any(n not in BY_NAME for n in names)):
        raise ValueError('Unsupported NPC Souls configuration.')
    if names and not data.get('npc_souls', False):
        raise ValueError('NPC Souls setting does not match its enabled NPCs.')
    if data.get('npc_souls', False) and 'npc_soul_npcs' not in data:
        raise ValueError('NPC Souls configuration is missing.')


def location_gate(world, name):
    from rule_builder.rules import CanReachRegion, Has
    from .room_graph_logic import native_region_name
    result = None
    for npc in enabled_npcs(world):
        if name not in BY_NAME[npc]['checks'] or not needs_soul(world, npc, name, 'checks'):
            continue
        soul, count = soul_requirement(world, npc)
        rule = Has(soul, count)
        if name in BY_NAME[npc].get('act_3_fallbacks', ()):
            rule = rule | CanReachRegion(native_region_name('Act: 3'))
        result = rule if result is None else result & rule
    return result


def gate(world, name, rules, field):
    npcs = tuple(npc for npc in enabled_npcs(world)
                 if name in BY_NAME[npc][field] and needs_soul(world, npc, name, field))
    if not npcs:
        return rules
    result = []
    for rule in rules:
        from .requirements import item_count
        souls = tuple(soul_requirement(world, npc) for npc in npcs if not (
            'Act: 3' in rule.all_of and name in BY_NAME[npc].get('act_3_fallbacks', ())))
        result.append(replace(rule,
            all_of=tuple(dict.fromkeys((*rule.all_of, *(soul for soul, count in souls if count == 1)))),
            item_counts=tuple(dict.fromkeys((*rule.item_counts,
                *(item_count(count, soul) for soul, count in souls if count > 1))))))
    return tuple(result)


def gate_location(world, name, rules):
    from .requirements import req
    alternatives = tuple(req(event, crest=False) for npc in enabled_npcs(world)
                         for event in BY_NAME[npc].get('alternatives', {}).get(name, ()))
    return alternatives or gate(world, name, rules, 'checks')


def gate_graph(world, graph):
    if not enabled_npcs(world):
        return graph
    missing = {name for npc in enabled_npcs(world) for name in BY_NAME[npc]['events']} - graph.keys()
    if missing:
        raise OptionError('NPC Souls is missing mapped interaction events: ' + ', '.join(sorted(missing)))
    return {name: gate(world, name, rules, 'events') for name, rules in graph.items()}


def pool_entries(world):
    from .items import ItemPoolEntry
    return tuple(ItemPoolEntry(soul_requirement(world, npc)[0], 'NpcSoul')
                 for npc in enabled_npcs(world))


def export_world(world, slot_data):
    npcs = enabled_npcs(world)
    slot_data['npc_souls'] = bool(world.options.npc_souls)
    slot_data['npc_soul_npcs'] = list(npcs)
    if not npcs:
        return
    from .requirements import _export_requirement_group, LOGIC_UNKNOWN_LOCATIONS
    unknown = world.get_logic_unknown_locations() - world.get_goal_excluded_location_names()
    affected = {name for npc in npcs for name in (*BY_NAME[npc]['checks'], *BY_NAME[npc].get('alternatives', {}))}
    overrides = location_overrides(world, world._progression_location_rules)
    for name in affected:
        if name in slot_data['requirements']:
            rules = overrides[name]
            group = _export_requirement_group(rules)
            if name in unknown or name in LOGIC_UNKNOWN_LOCATIONS:
                group['logic_unknown'] = True
            slot_data['requirements'][name] = group
    for npc in npcs:
        for name in BY_NAME[npc]['events']:
            slot_data['abstract_requirements'][name] = _export_requirement_group(
                world._silksong_native_abstract_requirements[name])


def location_overrides(world, rules):
    from .requirements import get_location_requirements, REQUIREMENTS
    result = dict(rules)
    for npc in enabled_npcs(world):
        for name in (*BY_NAME[npc]['checks'], *BY_NAME[npc].get('alternatives', {})):
            original = rules.get(name)
            if original is None:
                original = get_location_requirements(name) if name in REQUIREMENTS else ()
            result[name] = gate_location(world, name, original)
    return result


def gate_wishes(world, wishes):
    result = []
    for wish in wishes:
        task = wish.task
        for location in wish.locations:
            task = gate_location(world, location, task)
        result.append(replace(wish, task=task))
    return tuple(result)
