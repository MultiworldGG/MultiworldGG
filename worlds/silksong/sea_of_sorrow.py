import json
from importlib.resources import files

from Options import OptionError


CATALOGUE = json.loads(files(__package__).joinpath('sea_of_sorrow.json').read_text(encoding='utf-8'))
ITEMS = {row['name']: row for row in CATALOGUE['items']}
FISH = {row['location']: row for row in CATALOGUE['fish']}
FISHING_GROUPS = frozenset(CATALOGUE['fishing_groups'])
CONTENT_MAPPED = False
SEAFARER_ITEM = 'Progressive Seafarer Crest'


def fish_for_group(group, lure):
    if group not in FISHING_GROUPS:
        raise KeyError('Unknown fishing group: ' + group)
    if lure not in (0, 1, 2):
        raise ValueError('Unknown linecaster lure: ' + str(lure))
    return frozenset(name for name, fish in FISH.items()
                     if any(catch['group'] == group and catch['weight'] > 0
                            and catch['lure'] in (-1, lure) for catch in fish['catches']))


def validate_item(name):
    if not CONTENT_MAPPED and name in ITEMS and name != SEAFARER_ITEM:
        raise OptionError('Sea of Sorrow items are not available in seeds yet. Their routes are still being mapped.')


def validate_options(options):
    if CONTENT_MAPPED:
        return
    if options.include_sea_of_sorrow:
        raise OptionError('Sea of Sorrow is not available yet. Set include_sea_of_sorrow to false.')
    if options.fish_sanity:
        raise OptionError('Fish-sanity is not available yet. Fishing routes are still being mapped.')
    requested = set(options.start_inventory.value) | set(options.start_inventory_from_pool.value)
    if requested & (ITEMS.keys() - {SEAFARER_ITEM}):
        raise OptionError('Sea of Sorrow items are not available in seeds yet. Their routes are still being mapped.')
