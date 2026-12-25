"""This module provides a launchable client for connecting RAC3 running on PCSX2 Emulation to a Multiworld"""
from asyncio import create_task, run, sleep, Task
from multiprocessing import freeze_support
from time import time

import Utils
from CommonClient import get_base_parser, gui_enabled, logger, server_loop
from MultiServer import mark_raw
from NetUtils import NetworkItem
from Utils import Any, async_start, init_logging
from worlds.rac3.client.callbacks import handle_respawn, pcsx2_sync_task, update
from worlds.rac3.client.message import ClientMessage
from worlds.rac3.client.rac3_interface import Rac3Interface
from worlds.rac3.client.texthelper import colorize_item_name
from worlds.rac3.constants.check_type import CHECKTYPE
from worlds.rac3.constants.data.item import RAC3_ITEM_DATA_TABLE
from worlds.rac3.constants.data.region import RAC3_REGION_DATA_TABLE
from worlds.rac3.constants.items import RAC3ITEM
from worlds.rac3.constants.messages.box_theme import RAC3BOXTHEME
from worlds.rac3.constants.messages.text_strings import RAC3TEXTFORMATSTRING
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.constants.player_type import ONE_HP_CHALLENGE_CHARACTERS
from worlds.rac3.constants.region import RAC3REGION


apname = getattr(Utils, "instance_name", None) or "Archipelago"

# Load Universal Tracker modules with aliases
tracker_loaded: bool = False
try:
    # noinspection PyUnusedImports
    from worlds.tracker.TrackerClient import (TrackerCommandProcessor as ClientCommandProcessor,
                                              TrackerGameContext as CommonContext, UT_VERSION)

    tracker_loaded = True
except ImportError:
    from CommonClient import ClientCommandProcessor, CommonContext

    print("ERROR: Universal Tracker is not loaded")


