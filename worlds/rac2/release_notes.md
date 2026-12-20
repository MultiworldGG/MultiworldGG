## Supported Game Version
This only works with the following version of the game for now:
- Platform: ``Playstation 2`` (This project will not be tackling the Playstation 3 versions)
- Version: ``1.01``
- Serial: ``SCUS-97268``
- CRC32: ``6D1FC798`` (PCSX2 CRC: ``38996035``)
- MD5: ``3CBBB5127EE8A0BE93EF0876F7781EE8``

# AP World Installation
0. Requires [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases/latest). Make sure you are up-to-date.
1. Download the [{APWORLD_FILENAME}]({APWORLD_DOWNLOAD_URL}), and double-click it to install. Restart Archipelago after installation.
2. Use **Options Creator** or **Generate Template Options** in the Archipelago Launcher to create player option YAML files.
3. Place your edited player option YAML files in the `Players` folder. Use **Browse Files...** in the Launcher to open the Archipelago directory.
4. Make sure you have all required `.apworld` files, your player YAMLs, and any desired `host.yaml` settings ready before generating. (`server_password` is recommended for admin login.)
5. Click **Generate** to create a multiworld `.zip` in the `output` folder.
6. Upload the generated `.zip` to https://archipelago.gg/uploads or self-host it. Self-hosting requires port forwarding.
7. Open ``.aprac2`` with Archipelago or select it after opening the "Ratchet and Clank 2 Client".
   - Will be asked for iso, and other ``host.yaml`` options now if not setup.
     - MAKE SURE THE RAC2 ISO COPIED TO YOUR ARCHIPELGO FOLDER IS FULLY COPIED OR MANUALLY COPY ONE OVER!
8. Should auto connect. Else redownload patch or manually connect with client. (Using slot name, password if set, and IP/URL & port)
   - Tip. You can connect instantly with: ``<SLOT_NAME>:None@<IP/URL>:<PORT>``
Example: ``CoolPlayer:CoolerPassword@archipelago.gg:38281`` (``None`` works if no password is set)
### PCSX2 Settings
- Enable PINE in PCSX2
  - In PCSX2, Under Tools, Check Show Advanced Settings
  - In PCSX2, System -> Settings -> Advanced tab -> PINE Settings,
**Check** Enable and ensure Slot is set to ``28011``

## Dynamic PINE Setup (Running multiple instances at once)
You need every RaC2 option in your `host.yaml` setup. That means:  
`iso_file` to a valid vanilla iso in your Archipelago directory (should be already from normal setup)  
`iso_start` to your PCSX2 exe (Make sure to use `/`)  
`game_ini` to a game settings file in your PCSX2's gamesettings folder.  
(Usually `%USERPROFILE%/Documents/PCSX2/gamesettings/SCUS-97268_38996035.ini`)

Example:
```yaml
rac2_options:
  # File name of the Ratchet & Clank 2 ISO
  iso_file: "Ratchet & Clank - Going Commando (USA) (v1.01).iso"
  # Set this false to never autostart an iso (such as after patching),
  # Set it to true to have the operating system default program open the iso
  # Alternatively, set it to a path to a program to open the .iso file with (like PCSX2)
  iso_start: "C:/Emulators/(PS2) PCSX2/pcsx2-qt.exe"
  # Set to file path to an existing PCSX2 game setting INI file to have the patcher
  # create an appropriately named INI with the rest of the patch output. This can be used to
  # allow you to use you own custom PCSX2 setting with patched ISO.
  game_ini: "%USERPROFILE%/Documents/PCSX2/gamesettings/SCUS-97268_38996035.ini"
```

Game settings ini example:
```ini
[EmuCore]
EnablePINE = true
PINESlot = 28011

[Achievements]
Enabled = false

[MemoryCards]
Slot1_Enable = true
Slot2_Enable = false
Slot1_Filename = APgames.ps2
```
Recommended you use your settings for vanilla RaC2. But you can make a copy with specific edits.
So you can set an AP specific memory card like in the example above. (You don't need to add PINE settings)

If you run into issues, check [GitHub](<https://github.com/jacobmix/APRac2/blob/rac2/docs/setup_en.md>), and [Discord](<https://discord.com/channels/731205301247803413/1325015730218860554/1371288772548755466>). Also [World info & FaQ](https://github.com/jacobmix/APRac2/blob/rac2/README.md).

## To start
Simply run a `.aprac2` file with Archipelago. (Recommended to set to open `.aprac2` files with Archipelago by default)
Or run the client, and use the `/start` command, and then select your desired `.aprac2` file. (Or drag `.aprac2` into the client)
Note: You can rename `aprac2` and patched `iso` but they have to have the same name or it'll make another `iso`.
(Same way you have to keep `.apsave`, and their `.zip` name the same if hosting locally)
