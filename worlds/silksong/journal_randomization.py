from __future__ import annotations

from dataclasses import replace
from functools import lru_cache

from . import boss_journal, enemy_souls

ENEMIES = tuple(dict(name=row['name'], record=row['record'], **row['journal'])
                for row in enemy_souls.CATALOGUE)
ENEMY_BY_NAME = {row['name']: row for row in ENEMIES}
CATALOGUE = (*boss_journal.CATALOGUE, *ENEMIES)
BY_LOCATION = {'Journal: ' + row['name']: row for row in CATALOGUE}
COMPLETIONS = {'Journal Completion: ' + row['name']: row for row in CATALOGUE if row['kills_required'] > 1}
BASE_ENEMY_ITEMS = {'Journal: ' + row['name']: 'Journal Entry: ' + row['name']
                    for row in ENEMIES if not row.get('append_ids')}
BASE_ENEMY_ITEMS.update({'Journal Completion: ' + row['name']: 'Journal Completion: ' + row['name']
                        for row in ENEMIES if row['kills_required'] > 1 and not row.get('append_ids')})
APPENDED_ENEMY_ITEMS = {}
for row in ENEMIES:
    if row.get('append_ids'):
        APPENDED_ENEMY_ITEMS['Journal: ' + row['name']] = 'Journal Entry: ' + row['name']
        if row['kills_required'] > 1:
            APPENDED_ENEMY_ITEMS['Journal Completion: ' + row['name']] = 'Journal Completion: ' + row['name']
ENEMY_ITEMS = {**BASE_ENEMY_ITEMS, **APPENDED_ENEMY_ITEMS}
ITEM_BY_LOCATION = {**boss_journal.ITEM_BY_LOCATION, **ENEMY_ITEMS}
ENTRY_COUNT = 'Journal Entries: 100'


def encounter(name):
    return 'Journal encounter: ' + name


def quota(name):
    return 'Journal quota: ' + name


def seen(name):
    return 'Journal seen: ' + name


def selected_locations(world):
    excluded = world._get_base_goal_excluded_location_names()
    act = int(world.get_content_scope().removeprefix('act_'))
    unavailable = boss_journal.excluded_locations(excluded, act)
    scope = world.options.journal_scope.current_key
    checks = world.options.journal_checks.current_key
    anywhere = frozenset(category for category in enemy_souls.SCOPE_CATEGORIES
                         if world.get_category_mode(category) == 'anywhere')
    omitted = frozenset({'Silk Soar'} if world.options.silk_soar_begone and act < 3 else ())
    available_enemies = frozenset(enemy_souls._scoped_enemies(act, anywhere, omitted))
    chosen = {boss_journal.JOURNAL_LOCATION}
    for row in CATALOGUE:
        enemy = row['name'] in ENEMY_BY_NAME
        if scope == ('bosses' if enemy else 'enemies'):
            continue
        if enemy and (row['act'] > act or row['name'] not in available_enemies and not row.get('extra_sources')):
            continue
        entry, completion = 'Journal: ' + row['name'], 'Journal Completion: ' + row['name']
        if entry in unavailable:
            continue
        if checks != 'completions' or row['kills_required'] == 1:
            chosen.add(entry)
        if checks != 'first_kills' and row['kills_required'] > 1 and completion not in unavailable:
            chosen.add(completion)
    return frozenset(chosen)


def excluded_locations(world):
    return frozenset(ITEM_BY_LOCATION) - selected_locations(world)


