from pathlib import Path

from Utils import messagebox
from worlds.LauncherComponents import Component, SuffixIdentifier, Type, components

ICON_PATCH_MD5 = "df10b4ec0fb03b922585318e8dce4664"
VANILLA_MENU_ASSET_MD5 = "d0f534a0c181055d1ac94ea1aae784ea"
PATCHED_MENU_ASSET_MD5 = "345668f031755f3f3b03a9fec7110e2f"

SFX_PATCH_MD5 = "89741f1de9570545dbd981f2681771c5"
VANILLA_SFX_ASSET_MD5 = "44628167aff2f4b2f299f70684080dd0"
PATCHED_SFX_ASSET_MD5 = "7ca4106db176f3eb0c835f0fb2d2baa9"

def check_hash(path: Path | str, hash: str) -> bool:
  from hashlib import md5

  with open(path, "rb") as f:
    file_hash = md5(f.read()).hexdigest()
  return file_hash == hash

def patch(*args: list[str]) -> None:
  from . import DSRWorld
  import shutil

  try:
    game_exe: str = DSRWorld.settings.exe_path
  except:
    messagebox("Invalid Game", "Selected file did not match known Dark Souls Remastered executable.")
    return

  menu_asset_path = Path(game_exe).parent.joinpath('menu', 'menu_0.tpf.dcx')
  menu_backup_path = Path(game_exe).parent.joinpath('menu', 'menu_0.tpf.dcx.apbak')

  sfx_asset_path = Path(game_exe).parent.joinpath('sfx', 'FRPG_SfxBnd_CommonEffects.ffxbnd.dcx')
  sfx_backup_path = Path(game_exe).parent.joinpath('sfx', 'FRPG_SfxBnd_CommonEffects.ffxbnd.dcx.apbak')

  if len(args) == 1:
    # Patching
    import bsdiff4

    patch_path = args[0]

    if check_hash(patch_path, ICON_PATCH_MD5):
      relevant_asset_path = menu_asset_path
      relevant_backup_path = menu_backup_path
      relevant_vanilla_asset_md5 = VANILLA_MENU_ASSET_MD5
    elif check_hash(patch_path, SFX_PATCH_MD5):
      relevant_asset_path = sfx_asset_path
      relevant_backup_path = sfx_backup_path
      relevant_vanilla_asset_md5 = VANILLA_SFX_ASSET_MD5
    else:
      messagebox("Invalid Patch", "Not a recognized patch file for Dark Souls Remastered.", True)
      return

    if check_hash(relevant_asset_path, PATCHED_MENU_ASSET_MD5):
      messagebox("Nothing to do", "The game has already been patched.")
      return

    if not check_hash(relevant_asset_path, relevant_vanilla_asset_md5):
      messagebox("Unable to patch", 
                 """
                 The assets had been modified by an external source.
                 
                 Patching is not possible.
                 Consider restoring the vanilla game files via 'Properties -> Installed Files -> Verify integrity of game files' on Steam.
                 """, True)
      return

    if not relevant_backup_path.exists() or not check_hash(relevant_backup_path, relevant_vanilla_asset_md5):
      shutil.copyfile(relevant_asset_path, relevant_backup_path)

    bsdiff4.file_patch_inplace(relevant_asset_path, patch_path)

    messagebox("Success", "Dark Souls Remastered has been patched succesfully!")
    
  else:
    # Reverting
    import os

    if check_hash(menu_asset_path, VANILLA_MENU_ASSET_MD5) and check_hash(sfx_asset_path, VANILLA_SFX_ASSET_MD5):
      messagebox("Nothing to revert", "The game has not been patched yet.")
      return

    # Run Icon unpatch if relevant
    if not check_hash(menu_asset_path, VANILLA_MENU_ASSET_MD5):
      if not menu_backup_path.exists() or not check_hash(menu_backup_path, VANILLA_MENU_ASSET_MD5):
        messagebox("Unable to revert patch",
                   """
                   The backup is not present and/or corrupted.
  
                   Restore the vanilla game files via 'Properties -> Installed Files -> Verify integrity of game files' on Steam instead.
                   """, True)
        return

      shutil.copyfile(menu_backup_path, menu_asset_path)
      os.remove(menu_backup_path)

      messagebox("Success", "The Dark Souls Remastered Icon patch has been reverted.")


    # Run SFX unpatch if relevant
    if not check_hash(sfx_asset_path, VANILLA_SFX_ASSET_MD5):
      if not sfx_backup_path.exists() or not check_hash(sfx_backup_path, VANILLA_SFX_ASSET_MD5):
        messagebox("Unable to revert patch",
                   """
                   The backup is not present and/or corrupted.
  
                   Restore the vanilla game files via 'Properties -> Installed Files -> Verify integrity of game files' on Steam instead.
                   """, True)
        return

      shutil.copyfile(sfx_backup_path, sfx_asset_path)
      os.remove(sfx_backup_path)

      messagebox("Success", "The Dark Souls Remastered Pickup Colors patch has been reverted.")


components.append(
    Component(
        "Revert DSR Patch",
        func=patch,
        game_name="Dark Souls Remastered",
        component_type=Type.CLIENT,
        file_identifier=SuffixIdentifier(".apdsr")
    )
)
