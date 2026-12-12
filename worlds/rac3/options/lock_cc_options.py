"""This module contains options for what part of the endgame is restricted by completion conditions"""

from Options import Toggle
from worlds.rac3.constants.options import RAC3OPTION


class LockCommandCenter(Toggle):
    """
    Determines if completing all conditions unlocks the Planet Command Center
    --------------------------------------------------------------------------------------
    No:   The Command Center Infobot is shuffled into the item pool like any other planet, so Command Center can be
          visited before the other conditions are completed
    Yes:  Completing the conditions available before Command Center unlocks its Infobot. If the Insomniac Museum
          is a goal, it is required for victory after Command Center opens.
    ---------------------------------------------------------------------------------------
    The Command Center Infobot is only locked when Dr Nefarious or the Biobliterator is a goal condition. They are
    never required to unlock it
    """
    display_name = RAC3OPTION.LOCK_CC
