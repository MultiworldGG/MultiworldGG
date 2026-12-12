"""Option for enabling weapon balance changes."""

from Options import Toggle
from worlds.rac3.constants.options import RAC3OPTION


class WeaponBalance(Toggle):
    """
    Applies the following weapon balance changes when enabled.
    --------------------------------------------------------------
    - Annihilator and Decimator (V1-V8) have 2x projectile speed.
    - N60 Storm and N90 Hurricane (V1-V8) have 2x bullet damage.
    - RYNOCIRATOR has 5x damage, including the screen wipe.
    """
    display_name = RAC3OPTION.WEAPON_BALANCE
