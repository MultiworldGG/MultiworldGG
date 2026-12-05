# Setup Guide for Paper Mario: The Thousand-Year Door MultiworldGG

## Required Software

- Dolphin Emulator: [Dolphin Emulator Releases](https://dolphin-emu.org/download/?ref=btn)
- MultiworldGG: [Latest releases](https://github.com/MultiworldGG/MultiworldGG/releases)
- If you use Archipelago, TTYD APWorld: [Latest releases](https://github.com/jamesbrq/ArchipelagoTTYD/releases)
- A copy of Paper Mario: The Thousand-Year Door in .iso format: the US, European or Japanese release
	- This can not be a .ciso or .nkit.iso (or nkit.rvz) file as the data will not be structured properly

### About the Japanese release

The original Japanese release of the game is known to be much buggier and less polished than the US and European
releases, which came out later and fixed many of its problems. The randomizer fixes the crashes and softlocks that
affect it, gives it the US cooking recipes (so the cooking logic is the same on every version), and brings over some of
the US quality-of-life changes, such as the badge and recipe log counters and the equipped-badge marker when selling
badges. Other differences from the Japanese release remain, including its vanilla glitches. If you want the smoothest
experience, play the US or European release.

## Installing the APWorld

MultiworldGG includes the world. If you use Archipelago, place the TTYD APWorld in your Archipelago installation's `custom_worlds` folder.

## Dolphin Configuration

## Settings

- In Config > General, make sure Enable Cheats is unchecked
- In Config > General, make sure Enable Dual Core is unchecked
- In Config > Graphics, set your Backend to either OpenGL or Vulkan (Direct3D can often cause errors that may lead to crashes)
- In Config > Advanced, make sure that Enable Emulated CPU Clock Override is unchecked
- In Config > Advanced, make sure 'Enable Emulated Memory Size Override' is unchecked.
- In Config > Advanced, make sure Enable MMU is checked.

If the MultiworldGG client cannot apply the settings automatically, open Game Config → Editor and add this to the User Config for your ROM's game ID (`G8ME01` for US, `G8MP01` for Europe or `G8MJ01` for Japan):

```ini
[Core]
EnableCheats = False
CPUThread = False
OverclockEnable = False
MMU = True
RAMOverrideEnable = False
```

## Configuring your YAML file

### What is a YAML file and why do I need one?

Your YAML file contains a set of configuration options which provide the generator with information about how it should
generate your game. Each player of a multiworld will provide their own YAML file. This setup allows each player to enjoy
an experience customized for their taste, and different players in the same multiworld can all have different options.

### Where do I get a YAML file?

You can generate a yaml using the `Generate Template Options` button in the MultiworldGGLauncher.
It can be found in `Players/Templates` after you have done so. The name of the file will be `Paper Mario: The Thousand-Year Door.yaml`

If the `.yaml` file is missing in your `Players/Templates` folder, then please go through the apworld installation steps again,
and double check that everything was done correctly.

## Joining a MultiWorld Game

## Obtain your GC patch file

### Generating a game
If you are playing by yourself, then all you need to do is place your `.yaml` file that you customized into the `Players` folder in MultiworldGG. 
Note: It does not go in the `Templates` folder.

If you are playing with multiple people, then all of the players `.yaml` files will go in the same folder.

Once you have done so, run the `MultiworldGGGenerate.exe` application, and your game will be placed in the `output` folder if it was successful.
In the `output` folder, you will find a `.zip` file that contains your patch. 
In the launcher, you will find an `Open Patch` button you can use to run the patch and get your `.iso` file.
An alternative method is to double click the patch, and select `MultiworldGGLauncher.exe` as the application to run it with.

When you patch the game for the first time, it will ask you for an `.iso` file to use when patching, as well as your `Dolphin.exe` emulator executable file.
The client will open and the game will launch automatically if everything was done correctly.

### Hosting a game
Any `.zip` file you generate can be uploaded [here](/uploads) to create a room, which you can join in your client.



### Connect to the Multiserver

To connect the client to the multiserver simply put `<address>:<port>` on the textfield on top and press enter (if the
server uses password, type in the bottom textfield `/connect <address>:<port> [password]`)

_Note for Mac users: Due to additional security hardening that Apple added to MacOS, the steps from [here](https://github.com/aldelaro5/dolphin-memory-engine?tab=readme-ov-file#macos-code-signing) relating to Code Signing must be performed. Not doing so will prevent your MultiworldGG Client from connecting to the game appropriately._
