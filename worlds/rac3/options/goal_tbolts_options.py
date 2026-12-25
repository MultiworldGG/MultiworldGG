"""This module contains options for how many titanium bolts are required to goal"""

from Options import Range
from worlds.rac3.constants.options import RAC3OPTION


class GoalTbolts(Range):
    """
    Determines how many Titanium Bolts (Archipelago Item, not locations) are required to goal, 0 - 40
    A goal of 0 keeps Titanium Bolt items out of the pool without disabling their locations.
    If Titanium Bolts are not randomized, the Titanium Bolts picked up in game are counted instead
    While Command Center is locked, the vanilla target is capped at 39. Randomized Titanium Bolts can still require 40.
    """

    display_name = RAC3OPTION.GOAL_TBOLTS
    range_start = 0
    range_end = 40
    default = 0
