from math import floor
from functools import lru_cache


TOOL_AMMO = {
    'Straight Pin': 12,
    'Threefold Pin': 10,
    'Sting Shard': 6,
    'Tacks': 5,
    'Longpin': 10,
    'Curveclaw': 8,
    'Curvesickle': 8,
    'Throwing Ring': 10,
    'Pimpillo': 4,
    'Conchcutter': 8,
    'Silkshot (Original)': 8,
    'Silkshot (Twelfth Architect)': 12,
    'Silkshot (Forge Daughter)': 15,
    "Delver's Drill": 9,
    'Cogwork Wheel': 5,
    'Cogfly': 4,
    'Rosary Cannon': 80,
    'Voltvessels': 5,
    'Flintslate': 3,
    'Snare Setter': 5,
    'Flea Brew': 3,
    'Plasmium Phial': 3,
}


def ammo_capacity(tool, pouches=0, shell_satchel=False):
    base = TOOL_AMMO[tool]
    return base + floor(base * (pouches * 0.25 + 0.5 * shell_satchel))


@lru_cache(maxsize=256)
def ammo_loadouts(tool, uses):
    if uses < 1:
        raise ValueError('Tool uses must be positive')
    if tool == 'Needle Phial':
        return ((0, False),)
    result = []
    for satchel in (False, True):
        for pouches in range(5):
            if ammo_capacity(tool, pouches, satchel) >= uses:
                if not satchel or not result or pouches < result[0][0]:
                    result.append((pouches, satchel))
                break
    return tuple(result)
