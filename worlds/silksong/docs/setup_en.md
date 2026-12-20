# Silksong MultiworldGG Randomizer

> **Sea of Sorrow is currently unsupported.** Follow the [downpatching instructions](#downpatching) to play on version 1.0.30000.

An AP/MultiworldGG randomizer for *Hollow Knight: Silksong*.

It randomizes Silksong checks and items into a MultiworldGG multiworld, allowing several players to share item progression across supported games. The randomizer includes progression items, useful items, filler, and traps, with in-game map and item feedback to help track the run.

This project is currently being tested and improved. Expect occasional bugs or logic changes between releases.

## Table of Contents

- [Table of Contents](#table-of-contents)
- [What is randomized?](#what-is-randomized)
- [Requirements and Installation](#requirements-and-installation)
  - [Installation with Cogfly](#using-cogfly-125)
  - [Installation with R2Modman / Thunderstore Manager](#using-r2modman-3218--thunderstore-manager-11231)
  - [Manual Installation](#manually)
  - [Downpatching](#downpatching)
- [MultiworldGG Setup](#multiworldgg-setup)
- [Frequently Asked Questions (FAQ)](#frequently-asked-questions-faq)
- [Feedback and Bug Reports](#feedback-and-bug-reports)
- [Credits](#credits)
  - [Logic Mapping](#logic-mapping)
  - [Contributors](#contributors)

## What is randomized?

The world can randomize Silksong checks and progression items, including movement abilities, tools, crests, maps, mask shards, silk skills, fleas, and other useful or filler items. Traps may also be enabled depending on the generation settings.

The exact checks and options available can change as the randomizer develops. Use the generated YAML template and the release notes for the current version. See the [features guide](features) for more about the randomizer.


## Requirements and Installation

- *Hollow Knight: Silksong* on PC, version 1.0.30000
- BepInEx configured for Silksong
- MultiworldGG (v0.7.275+)

There are multiple installation methods due to different issues with each of them at times, follow one of the methods below to install the MultiworldGG randomizer.

### Using Cogfly (1.2.5+)
1.) First start off by installing [Cogfly](https://github.com/Nix-main/Cogfly/releases/latest) to the latest version for your preferred operating system.

2.) Launch Cogfly and go to settings and make sure your path to your Silksong installation are valid.

3.) Go to profiles, select import from code, and enter the following profile code. 

The profile code contains the Archipelago Randomizer Mod, Custom Music Randomizer, Crest Wheel, Silksong Archip Display, Recent Items Display, Mod Menu, Mod List, and all other dependencies (CanvasUtil, DataManager, FsmUtil, I18N, BepInExPack_Silksong, Monodeteour_BepInEx_5, UnityHelper, MonoDetour, WavLib).

> [!WARNING]
> If you get an error when importing a code into Cogfly, especially the error below, refer to [here](#cogfly---getting-a-server-returned-http-response-code-502-error):
> 
> **Server returned HTTP response code: 502 for URL**

**NOTE: Please make sure to press "Update Mods" when installing or when new versions release and it'll automatically update you to the latest version of the mod.**

**Cogfly Import Code:** `01a248ad-fb3c-855e-c44f-23ecc10c2e02` (Same as R2Modman)

### Using R2Modman (3.2.18+) / Thunderstore Manager (1.123.1+)
1.) First start off by installing [R2Modman](https://r2modman.com/download-latest/) to the latest version for your preferred operating system.

2.) Select Hollow Knight: Silksong in the Game Selection Menu and select your Silksong storefront.

3.) In profile selection, select 'Import / Update', select 'From code', and enter the following profile code. 

The profile code contains the Archipelago Randomizer Mod, Custom Music Randomizer, Crest Wheel, Silksong Archip Display, Recent Items Display, Mod Menu, Mod List, and all other dependencies (CanvasUtil, DataManager, FsmUtil, I18N, BepInExPack_Silksong, Monodeteour_BepInEx_5, UnityHelper, MonoDetour, WavLib).

**NOTE: Please make sure to press "Update Mods" when installing or when new versions release and it'll automatically update you to the latest version of the mod.**

**R2Modman Import Code:** `01a248ad-fb3c-855e-c44f-23ecc10c2e02` (Same as Cogfly)

### Manually
1.) Find your Hollow Knight: Silksong installation folder based on your Silksong storefront.

2.) Download the latest release of [BepInEx](https://github.com/BepInEx/BepInEx/releases) for your preferred operating system.

3.) Drag all the contents of the BepInEx zip file that you downloaded into your Silksong game folder where the game's .exe resides.

4.) Launch Silksong once for the BepInEx files to initialize and then close the game.

5.) Download the Silksong Randomizer's [latest release](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/latest) .rar file.

6.) There will be a folder named "PUT IN SILKSONG FOLDER" with a 'BepInEx' folder inside it. Drag the 'BepInEx' folder from the zip file into your Silksong installation folder. This will merge or prompt you to merge the folders which is what you want to do.

The resulting folder structure should look something like:

```
- 📂 BepInEx
  | - 📂 plugins
    | - 📂 Silksong Randomizer
  | - 📂 config
  | - 📂 core
  | - 📂 patchers
- 📂 D3D12
- 📂 Hollow Knight Silksong_Data
- 📂 MonoBleedingEdge
- 📜 Hollow Knight Silksong.exe
```

 **OPTIONAL**: If you want any of the other additional mods mentioned, you can find them on Thunderstore, download them, and place them into the 'plugins' folder found in the 'BepInEx' folder in your Silksong game installation folder.

### Downpatching

Use game version **1.0.30000** while the randomizer adds support for Sea of Sorrow.

#### Steam

1. Right-click Hollow Knight: Silksong in your library and choose **Properties**.
2. Open **Game Version & Betas**.
3. Select **1.0.30000 (Previous Version)** from March 24, 2026.
4. After the download finishes, follow the mod installation instructions above.

![Selecting the previous Silksong version on Steam](images/steam-downpatch.gif)

#### GOG

1. Open the installation settings for Hollow Knight: Silksong in your library.
2. Choose **Manage Installation**, then **Configure**.
3. Clear **Automatically update to newest version**.
4. Select **1.0.30000**, then follow the mod installation instructions above.

## MultiworldGG Setup

1.) Download the [MultiworldGG Launcher](https://github.com/MultiworldGG/MultiworldGG/releases/latest) for your preferred operating system.

2.) MultiworldGG includes Silksong. If you use Archipelago, download the Silksong Randomizer's [latest APWorld](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/latest), install it through the Archipelago Launcher, and restart the launcher.

3.) Create a YAML configuration using one of these methods:

  - Use the [player options page](/games/Hollow%20Knight%3A%20Silksong/player-options) to configure and download a YAML file.

  - Press the "Options Creator" on the Launcher. Select Hollow Knight: Silksong on the left hand side of the screen that pops up and select all your preferred options. Finally, press export options and save it.

  - Press the "Generate Template Options" on the Launcher which will create .yaml's for all your installed .apworlds. Look for the 'Hollow Knight Silksong.yaml' file, this will be the file you edit for your options.

4.) Take the file that you generated in step 3 and place it in your MultiworldGG 'Players' folder alongside any other yaml that you will be using for your multiworld.

5.) Go back to the MultiworldGG Launcher and press generate. A script will run that will generate your multiworld seed and place a .zip file into your MultiworldGG 'output' folder.

6.) You can then upload the zip to host the game as you wish. MultiworldGG's upload hosting page can be found [here](/uploads).

## Frequently Asked Questions (FAQ)

### I Got to Act 3 and Missed Some Checks in Act 2?
Some items become unavailable once you enter Act 3. Go to your Bellhome in Bellhart. 
Once you reach act 3 once, sit on the bed, press dash + needolin to get a pop-up asking to revert the world back to Act 2 and vice versa.

### What Are the Map Markers Showing?
When enabled in the yaml "location_map_markers", the map can show randomized locations at their physical locations.

Key for these markers are as follows:
- **Fully opaque (with AP style rosary icon)**: Reachable / in logic.
- **Half transparent (with AP style rosary icon)**: Not reachable / not in logic.
- **? / inverted icons**: Missing logic so far / guaranteed junk.

### I’m Stuck Somewhere, What Do I Do?
**Press F4.**

Seriously. It allows warping to homepoints like Bone Bottom, Bellhart, and Songclave as you reach them, skips the widow cutscene to stop softlocks and can save you from the slab. 
Also you can press F3 and it'll allow changing of warp locations as of v0.4.3.

### Do You Have a Feature like Benchwarp?
Short answer, no. Please refer to I’m stuck somewhere, what do I do?

Long answer, it can cause softlocks and other issues, it can be used but at your own risk of issues and potential woodchipper related incidents.

### I Got An Error Saying My APWorld Version is Incompatible
This occurs when you've changed your Randomizer Mod to a new version for an update while having your world generated on an old one.

Use one of the installation methods to downgrade. Manual is preferred for downgrading.

Given that Cogfly has some issues currently with import codes, you can downgrade manually by pressing the link attached to the version numbers below and then follow the steps. 

Alternatively, you can always replace Cogfly with a different mod manager that allows for downgrading. Downgrading on those mod managers can typically be done by uninstalling the mod and then reinstalling it and selecting the appropriate version to your generated run.

#### Manual Downgrading

1.) Go to your BepInEx plugins folder, depending on your install this is located in one of two places. 
   - For a manual installation it should be in your game directory. 
   - For a mod manager, you want to go into the profile folder. For R2ModMan, this is in "Settings > Profile Folder". For Cogfly, go into the profile and press "Open Profile Folder".

