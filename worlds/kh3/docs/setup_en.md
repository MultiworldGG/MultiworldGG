# Kingdom Hearts III setup

The KH3 client installs the mods you need and prepares your randomized run for
you. These instructions cover the Steam and Epic Games Store versions of KH3
on PC.

Start a **New Game** for each new randomized run, also called a seed. Keep the
KH3 client open and connected while you play.

## What you need

- Kingdom Hearts III on PC.
- [MultiworldGG](https://github.com/MultiworldGG/MultiworldGG/releases).
- Your room's server address and exact player name. Ask the host for these.

## 1. Open the launcher

Open the MultiworldGG Launcher and look for **KH3 Client**.

If you use Archipelago 0.6.8, get `kh3.apworld` from the maintainer or your
host, choose **Install APWorld** in the Archipelago Launcher, and restart it.

If your host asks for a settings file, open **KH3 YAML Creator** in the
launcher, choose your settings, and send them the file from **Export YAML**.

### Plan a reward at a specific check

Open **Plando → Manage placements** or click **Fixed** in the estimate bar.
Search for a check and an item in your own world, select both, then click
**Add placement** and **Apply**. Built-in rewards are read-only. Select a
placement to edit or remove it. Export your YAML or save a preset to keep it.

By default, each placement uses a copy from your item pool. **Add an extra
copy** keeps the original in the pool and can leave another item unplaced.
The estimate assumes each extra copy displaces filler. Random settings show
one sample, so the final roll can change which items and checks are available.

Tell your host to enable **item plando**. A YAML with planned rewards requires
it to generate. In **Start Generation**, the item plando switch applies to
all selected players for that run.

## 2. Prepare the game

On Linux, automatic detection checks the native Epic Games Launcher first.
You can still select a Heroic or Steam installation in **KH3 Dir**. Launch
KH3 once from the launcher that owns that copy, then close the game. If you
use Epic's AppImage, register its desktop entry or make it available as
`EpicGamesLauncher` on your PATH.

1. Close Kingdom Hearts III and open **KH3 Client** from the Archipelago Launcher.
2. In **KH3 Config**, check **KH3 Dir**. The client selects the save folder automatically.
3. Click **Patch Game** to install the required mods. Follow any prompts and wait for it to finish.

Run **Patch Game** again after updating `kh3.apworld`. Patching leaves your
vanilla saves in place. To remove the mod and seed files, close KH3 and select
**Restore Vanilla KH3**. This leaves vanilla saves, older backups and randomizer saves in place.

**Save Dir** shows **No active seed** until one seed pak is installed. Each
seed and player has its own folder. Switching runs leaves the saves in place.

- Windows uses `%LOCALAPPDATA%\KH3AP\Saves\<store>\AP_<seed>-<player>\SaveGames`.
- Linux uses `Archipelago/Saves/<store>/AP_<seed>-<player>/SaveGames` under the game directory.

The store is `steam` or `egs`. These folders are local. Steam Auto-Cloud
doesn't sync them, and Patch Game leaves your Steam Cloud setting unchanged.

## 3. Join your room and play

1. Keep KH3 closed while the client prepares the run.
2. Enter your room's server address and click **Connect**.
3. Enter your exact player name and the room password if asked.
4. Wait for the client to finish preparing your run.
5. Click **Launch KH3**, then start a **New Game** for this seed.

The client gets your player file from the room automatically. You normally
only need the address and player name from your host.

Keep the client connected before launching KH3 or loading a save. Whenever
you change runs or update the game mods, close KH3 completely and launch it
again after the client finishes.

## Continue a previous run

1. Close KH3 and disconnect the client.
2. Open **Save Manager**.
3. Click **Activate** beside the run you want to continue.
4. Reconnect, launch KH3, and load that run's save.

Save Manager remembers each run's connection details. With per-seed saves,
activating a run selects its existing folder. Right-click the active run and
choose **Open seed saves** to see its files.

## Start a different run

Close KH3 and connect to the new room. Each storefront, seed number and player
slot has its own save folder. Hosting the same seed again with the same slot
reuses that folder. You don't need to clear saves when switching seeds.

On Windows, the folders are under `%LOCALAPPDATA%\KH3AP\Saves`. On Linux,
look in `Archipelago/Saves` under the KH3 game directory. Back up your saves
before uninstalling the game or moving to a new computer. Existing saves in
Documents stay there. The client doesn't import them automatically.

## If your host gives you a player file

Use **Import Seed Pak** in Save Manager to select the file your host gave you.
It may end in `.pak`, `.apkh3`, or `.zip`. Then click **Activate** beside the
matching run and connect to your room.

The first time the installed client generates a seed pak locally, it downloads
the 223 KiB seed-template ZIP from the pinned GoA release. The client checks
its SHA-256 and extracts it automatically on Windows and Linux. Later seeds
can use the cached ZIP offline. Importing a ready-made `.pak` skips this download.

## Help with common problems

| Problem | What to do |
| --- | --- |
| KH3 Client is missing from the launcher. | Install `kh3.apworld` again and restart the launcher. |
| On Steam, KH3 crashes with “expecting 187, received 181.” when entering the data room | Close KH3 and delete the `*_0_P.*` files in `Content/Paks`, one level above `~mods`. |
| On Linux, patching asks you to start KH3 once. | Launch KH3 through Epic, Steam or Heroic, close it, and run **Patch Game** again. |
| Completed chests or challenges are not showing up. | Close KH3, run **Patch Game**, connect the client, and launch KH3 again. |
| The client says the room and your saves do not match. | Close KH3, activate the matching run in **Save Manager**, and reconnect. |

If you still need help, use **Export Debug Bundle** in **KH3 Config** and share
it with your support request, along with the error message you saw.
