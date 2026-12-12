from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from worlds.sonic_heroes import SonicHeroesWorld, SonicHeroesLocation

from .constants import *
from .logicfunctions import *
from rule_builder.rules import *
from rule_builder.options import *



def do_rule_stuff(world: SonicHeroesWorld) -> None:
    can_destroy = Has("Sword")

    world.set_rule(SonicHeroesLocation(world.player, "Location Name", 0x92920000), can_destroy)