@lru_cache(maxsize=16)
def enemy_graph(names=()):
    from .requirements import req, _compiled_room_clause_requirement
    from .room_graph import RequirementMode, RequirementSpec
    from .room_graph_logic import _compile_spec
    graph = {}
    for row in ENEMIES:
        name = row['name']
        routes = enemy_souls.BY_NAME[name]['routes']
        sources = []
        repeatable = []
        for index in range(len(routes)):
            owner = f'Journal source: {name} {index + 1}'
            rules = enemy_souls.check_requirements(name, names, (index,))
            if name not in names:
                rules = tuple(replace(rule, all_of=tuple(n for n in rule.all_of
                                                       if n != enemy_souls.item_name(name))) for rule in rules)
            graph[owner] = rules
            sources.append(owner)
            if index in row['repeatable_routes']:
                repeatable.append(req(owner, crest=False))
            elif str(index) in row.get('repeatable_encounters', {}):
                repeat_owner = f'Journal repeatable source: {name} {index + 1}'
                rules = enemy_souls.check_requirements(name, names, (index,),
                    encounter_indices=tuple(row['repeatable_encounters'][str(index)]))
                if name not in names:
                    rules = tuple(replace(rule, all_of=tuple(n for n in rule.all_of
                                                           if n != enemy_souls.item_name(name))) for rule in rules)
                graph[repeat_owner] = rules
                repeatable.append(req(repeat_owner, crest=False))
        for index, source in enumerate(row.get('extra_sources', ())):
            owner = f'Journal source: {name} extra {index + 1}'
            spec = RequirementSpec('', RequirementMode.EXPRESSION,
                                   tuple(tuple(branch) for branch in source['dnf']), (), (), 0)
            graph[owner] = tuple(replace(_compiled_room_clause_requirement(clause), require_any_crest=source.get('crest', False))
                                 for clause in _compile_spec(spec, 'Room Node: ' + source['node']))
            if name in names:
                graph[owner] = tuple(replace(rule, all_of=(*rule.all_of, enemy_souls.item_name(name)))
                                     for rule in graph[owner])
            sources.append(owner)
            if index in row.get('repeatable_extra_sources', ()):
                repeatable.append(req(owner, crest=False))
        graph[encounter(name)] = tuple(req(source, crest=False) for source in sources)
        if name in enemy_souls.ACT_3_INTRO_SPECIES:
            graph[encounter(name)] += (req('Act: 3', enemy_souls.ACT_3_INTRO_EVENT, crest=False),)
        for scene, owners in row['scene_sources'].items():
            graph[encounter(name) + '@' + scene] = tuple(req(owner, crest=False) for owner in owners)
        completion = list(repeatable)
        if row.get('finite_sources'):
            distinct = []
            for index, native_source in enumerate(row['finite_sources']):
                owner = f'Journal distinct source: {name} {index + 1}'
                rules = enemy_souls.check_requirements(name, names, native_source=native_source)
                if name not in names:
                    rules = tuple(replace(rule, all_of=tuple(n for n in rule.all_of
                                                           if n != enemy_souls.item_name(name))) for rule in rules)
                graph[owner] = rules
                distinct.append(owner)
            completion.append(req(any_of=tuple(distinct), minimum_any_of=row['kills_required'], crest=False))
        elif row.get('finite_count'):
            completion.append(req(any_of=tuple(sources), minimum_any_of=row['finite_count'], crest=False))
        for event in row.get('completion_events', ()):
            completion.append(req(event, crest=False))
        for record in row.get('completion_records', ()):
            boss = next(boss for boss in boss_journal.CATALOGUE if boss['record'] == record)
            linked = req(quota(boss['name']), crest=False)
            completion.append(linked)
            graph[encounter(name)] += (linked,)
        if row['kills_required'] == 1:
            completion = [req(encounter(name), crest=False)]
        graph[quota(name)] = tuple(completion)
    return graph


def base_graph(requirements):
    from .requirements import req
    graph = dict(enemy_graph())
    for row in boss_journal.CATALOGUE:
        name = row['name']
        graph[encounter(name)] = requirements['Journal: ' + name]
        graph[quota(name)] = requirements.get('Journal Completion: ' + name, graph[encounter(name)])
    for row in CATALOGUE:
        graph[seen(row['name'])] = (req(encounter(row['name']), crest=False),)
    graph[ENTRY_COUNT] = (req(any_of=tuple(seen(row['name']) for row in CATALOGUE), minimum_any_of=100, crest=False),)
    graph['Event: Bugs of Pharloom Completed'] = (req(ENTRY_COUNT,
        'Room Node: greymoor/greymoor-halfway-home#room', crest=False),)
    return graph


def base_requirements():
    from .requirements import req
    return {**{name: (req(encounter(row['name']), crest=False),) for name, row in BY_LOCATION.items()
               if row['name'] in ENEMY_BY_NAME},
            **{name: (req(quota(row['name']), crest=False),) for name, row in COMPLETIONS.items()
               if row['name'] in ENEMY_BY_NAME}}


def prepare_world(world, graph):
    from .requirements import req, REQUIREMENTS
    from .progression_shuffle import world_location_requirements
    from .npc_souls import gate_location
    result = dict(graph)
    result.update(enemy_graph(tuple(enemy_souls.enabled_enemies(world))))
    excluded = world._get_base_goal_excluded_location_names()
    unavailable = boss_journal.excluded_locations(excluded, int(world.get_content_scope().removeprefix('act_')))
    unknown = world.get_logic_unknown_locations()
    randomized = selected_locations(world) if world.get_category_mode('Journal') != 'vanilla' else frozenset()
    for row in boss_journal.CATALOGUE:
        name = row['name']
        result[encounter(name)] = world_location_requirements(world, 'Journal: ' + name)
        result[quota(name)] = world_location_requirements(world,
            ('Journal Completion: ' if row['kills_required'] > 1 else 'Journal: ') + name)
        if 'Journal: ' + name in unavailable or 'Journal: ' + name in unknown:
            result[encounter(name)] = ()
        if 'Journal Completion: ' + name in unavailable or 'Journal Completion: ' + name in unknown:
            result[quota(name)] = ()
    for row in CATALOGUE:
        name = row['name']
        result[seen(name)] = (req(encounter(name), crest=False),)
    book = (req(boss_journal.JOURNAL, crest=False),) if randomized else gate_location(
        world, boss_journal.JOURNAL_LOCATION, REQUIREMENTS[boss_journal.JOURNAL_LOCATION])
    result['Event: Bugs of Pharloom Completed'] = tuple(replace(rule, all_of=(*rule.all_of, ENTRY_COUNT))
                                                       for rule in book)
    return result