2.) Go into the "BepInEx" folder. Go into the "plugins" folder. Go into the "Silksong Randomizer" folder this can also be named "BatAtVideoGames-SilksongArchipelagoRandomizer". A file named "SilksongRandomizer.dll" will be present in the folder, you want to replace this file using the version in one of the .rar files from below.

3.) Start up your game normally after replacing and you should be able to connect once again.

#### Old Import Codes

[**v0.6.0**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.6.0) Import Code: `01a248ad-fb3c-855e-c44f-23ecc10c2e02`

[**v0.5.5**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.5) Import Code: `01a1bd74-2ab1-af6c-d1e3-7d4c97d62492`

[**v0.5.4**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.4) Import Code: `01a199f2-e780-ee3e-dcf9-9cdff4c98dce`

[**v0.5.3**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.3) Import Code: `01a18ae7-61f6-2d35-4c42-ed7578c6fc75`

[**v0.5.2**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.2) Import Code: `01a15150-4496-f47c-5102-41aae48899c7`

[**v0.5.1**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.1) Import Code: `01a12cf3-f4cb-5402-d6a8-0f266b3e7aa8`

[**v0.5.0**](https://github.com/Batatvideogames/silksong-archipelago-randomizer/releases/tag/v0.5.0) Import Code: `01a109ba-4c4f-b4f0-8695-8b4d42cb8159`

### My Mod Manager Boots The Game In Vanilla
For **Cogfly**, press 'Copy Launch Arguments' at the top. Go to Hollow Knight: Silksong on Steam, right-click and press "Properties...". In Launch Options, paste the the arguments Cogfly copied for you and start your game.

If this still doesn't work, make sure your Silksong folder doesn't have any BepInEx files (folder and doorstop files) from the manual installation. This *can* conflict with the mod managers and Cogfly will place these back for you.

Worst case scenario, delete your Silksong folder, reinstall it using Verify Integrity of Game Files, relaunch Cogfly, then import the a new profile with one of the codes.

### Cogfly - Getting a Server Returned HTTP Response Code 502 Error
This has been happening for a little bit where it seems that Cogfly is having a connection issue with Thunderstore. 
Try manually installing the mod list using the photo below, [swap to R2Modman](https://github.com/Batatvideogames/silksong-archipelago-randomizer#using-r2modman-3218--thunderstore-manager-11231) using the same code, or try a [manual install](https://github.com/Batatvideogames/silksong-archipelago-randomizer#manually).
![Silksong randomizer mod list](https://pandora.auroramoonlight.xyz/gFX2I9VqSNGd.png)

### Additional common issues or troubleshooting steps to take

- If Silksong does not connect, confirm that BepInEx is installed correctly and that the plugin is in the `BepInEx/plugins` folder.
- If you use Archipelago and the Silksong world does not appear, confirm that the `.apworld` is in `custom_worlds` and restart the Archipelago Launcher.
- If items or checks appear out of sync, reconnect the client or use the client's resynchronization command if available.
- If reporting a bug, include the randomizer version, Archipelago version, relevant YAML settings, and the BepInEx log.

## Feedback and Bug Reports

Please report bugs and logic issues through the repository's [issues](https://github.com/Batatvideogames/silksong-archipelago-randomizer/issues) page. Include enough information to reproduce the problem, but do not upload save files containing personal information.

A second place to give this feedback can be this [Google Form](https://forms.gle/bAsQ2o453eccpL2i7).

A [Trello board](https://trello.com/b/as8YLuLA/skonging) is also available to post known bugs, what's been fixed, and what's upcoming.

## Credits

A huge thanks goes out to all that support the channel and thread, the logic mapping team, playtesters, mod developers, and others who have helped contribute to this project:

### Logic Mapping

Some of these regions are still incomplete and still being mapped out. They've been placed in UNMAPPED.

| Contributor | Regions |
| :--- | :--- |
| **Cryo** | [Far Fields](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/far-fields), [Wormways](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/wormways) |
| **Gallos** | [Choral Chambers](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/choral-chambers), [High Halls](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/high-halls), [Whiteward](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/whiteward) |
| **Herchey** | [Bilewater](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/bilewater), [Sinner's Road](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/sinner-s-road) |
| **Heric** | [Memorium](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/memorium) |
| **Hero** | [Bone Bottom](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/bone-bottom), [Deep Docks](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/deep-docks), [Far Fields](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/far-fields), [Hunter's March](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/hunter-s-march), [Moss Grotto](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/moss-grotto), [The Marrow](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-marrow), [Weavenest Atla](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/weavenest-atla), [Wormways](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/wormways) |
| **Isssma** | [Greymoor](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/greymoor) |
| **Maya** | [Blasted Steps](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/blasted-steps), [The Slab](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-slab) |
| **Pyxl** | [Bellhart](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/bellhart), [Grand Gate](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/grand-gate), [Mount Fay](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/mount-fay), [Putrified Ducts](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/putrified-ducts), [Sands of Karak](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/sands-of-karak), [Shellwood](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/shellwood), [The Abyss](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-abyss), [The Cradle](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-cradle), [Verdania](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/verdania) |
| **Rebel** | [Cogwork Core](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/cogwork-core), [Underworks (East)](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/underworks), [Whispering Vaults](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/whispering-vaults) |
| **Sergio** | [Choral Chambers](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/choral-chambers), [Grand Gate](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/grand-gate), [High Halls](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/high-halls), [The Slab](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-slab), [Underworks (West)](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/underworks), [Wisp Thicket](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/whisp-thicket) |
| **Skai** | [Blasted Steps](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/blasted-steps), [Grand Gate](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/grand-gate), [Whiteward](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/whiteward) |
| **SuperEpicGuy** | [Moss Grotto](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/moss-grotto) |
| **UNMAPPED** | [The Mist](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/the-mist), [Red Memory](https://github.com/zerounit-dev/silksong-rando-ap-logic/tree/main/red-memory) |

### Contributors
A huge thanks to all the people who have contributed to this project including ones that aren't displayed on the contributors list.

<a href="https://github.com/Batatvideogames/silksong-archipelago-randomizer/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Batatvideogames/silksong-archipelago-randomizer" />
</a>

- [HeroUnit](https://github.com/zerounit-dev) for his great work on standardizing logic for this project and largely handling all logical coordination.
- [TheMathGeek314](https://github.com/TheMathGeek314) for the original [HK Alphabet Rando](https://github.com/TheMathGeek314/AlphabetRando) and for giving permission to extend their idea to Silksong.
- [Nix](https://github.com/Nix-main) for [SilksongArchiDisplay](https://github.com/Nix-main/SilksongArchiDisplay) and all the additional help with [Cogfly](https://github.com/Nix-main/Cogfly) support.
- [FarisTheAncient](https://github.com/FarisTheAncient) for a ton of help with archipelago compliance and consistent help with making things work with [Universal Tracker](https://github.com/FarisTheAncient/Archipelago/releases?q=Tracker).
- RainingChain and IdoManti for their incredible work on documenting Silksong's map and providing us the image files to be used for UT and our logic tool. The map can be found on [Scripter's War](https://scripterswar.com/silksong/map).