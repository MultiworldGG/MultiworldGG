"""Movement-accessible checks before the Citadel."""

from collections import Counter, deque

from . import requirements as logic
from .act1_scope import (
    ACT_ONE_EXCLUDED_LOCATION_NAMES,
    _POST_ACT_ONE_ROOM_GRAPH_LOCATION_NAMES,
    get_act_one_excluded_location_names,
)
from .act2_scope import ACT_TWO_EXCLUDED_LOCATION_NAMES
from .items import get_vanilla_reward_name
from .locations import (
    INDIVIDUAL_RELIC_ITEM_BY_TURN_IN_LOCATION,
    PAIRED_LOCATION_CATEGORIES,
    canonicalize_location_name,
    location_data_table,
)


def restored_locations(category_modes, starting_crest, starting_items=(), silk_soar_begone=False, **options):
    excluded = get_act_one_excluded_location_names(starting_crest_item=starting_crest)
    protected = {canonicalize_location_name(name) for name in ACT_TWO_EXCLUDED_LOCATION_NAMES}
    protected.discard("Far Fields - Deep Entrance -Queen's Pearls of Hero")
    protected.discard('Crow bell')
    candidates = (ACT_ONE_EXCLUDED_LOCATION_NAMES & logic.ROOM_GRAPH_CANONICAL_CHECK_NAMES
                  - protected - _POST_ACT_ONE_ROOM_GRAPH_LOCATION_NAMES)
    candidates = {name for name in candidates if name == 'Crow bell' or location_data_table[name].category not in {
        'Quest', 'Memento', 'Soul', 'OldHeart', 'Everbloom', 'Farsight', 'Bellhome', 'Materium',
    }}
    rewards = {name: get_vanilla_reward_name(name, data.category)
               for name, data in location_data_table.items() if data.category in PAIRED_LOCATION_CATEGORIES}
    available = Counter(reward for name, reward in rewards.items() if name not in excluded)
    for name, count in dict(starting_items).items():
        available[name] = max(available[name], count)
    available[starting_crest] = 1
    if category_modes.get('MajorKey') == 'anywhere':
        available['Craw Summons'] = max(available['Craw Summons'], 1)
    if category_modes.get('Skill') == 'anywhere':
        for name, reward in rewards.items():
            if location_data_table[name].category == 'Skill':
                available[reward] = max(available[reward], 1)
    if silk_soar_begone:
        available['Silk Soar'] = 0

    split_dash = options.pop('split_dash_and_sprint', False)
    if split_dash and available['Swift Step']:
        available['Progressive Swift Step'] = 2
    for ability in ('Ledge Grab', 'Swim'):
        if options.get('randomize_' + ability.lower().replace(' ', '_')):
            available[ability] = 1
    for ability in options.get('directional_abilities', ()):
        if available[ability] or ability == 'Dash' and available['Swift Step']:
            for side in ('Left', 'Right'):
                available[f'{ability} ({side})'] = 1
            if ability == 'Dash':
                available['Sprint'] = 1
    scuttlebrace = options.pop('scuttlebrace_logic_enabled', True)
    graph = logic.get_abstract_requirements(**options)
    blocked = {'Act: 2', 'Act: 3', 'Event: Act 2 Started', 'Event: Act 3 Started'}
    blocked.update(name for name in graph if name.startswith(tuple('Room Node: ' + area + '/' for area in (
        'choral-chambers', 'cogwork-core', 'underworks', 'grand-gate',
        'whispering-vaults', 'whiteward', 'high-halls', 'memorium',
    ))))
    plan = logic._compile_abstract_worklist_plan(tuple(graph.items()))
    dependencies = logic.get_logic_item_dependencies(split_dash)
    restored = set()
    while True:
        values = dict.fromkeys(graph, False)
        def count(name):
            return available[logic.clean_item_display_name(name)]
        def has(name):
            return count(name) > 0
        crest = any(has(name) for name in logic.CREST_ITEMS)
        spear = has('Silkspear') and any(has(name) for name in logic.NON_ARCHITECT_CREST_ITEMS)
        def satisfied(rule):
            return logic._satisfies_requirement_with_values(
                rule, values, has, count, crest, spear, dependencies,
                scuttlebrace_logic_enabled=scuttlebrace)
        pending = deque(graph)
        queued = set(graph)
        while pending:
            name = pending.popleft()
            queued.remove(name)
            if name in blocked or values[name] or not any(satisfied(rule) for rule in graph[name]):
                continue
            values[name] = True
            for owner in plan.dependents_by_requirement.get(name, ()):
                if not values[owner] and owner not in queued:
                    pending.append(owner)
                    queued.add(owner)
        reached = {name for name in candidates - restored
                   if any(satisfied(rule) for rule in logic.get_location_requirements(name))}
        if not reached:
            break
        restored.update(reached)
        added = Counter(rewards[name] for name in reached if name in rewards)
        if category_modes.get('Skill') == 'anywhere':
            for name in reached:
                if location_data_table[name].category == 'Skill':
                    added.pop(rewards[name], None)
        available.update(added)
        if not added:
            break
    restored.update(name for name, reward in INDIVIDUAL_RELIC_ITEM_BY_TURN_IN_LOCATION.items()
                    if name not in _POST_ACT_ONE_ROOM_GRAPH_LOCATION_NAMES
                    and any(rewards.get(source) == reward for source in restored))
    return frozenset(restored)
