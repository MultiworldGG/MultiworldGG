# Ratchet & Clank: Size Matters MultiworldGG Setup Guide

## Requirements

The following are required in order to play Ratchet & Clank: Size Matters in MultiworldGG

- Installed the latest version of [MultiworldGG](https://github.com/MultiworldGG/MultiworldGG/releases)
- The latest version of the Ratchet & Clank: Size Matters apworld (ships with MultiworldGG)
- [PCSX2 emulator](https://pcsx2.net/downloads/) (2.x or later recommended for the required PINE support)
- A copy of **Ratchet & Clank: Size Matters** - US (`SCUS-97615`), EU (`SCES-55019`), or JP (`SCPS-15120`).
---

## Enabling PINE in PCSX2

PINE is the memory interface the client uses to communicate with the emulator.

1. Open PCSX2.
2. Go to **Settings → General Settings** (or **Tools → Settings** depending on your version).
3. Find the **PINE** section and enable it. Leave the slot/port at the default value unless you have a specific reason to change it.
4. Restart PCSX2 if prompted.

---
## Configuring your YAML file

### What is a YAML file and why do I need one?

Your YAML file contains a set of configuration options which provide the generator with information about how it should
generate your game. Each player of a multiworld will provide their own YAML file. This setup allows each player to enjoy
an experience customized for their taste, and different players in the same multiworld can all have different options.

### Where do I get a YAML file?


You can use the "Options Creator" (a GUI tool in the MultiworldGG Launcher) to customize your options and export your YAML file. You can also use the "Generate Template Options" feature if you prefer editing your YAML in a text editor. Both tools are available in the MultiworldGG Launcher.

---
## Setting up your Multiworld
### Hosting your MultiWorld

This section is for players who want to host a solo or multiplayer game.

1. Collect YAML files from all participating players.
    - In the MultiworldGG Launcher, select "Browse Files" and open the `Players` folder.
    - Place each player's YAML file into the `Players` folder.

2. In the MultiworldGG Launcher, select "Generate" to create your multiworld.
    - The generated zip file will appear in the `output` folder.

3. To host online, upload the zip file from the `output` folder to the [MultiworldGG Website](/uploads).
    - To host locally, select "Host" in the MultiworldGG Launcher and choose the zip file from the `output` folder.

### Starting a Game

1. Launch the **R&C: Size Matters Client** from the MultiworldGG launcher.
2. Connect to your MultiworldGG server with your slot name.
3. In PCSX2, load the game and wait at the **main menu** for the client to connect. The same client automatically selects the address map from the disc serial.
4. With Random Starting Planet enabled, wait for the client's **Ready to start a new game** message before selecting **New Game**. The frontend patch starts the new save directly on the selected planet, without first loading Pokitaru.
5. With Random Starting Planet off (or Pokitaru selected), start a **New Game** normally on Pokitaru.


> **Important:** Always start from a New Game at the beginning of a seed. Loading a save from a previous run will cause inventory and location state to be out of sync. To continue an ongoing session, simply reconnect to the same MultiworldGG connection address and load the save file you used for that session.

---

## Client Commands

The weapon/gadget array's memory location is resolved directly from the loaded planet, not scanned — no manual step needed there. The following commands are available in the client console:

| Command | Description |
|---------|-------------|
| `/connect_rac5` | Attempt to connect the client to PCSX2. The client also retries automatically. |
| `/force_sync` | Force the player's in-game state to match what was received from MultiworldGG. |
| `/states` | Print every active internal state — useful when reporting a bug. |
| `/rac5_info` | Print the current slot options plus every active state's repr. |
| `/goal` | Show each selected goal as completed or incomplete. Pick and Mix also shows the completed/total goal count. |
| `/vendor_refresh` | Force-rewrite the vendor's item list immediately, instead of waiting for the next menu open/close. |
| `/skin <name>` | Set Ratchet's skin, e.g. `/skin pirate`, `/skin trash`, or an id 0-6. Applies on the next planet load. |
| `/apicon [style]` | Choose the Archipelago icon shown on vendor items: `original`, `purple`, `grey`, or `blue`. No argument prints the current style. |
| `/debug` | Toggle verbose per-tick state-change logging in the client console. |
| `/spawn_ghost` | Spawn a static ghost clone of yourself at your current position - debug tool. |
| `/deathlink [on\|off\|toggle]` | Set Death Link, toggle it, or show its status with no argument. |
| `/ammolink [on\|off\|toggle]` | Set Ammo Link, toggle it, or show its status with no argument. |
| `/ringlink [on\|off\|toggle]` | Set Ring Link, toggle it, or show its status with no argument. |
| `/ringlink_base_multiplier [100-10000]` | Set the bolts per ring for this session, or show it with no argument. |
| `/traplink [on\|off\|toggle]` | Set Trap Link, toggle it, or show its status with no argument. |
| `/ghostlink [on\|off\|toggle]` | Set Ghost Link, toggle it, or show its status with no argument. |

YAML link options set the initial state on connection. The commands above can toggle those links for the current session.

## Poptracker
SomeLazyGamer did a fantastic job on the poptracker and if you use poptracker make sure to check it out [link](https://github.com/SomeLazyGamer/RaC-5-SM-AP-Poptracker)

---
## Optional Balance Patch

Set `balance_patch: true` in your player YAML to enable, this is taken from UsernameCiphers Balance patch none of it was done by me i just used his changes into the patch for EU, US and JP aswel. Check out his original patch here he did a great job on it and deserves all the credit. [link](https://github.com/usernamecipher/size-matters-update)


## Troubleshooting

**Client says "Connected to the wrong game"**
Make sure you are running a recognized serial: `SCUS-97615` (US), `SCES-55019` (EU), or `SCPS-15120` (JP). Restart the client after updating so it loads the regional detection code.

**Weapons are not appearing after receiving items**
Use `/force_sync` in the client console to re-apply everything received so far.

**Multiplayer skins** are not part of the client. To use them, install the standalone skins patch from the `standalone_skins` folder (US, EU and JP); see its README. Pick the skin in the in-game Skins menu and the client will keep it.

**Vendor purchases are not registering**
Make sure you are standing at a vendor on a planet that has vendor locations. Purchases are detected when you buy from the vendor menu - the client needs to be connected before you open the menu.

**Ratchet's model is invisible after a planet load (Starting Skin set to anything other than Default)**
Open the in-game Skins menu and close it again to reload the skin.

**If you need further help**, join the [Archipelago Discord](https://discord.gg/archipelago) and visit the `[PSP/PS2] Ratchet & Clank Size Matters` thread in the `future-game-design` forum channel.
