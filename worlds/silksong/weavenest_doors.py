from dataclasses import replace
from functools import lru_cache


def enabled(world):
    return bool(world.options.silk_heart_logic and not world.options.entrance_randomization
                and not world.options.enemy_souls)


@lru_cache(maxsize=1)
def door_pairs():
    from .room_graph import load_room_graph
    from .room_graph_logic import room_node_name

    graph = load_room_graph()
    pairs = set()
    for room in graph.authoritative_rooms:
        for port in room.transitions:
            target = graph.transition_by_id.get(port.target.port_id)
            if (port.is_compilable and target is not None
                    and ('weavenest' in room.id or 'weavenest' in target.source_node_id)
                    and any('item:needolin' in clause for clause in port.requirement.dnf)):
                pairs.add((room_node_name(port.source_node_id), room_node_name(target.source_node_id)))
    return frozenset(pairs)


def door_requirement(rule):
    from .requirements import item_count

    if 'Ancestral Art: Needolin' not in rule.all_of:
        return rule
    return replace(rule, all_of=tuple(name for name in rule.all_of if name != 'Ancestral Art: Needolin'),
                   require_any_crest=True, item_counts=(*rule.item_counts, item_count(1, 'Needolin')))


def prepare(world, graph):
    if enabled(world):
        for source, destination in door_pairs():
            if destination in graph:
                graph[destination] = tuple(door_requirement(rule) if source in rule.all_of else rule
                                           for rule in graph[destination])
    return graph


def export_world(world, slot_data):
    if not enabled(world):
        return
    from .requirements import _export_requirement_group

    graph = world._silksong_native_abstract_requirements
    for destination in sorted({destination for _, destination in door_pairs()}):
        if destination in graph:
            slot_data['abstract_requirements'][destination] = _export_requirement_group(graph[destination])