class CommandProcessor(ClientCommandProcessor):
    def verify(self, level: int = 4) -> bool:
        """
        Checks various levels of connection before allowing a command.
        Level 1: Client is for RAC 3
        Level 2: Client is connected to a multiworld server
        Level 3: Client is connected to the game
        Level 4: Player is in game
        :param level: level of connection
        """
        if isinstance(self.ctx, Rac3Context):
            if level == 1:
                return True
            if self.ctx.slot_data:
                if level == 2:
                    return True
                if self.ctx.is_connected_to_game:
                    if level == 3:
                        return True
                    if not self.ctx.main_menu:
                        return True
                    self.output("Not in game, please load a game file")
                    return False
                self.output(f"No Game Detected, please connect to {RAC3OPTION.GAME_TITLE_FULL}")
                return False
            self.output("No slot data, please connect to a multiworld server")
            return False
        self.output(f"Somehow this client isn't for {RAC3OPTION.GAME_TITLE_FULL}, delete this build and try again")
        return False

    @staticmethod
    def is_development_build() -> bool:
        """Checks if this is a development build by looking for -dev or a subversion."""
        return "-dev" in RAC3OPTION.VERSION_NUMBER or RAC3OPTION.VERSION_NUMBER.count(".") >= 3

    # This is not mandatory for the game. Just a client command implementation.
    def _cmd_kill(self) -> None:
        """Kill the player."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if self.ctx.death_link:
                self.ctx.on_deathlink({"time": time(), "cause": "Amondo got gaslit", "source": "Amondo"})
            else:
                self.output("Death Link is not enabled. You can toggle Death Link with /deathlink")

    def _cmd_connect_rac3(self) -> None:
        """Attempt to connect the client to the emulator"""
        if not self.verify(1):
            return
        if isinstance(self.ctx, Rac3Context):
            if self.ctx.game_interface.get_connection_state():
                self.output("Already Connected to Emulator")
            else:
                self.ctx.game_interface.connect_to_game()

    # def _cmd_auto_connect(self):
    #     """Toggle the client attempting to connect to the emulator automatically"""
    #     if isinstance(self.ctx, Rac3Context):
    #         self.ctx.auto_connect = not self.ctx.auto_connect
    #         if self.ctx.auto_connect:
    #             logger.info("Emulator Auto-connect enabled")
    #         else:
    #             logger.info("Emulator Auto-connect disabled")
    #     else:
    #         logger.info("Somehow this client isn't for Ratchet and Clank 3, delete this build and try again")

    def _cmd_weapon_exp_test(self) -> None:
        """Give weapon exp for testing purposes."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context) and self.ctx.slot is not None:
            if not self.is_development_build():
                self.default('Development command "weapon_exp_test" was used in a non-development build.')

            if self.ctx.slot_data[RAC3OPTION.PROGRESSIVE_WEAPONS]:
                self.output("Weapon EXP item not compatible with Progressive Weapons")
            else:
                self.ctx.game_interface.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.WEAPON_XP].AP_CODE,
                                                      self.ctx.player_names.get(self.ctx.slot, None), "Test Command", 0)
                self.output("Weapon EXP Received")

    def _cmd_bolt_test(self) -> None:
        """Give bolts for testing purposes."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context) and self.ctx.slot is not None:
            if not self.is_development_build():
                self.default('Development command "bolt_test" was used in a non-development build.')
            self.ctx.game_interface.item_received(RAC3_ITEM_DATA_TABLE[RAC3ITEM.BOLTS].AP_CODE,
                                                  self.ctx.player_names[self.ctx.slot], "Test Command", 0)
            self.output("Bolts Received")

    def _cmd_rac3_info(self) -> None:
        """Dump Rac3 info for debugging purposes."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.ctx.game_interface.dump_info(self.ctx.slot_data)

    def _cmd_force_update(self) -> None:
        """Force an update to the game state by running all update cycle methods."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            update(self.ctx)
            self.output("Update cycle complete")
            self.ctx.code_cave_setup = False
            self.output("Forcing reset of code cave")

    def _cmd_deathlink(self) -> None:
        """Toggles Death Link on and off."""
        if not self.verify(2):
            return
        if isinstance(self.ctx, Rac3Context):
            if RAC3OPTION.DEATHLINK in self.ctx.slot_data.keys():
                self.ctx.death_link = not self.ctx.death_link
                async_start(self.ctx.update_death_link(self.ctx.death_link))
                self.output(f"Death Link set to {self.ctx.death_link}")
                if self.verify():
                    self.ctx.game_interface.enqueue_notification(
                        f"{RAC3TEXTFORMATSTRING.WHITE}Death Link {'Enabled' if self.ctx.death_link else 'Disabled'}",
                        RAC3BOXTHEME.DEATHLINK)
            else:
                self.output("Death Link not found in slot_data. Please report this")

    def _cmd_track_deaths(self) -> None:
        """Toggles death count popup messages after every death."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.ctx.game_interface.track_deaths = not self.ctx.game_interface.track_deaths
            self.output(f"Track Deaths set to {self.ctx.game_interface.track_deaths}")
            if self.ctx.game_interface.track_deaths:
                status_msg = (
                    f"{RAC3TEXTFORMATSTRING.WHITE}Enabled.\n"
                    f"The number of deaths will appear every time you die.\n"
                    f"You have already died {RAC3TEXTFORMATSTRING.WHITE}{self.ctx.game_interface.death_count} "
                    f"{RAC3TEXTFORMATSTRING.NORMAL}times."
                )
            else:
                status_msg = "Disabled."
            self.ctx.game_interface.enqueue_notification(
                f"{RAC3TEXTFORMATSTRING.NORMAL}Death Tracker {status_msg}", RAC3BOXTHEME.DEATHLINK)

    def _cmd_sewer_gravity(self) -> None:
        """Toggles Gravity Boots in the Aquatos Sewers if owned."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.ctx.game_interface.sewer_gravity_boots_enabled = not (
                self.ctx.game_interface.sewer_gravity_boots_enabled)
            status = "enabled" if self.ctx.game_interface.sewer_gravity_boots_enabled else "disabled"
            self.ctx.game_interface.enqueue_notification(f"Aquatos Sewers Gravity Boots toggle {status}.", duration=5)
            self.output(f"Aquatos Sewers Gravity Boots toggle {status}.")

    def _cmd_respawn(self) -> None:
        """Teleports Ratchet back to the ship. If used in an unusual place, forces a respawn instead.
        You can also pause the game and hold Square on the pause menu to run this command from in-game."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            create_task(handle_respawn(self.ctx, True))

    def _cmd_homewarp(self) -> None:
        """Loads Ratchet back on the Phoenix. Does nothing if used during the intro before reaching the Phoenix.
        Also activated with the following button combo: L2 + R2 + L1 + R1 + SELECT"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.output("Attempting to homewarp to the Phoenix...")
            create_task(handle_respawn(self.ctx, force_load=True))

    def _cmd_ryno(self, *args: str) -> None:
        """Allows you to set the maximum upgrade level for the RYNO
        :param args: Max RYNO upgrade level chosen"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if not args:
                self.output("Please type a number after the command")
                return
            if int(args[0]) not in range(1, 6):
                self.output("Please type a valid number")
                return
            self.ctx.game_interface.ryno = int(args[0])
            self.output(f"RY3NO max upgrade set to Lv{args[0]}")
            if self.verify():
                self.ctx.game_interface.enqueue_notification(f"RY3NO max upgrade set to Lv{args[0]}")

    @mark_raw
    def _cmd_messagebox(self, message: str = "") -> None:
        r"""Display a message in-game. Use \n for new lines and \GREEN or \NORMAL to change colors."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if not message:
                self.output("Please type a message after the command.")
                return
            message = message.replace("\\n", "\n")
            if self.ctx.game_interface.enqueue_notification(message, duration=5.0):
                self.output(f"Queued message: {message}")
            else:
                self.output("Message queued but will be truncated to fit the message box.")

    def _cmd_one_hp(self, *args: str) -> None:
        """Toggles One HP Challenge for the specified character.
        :param args: Name of character to toggle One HP Challenge"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            character = " ".join(args).lower()
            valid_characters = {name.lower(): name for name in ONE_HP_CHALLENGE_CHARACTERS}
            if character in valid_characters:
                char_name = valid_characters[character]
                current_state = self.ctx.game_interface.options.one_hp_challenge.get(char_name, 0)
                new_state = 0 if current_state else 1
                self.ctx.game_interface.options.one_hp_challenge[char_name] = new_state
                self.output(f'One HP Challenge for {char_name} set to {"Enabled" if new_state else "Disabled"}')
                self.ctx.game_interface.enqueue_notification(
                    f'One HP Challenge for {char_name} {"Enabled" if new_state else "Disabled"}')
            else:
                self.output(f'Invalid character name. Valid options are: {", ".join(ONE_HP_CHALLENGE_CHARACTERS)}')

    def _cmd_print_vendor(self) -> None:
        """Print all items sold by the current planet's vendor to the log."""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.ctx.game_interface.print_all_vendor_items()

    def _cmd_load_level(self, *args: str) -> None:
        """Loads the specified level by ID. This is not intended for normal use, but can be used for testing or to
        recover from softlocks.
        :param args: ID of level to load"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if not self.is_development_build():
                self.default(f'Development command "/load_level {" ".join(str(x) for x in args)}" was used in a '
                             f'non-development build.')
            if not args:
                self.output("No level specified. Provide an integer ID or region name.")
                return

            arg = " ".join(args).strip()
            try:
                level_id = int(arg)
                self.ctx.game_interface.homewarp(level_id)
                return
            except ValueError:
                # Not an integer string, so try to look it up in the region data table
                key = arg.strip()
                region = RAC3_REGION_DATA_TABLE.get(key)
                if region is None:
                    lower_key = key.lower()
                    for k, v in RAC3_REGION_DATA_TABLE.items():
                        if k.lower() == lower_key:
                            region = v
                            break
                if region is not None:
                    level_id = region.ID
                    self.ctx.game_interface.homewarp(level_id)
                    return
                self.output("Invalid level ID or region name. Provide an integer or valid region key.")

    def _cmd_traversal(self, *args: str) -> None:
        """Test command for moby table linked list traversal purposes.
        :param args: Hex value of target ID"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if not self.is_development_build():
                # let everyone know that a development command was used in a release build.
                self.default(f'Development command "/traversal {" ".join(str(x) for x in args)}" was used in a '
                             f'non-development build.')

            # convert the hex input to an int and then do traversal with that as the target id
            try:
                target_id = int(args[0], 16)
            except ValueError:
                self.output("Invalid target ID. Please provide a valid hexadecimal number.")
                return

            moby_addr = self.ctx.game_interface.find_moby_by_id_traversal(target_id)
            if moby_addr:
                self.output(
                    f"Found moby with ID {hex(target_id)} at address {hex(moby_addr)}")
            else:
                self.output(f"Could not find moby with ID {hex(target_id)}")

    def _cmd_iteration(self, *args: str) -> None:
        """Test command for moby table iteration purposes.
        :param args: Hex value of target ID"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            if not self.is_development_build():
                # let everyone know that a development command was used in a release build.
                self.default(f'Development command "/iteration {" ".join(str(x) for x in args)}" was used in a '
                             f'non-development build.')

            # convert the hex input to an int and then do iteration with that as the target id
            try:
                target_id = int(args[0], 16)
            except ValueError:
                self.output("Invalid target ID. Please provide a valid hexadecimal number.")
                return
            moby_addr = self.ctx.game_interface.find_moby_by_id_iteration(target_id)
            if moby_addr:
                self.output(f"Found moby with ID {hex(target_id)} at address {hex(moby_addr)}")
            else:
                self.output(f"Could not find moby with ID {hex(target_id)}")

    def _cmd_translate_address(self, *args: str) -> None:
        """Takes the input address and runs it through address convert function to see what current game version
        would treat it as
        :param args: Hex value of Address"""
        if not self.verify(3):
            return
        if isinstance(self.ctx, Rac3Context):
            if not self.is_development_build():
                # let everyone know that a development command was used in a release build.
                self.default(f'Development command "/translate_address {" ".join(str(x) for x in args)}" was used in '
                             f'a non-development build.')

            try:
                input_address = int(args[0], 16)
            except ValueError:
                self.output("Invalid address. Please provide a valid hexadecimal number.")
                return

            translated_address = self.ctx.game_interface.address_convert(input_address)
            self.output(f"Input Address: {hex(input_address)} Translated Address: {hex(translated_address)} "
                        f"Offset: {hex(translated_address - input_address)}")

    def _cmd_update_speed(self, *args: str) -> None:
        """Update the refresh speed of the client using the provided number of updates per second"""
        if not self.verify(1):
            return
        if isinstance(self.ctx, Rac3Context):
            if not args:
                self.output("Please type a number after the command")
                return
            if int(args[0]) not in range(1, 61):
                self.output("Please type a valid number between 1 and 60")
                return
            self.ctx.fps = 1 / float(args[0])
            self.output(f"Client update set to every {self.ctx.fps}s")

    def _cmd_goal_status(self) -> None:
        """Displays the current status of the goal requirements"""
        if not self.verify():
            return
        if isinstance(self.ctx, Rac3Context):
            self.ctx.game_interface.get_goal_status(self.ctx.server_locations)


class Rac3Context(CommonContext):
    """Class for handling server connection with the game client"""
    # Client variables
    uuid: str
    already_hinted: set[int] = set()
    command_processor = CommandProcessor
    current_planet: str = RAC3REGION.GALAXY
    current_map: str = RAC3REGION.GALAXY
    death_link: bool = False
    game: str = RAC3OPTION.GAME_TITLE_FULL
    game_interface: Rac3Interface
    is_connected_to_game: bool = False
    items_handling: int = 0b111  # This is mandatory
    last_game_message: str | None = None
    last_pine_message: str | None = None
    last_server_message: str | None = None
    main_menu: bool = True
    pcsx2_sync_task: Task | None = None
    processed_item_count: int = 0
    queued_deaths: int = 0
    slot_data: dict[str, Any] | None = None
    last_deathlink_msg: str | None = None
    last_deathlink_sender: str | None = None
    code_cave_setup: bool = False
    data_package: int = 0
    data_received: bool = False
    save_data: dict[int, tuple[int, int]] | None = None
    connected_identity: tuple[str, int, int] | None = None  # Archipelago 0.6.8+ sets this on the instance.
    save_file_identity: tuple[str, int, int] | None = None
    last_saved: float = 0.0
    skip_save_cooldown: bool = False
    sync_checked_locations: bool = False
    fps: float = 1 / 20

    def __init__(self, server_address: str, password: str):
        """
        :param server_address:
        :param password:
        :rtype: Rac3Context
        """
        super().__init__(server_address, password)
        self.game_interface = Rac3Interface()
        if tracker_loaded and hasattr(self, "set_callback"):
            self.set_callback(self.game_interface.update_in_logic_locations)
        self.uuid = Utils.get_unique_identifier()
        self.save_data = {}

    @property
    def save_key(self) -> str | None:
        """Return the server-side save key for this installation and slot."""
        if self.team is None or self.slot is None:
            return None
        return f"{self.uuid}_save_data_{self.team}_{self.slot}"

    def on_deathlink(self, data: dict[str, Any]) -> None:
        """:param data:"""
        text = data.get("cause", "")
        if text:
            logger.info(f"Death Link: {text}")
        else:
            logger.info(f"Death Link: Received from {data['source']}")
        if self.death_link:
            self.queued_deaths += 1
            self.last_deathlink_msg = text if text else "???"
            self.last_deathlink_sender = data.get("source", "???")

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = f"{RAC3OPTION.GAME_TITLE} Client v{RAC3OPTION.VERSION_NUMBER}"
        if tracker_loaded:
            ui.base_title += f" | Universal Tracker {UT_VERSION}"

        # AP version is added behind this automatically
        ui.base_title += f" | {apname}"
        return ui

    async def server_auth(self, password_requested: bool = False) -> None:
        """Authenticate with the Multiworld server.
        :param password_requested:"""
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def reset_server_state(self) -> None:
        self.game_interface.discard_pending_writes()
        self.game_interface.in_logic_locations = None
        super().reset_server_state()
        self.slot_data = None
        self.sync_checked_locations = False

    def reset_session_state(self) -> None:
        self.game_interface.discard_pending_writes()
        super().reset_session_state()
        self.game_interface.reset_tracked_progress()
        self.save_data = {}
        self.data_received = False
        self.last_saved = 0.0
        self.skip_save_cooldown = False

    def on_package(self, cmd: str, args: dict) -> None:
        """Handle receiving a package from the server.
        :param cmd: Package Command
        :param args: Package Contents
        """
        if cmd == "Connected":
            # Universal Tracker can publish the new slot's locations during on_package.
            self.game_interface.in_logic_locations = None
        super().on_package(cmd, args)
        save_key = self.save_key
        if cmd == "Connected":
            self.slot_data = None
            slot_data = args.get("slot_data") or {}
            # logger.info(f"Received data: {args}")
            slot_data_apworld_version = slot_data.get(RAC3OPTION.VERSION)
            if slot_data_apworld_version != RAC3OPTION.VERSION_NUMBER:
                if slot_data_apworld_version is None:
                    logger.warning("RaC3 version not found in slot data.")
                else:
                    logger.warning(f"This seed requires RaC3 client v{slot_data_apworld_version}. "
                                   f"The current client is v{RAC3OPTION.VERSION_NUMBER}.")
                async_start(self.disconnect())
                return

            self.game_interface.proc_option(slot_data)
            self.slot_data = slot_data
            logger.info("Connected to server")
            if not self.is_connected_to_game:
                logger.info("Waiting for game connection...")
            self.locations_scouted = self.server_locations
            self.code_cave_setup = False
            async_start(self.send_msgs([ClientMessage.location_scouts(list(self.server_locations))]))
            async_start(self.send_msgs([{"cmd": "GetDataPackage", "games": [RAC3OPTION.GAME_TITLE_FULL]}]))
            self.data_received = False
            if save_key is not None:
                async_start(self.send_msgs([ClientMessage.get_save(save_key)]))
                logger.debug("Requested Save Data on Connection")
            if self.save_file_identity is not None and self.save_file_identity != self.connected_identity:
                logger.info("Load this slot's save file from the main menu to resume server-side saves.")
            # Set death link tag if it was requested in options
            if RAC3OPTION.DEATHLINK in self.slot_data:
                if self.slot_data[RAC3OPTION.DEATHLINK]:
                    self.death_link = bool(self.slot_data[RAC3OPTION.DEATHLINK])
                    async_start(self.update_death_link(self.death_link))

            # async_start(self.send_msgs([ClientMessage.location_scouts(
            #     [Locations.location_table[location].ap_code for location in Locations.location_groups["Purchase"]])]))

        # Stop any other commands if we don't have slot data yet
        if self.slot_data is None:
            return

        if cmd == "Connected" or (cmd == "RoomUpdate" and args.get("checked_locations")):
            self.sync_checked_locations = True

        if cmd == "DataPackage":
            logger.debug(f"Data Package received with args {args}")
            if RAC3OPTION.GAME_TITLE_FULL in args["data"]["games"]:
                self.data_package = args["data"]["games"][RAC3OPTION.GAME_TITLE_FULL]
                logger.debug(f"Data Package updated: {self.data_package}")
                async_start(self.send_msgs([{"cmd": "Sync"}]))
                # logger.debug(f"Requesting Save Data from server for slot {self.uuid}")
                # self.data_received = False
                # async_start(self.send_msgs([ClientMessage.get_save(self.uuid)]))
        if cmd == "Retrieved" and save_key is not None and save_key in args["keys"]:
            logger.debug("Save Data received")
            server_save = args["keys"][save_key] or {}
            self.save_data = {int(address): (CHECKTYPE(data[0]), data[1]) for address, data in server_save.items()}
            self.data_received = True
            if self.is_connected_to_game and not self.main_menu and self.save_file_identity == self.connected_identity:
                if self.save_data:
                    self.game_interface.load_save(self.save_data)
                self.game_interface.process_offline_fillers(self.data_received)

        if cmd == "SetReply" and save_key is not None and args["key"] == save_key:
            logger.debug("Save Data received by the server")
            self.data_received = True

        if cmd == "PrintJSON":
            if args.get("type") == "Hint" and self.is_connected_to_game and not self.main_menu:
                net_item: NetworkItem | None = args.get("item")
                if net_item is None:
                    logger.warning("Received PrintJSON command with type Hint but no item data!")
                    return
                location_name = self.location_names.lookup_in_slot(net_item.location, net_item.player)
                receiving_player = args.get("receiving", -1)
                item_name = colorize_item_name(self.item_names.lookup_in_slot(net_item.item, receiving_player),
                                               net_item.flags)
                format_color = RAC3TEXTFORMATSTRING.NORMAL if self.slot_concerns_self(receiving_player) else (
                    RAC3TEXTFORMATSTRING.GREEN)
                player_name = self.player_names.get(receiving_player, "???")
                hint_text = (
                    f"{RAC3TEXTFORMATSTRING.WHITE}Hint: {format_color}{player_name}{RAC3TEXTFORMATSTRING.WHITE}'s "
                    f"{item_name}{RAC3TEXTFORMATSTRING.WHITE} is at\n{RAC3TEXTFORMATSTRING.GREEN}{location_name}")
                if not self.slot_concerns_self(net_item.player):
                    player_name = self.player_names.get(net_item.player, "???")
                    format_color = RAC3TEXTFORMATSTRING.NORMAL if self.slot_concerns_self(net_item.player) else (
                        RAC3TEXTFORMATSTRING.GREEN)
                    hint_text += (f"\n{RAC3TEXTFORMATSTRING.WHITE}in {format_color}{player_name}"
                                  f"{RAC3TEXTFORMATSTRING.WHITE}'s world.")
                self.game_interface.enqueue_notification(hint_text, RAC3BOXTHEME.HINT)


def launch_client() -> None:
    """Launch an instance of the Ratchet and Clank 3 client"""
    init_logging(f"{RAC3OPTION.GAME_TITLE}_Client")

    async def main() -> None:
        """The main client process"""
        freeze_support()
        logger.info("main")
        parser = get_base_parser()
        args = parser.parse_args()
        ctx = Rac3Context(args.connect, args.password)

        logger.info("Connecting to server...")
        ctx.server_task = create_task(server_loop(ctx), name="Server Loop")

        # Runs Universal Tracker's internal generator
        if tracker_loaded:
            ctx.run_generator()
            ctx.tags.remove("Tracker")
        else:
            logger.warning("Could not find Universal Tracker.")

        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()

        logger.info("Running game...")
        ctx.pcsx2_sync_task = create_task(pcsx2_sync_task(ctx), name="PCSX2 Sync")

        await ctx.exit_event.wait()
        ctx.server_address = None

        await ctx.shutdown()

        if ctx.pcsx2_sync_task:
            await sleep(3)
            await ctx.pcsx2_sync_task

    import colorama

    colorama.init()

    run(main())
    colorama.deinit()


if __name__ == "__main__":
    launch_client()
