# Size Matters: standalone skins for PCSX2

Adds all seven single-player skins (including Trash Ratchet) and all 13
multiplayer skins with secondary textures for Kangaroo and Tuxedo Ratchet to the single-player Skins menu. This is the only way to
get the multiplayer skins; no Python or PINE connection is needed to use these files.

| Disc | Patch file |
| --- | --- |
| US — SCUS-97615 | `SCUS-97615_8661F7BA.pnach` |
| Europe/Australia — SCES-55019 | `SCES-55019_FCB981D5.pnach` |
| Japan — SCPS-15120 | `SCPS-15120_9ADCF7AF.pnach` |

## Install

1. Copy the file matching your disc into PCSX2's **patches** folder. PCSX2's
   **Tools → Edit Patches** command can locate/create the patch file for your
   currently running game. If you already have a file with the same name,
   append this patch's `[All single-player and multiplayer skins]` section to
   it instead of replacing your other patches.
2. In the game's **Properties → Patches**, enable **All single-player and
   multiplayer skins**.
3. Fully restart the game, then load your normal save. Select a skin in the
   in-game Skins menu and close the menu to apply it.

Use a current PCSX2 build. These patches use the documented grouped PNACH
format and extended conditional writes:
https://pcsx2.net/docs/advanced/writing-patches/

## Use and limitations

- These patches work on their own or alongside the Archipelago client, which
  only sets the Starting Skin and never installs a skin loader of its own.
- Enable before a cold boot. A save state created before enabling the patch
  can bypass the level-loading step where it installs. Use a normal memory-card
  save instead.
- Select Default Ratchet and save before removing the patch. Fully restart
  PCSX2 after disabling it; disabling a PNACH does not undo injected code.
- Kangaroo and Tuxedo Ratchet load their secondary texture; other multiplayer skins use their primary texture.
- Multiplayer mode and alternate executable revisions are not supported.



