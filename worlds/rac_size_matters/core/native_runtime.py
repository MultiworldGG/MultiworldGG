"""Install native checks before level startup and consume their journals."""

import logging
from collections import deque

from ..constants import Rac5Locations, Rac5ShrinkRayGrindrail
from ..locations import GADGET_TO_LOCATION, TITAN_TO_LOCATION, WEAPON_TO_LOCATION
from . import address_maps, planet_progress, reward_menus, vendor_presentation
from .address_maps import PLANET_ADDRESSES
from .armour import ARMOUR_PICKUPS, ArmourPiece, ArmourStruct
from .menu import MenuStateValue
from .patches import (
    PatchOptions,
    armour_pickup,
    balance_patch,
    connection_warning,
    inside_clank_exit,
    item_toast,
    pokitaru_ship,
    quodrona_replay,
    ship_menu,
    sprout_pickup,
    treehouse_grindrail,
    vendor as vendor_patch,
)
from .patches.loader_gate import LoaderGate
from .patches.starting_planet import StartingPlanet
from .traps import close_no_clank_trap
from .vendor import WEAPON_VENDOR_IDS

logger = logging.getLogger("CommonClient")


class NativeRuntime:
    def __init__(self, pine, vendor, send_location, log, shrink_ray=None, patch_options=None, missions=None):
        self.patch_options = patch_options or PatchOptions()
        self.pine, self.vendor = pine, vendor
        self.send_location, self.log = send_location, log
        self.gate = LoaderGate(pine, game_id=address_maps.GAME_ID)
        self.starting_planet = StartingPlanet(pine, log, game_id=address_maps.GAME_ID)
        self.shrink_ray = shrink_ray
        self.missions = missions
        self.vendor_scouts = None
        self.presentation = None
        self.reward_menus = None
        self._reward_menus_pending = None
        self._presentation_pending = None
        self.enabled = False
        self.checked = set()
        self.allowed_locations = None
        self.progressive_challenge_mode_enabled = False
        self.notifications = deque()
        self.plans = []
        self.module = None
        self.pickup = None
        self.treehouse_grindrail = None
        self.ship_menu = None
        self.planet_summary = None
        self._treehouse_unlocked = True
        self._otto_gate = None
        self.quodrona_gate = None
        self.toast = None
        self.connection_warning = None
        self.ap_connected = False
        self.armour = None
        self._released = False
        self._attach_reload_requested = False
        self.waiting = False
        self.balance = None
        self.balance_callback = None
        self._installed_balance_option = self.patch_options.balance_patch

    @property
    def treehouse_unlocked(self):
        return self._treehouse_unlocked

    @treehouse_unlocked.setter
    def treehouse_unlocked(self, value):
        """Show or hide the ship menu's Treehouse row, live if the menu patch is installed."""
        value = bool(value)
        if value == self._treehouse_unlocked:
            return
        self._treehouse_unlocked = value
        if self.ship_menu is not None and self.ship_menu.installed:
            self.pine.write_int32(self.ship_menu.treehouse_flag, int(value))

    @property
    def otto_gate(self):
        return self._otto_gate

    @otto_gate.setter
    def otto_gate(self, value):
        """None without Lock Otto; otherwise whether the clone room's exit is open.

        Quodrona's MovieTeleports are set up on load, so opening the gate (or a gate appearing
        after Quodrona loaded without one) reloads Quodrona."""
        if value == self._otto_gate:
            return
        opened = self._otto_gate is False and value is True
        self._otto_gate = value
        gate = self.quodrona_gate
        if gate is not None and gate.installed:
            self.pine.write_int32(gate.gate_flag, int(value is not False))
        if self.module == 10 and (opened or (value is not None) != (gate is not None)):
            self.module = None

    def _prepare_ship_menu(self, base, code):
        self.ship_menu = ship_menu.prepare(
            self.pine, code_start=base, code=code, treehouse_unlocked=self._treehouse_unlocked,
            progress=self.planet_summary is not None,
        )
        return self.ship_menu

    def close(self):
        if self.pine.get_game_id() != self.gate.game_id:
            return
        try:
            close_no_clank_trap(self.pine)
            self.starting_planet.close()
            if (
                self.connection_warning is not None
                and self.connection_warning.installed
                and self.pine.get_game_id() == self.gate.game_id
                and self.pine.read_int32(self.gate.STATE) == 6
                and self.pine.read_int32(address_maps.CURRENT_PLANET_ADDRESS) == self.module
            ):
                connection_warning.refresh(self.connection_warning, False)
            if self.presentation is not None:
                self.presentation.close()
            if self.reward_menus is not None:
                self.reward_menus.close()
            if (
                self.shrink_ray is not None
                and self.shrink_ray.plan is not None
                and self.shrink_ray.plan.installed
                and self.pine.get_game_id() == self.gate.game_id
                and self.pine.read_int32(address_maps.CURRENT_PLANET_ADDRESS) == self.shrink_ray.planet
            ):
                self.shrink_ray.plan.restore()
        finally:
            if self.gate.armed and self.pine.get_game_id() == self.gate.game_id:
                self.gate.release()

    def _prepare(self, target, base):
        planet = self.vendor.planet
        planet.is_ready = False
        planet._pending_planet_id = target
        planet._prev_gate = -1
        self.presentation = None
        self.reward_menus = None
        self._reward_menus_pending = None
        self._presentation_pending = None
        self.plans = []
        self.pickup = None
        self.treehouse_grindrail = None
        self.ship_menu = None
        self.quodrona_gate = None
        self.toast = None
        self.connection_warning = None
        self.armour = None
        self.vendor.native_plan = None
        # The old overlay is gone. Special levels return before bind(), so
        # retaining its Shrink Ray plan would validate stale code and reload
        # the new level indefinitely. Do not restore into the new overlay.
        if self.shrink_ray is not None:
            self.shrink_ray.plan = None
            self.shrink_ray.planet = None
        self.balance = None
        self.balance_callback = None
        self._installed_balance_option = self.patch_options.balance_patch
        if (
            target not in PLANET_ADDRESSES
            and target not in (24, reward_menus.KALIDON_RACE)
            and not (target == 15 and self.patch_options.balance_patch)
        ):
            if target == 15:
                self.module = target
                self._attach_reload_requested = False
            return
        p = self.pine
        options = self.patch_options
        # Include relocated switch tables too (Dayni Moon's ship-menu table
        # lies beyond the old 0x240000-byte executable-only window).
        code = b"".join(p.read_bytes(base + offset, 0x10000) for offset in range(0, 0x280000, 0x10000))
        if target == reward_menus.KALIDON_RACE:
            if options.vendor and options.vendor_presentation:
                try:
                    unlocks = reward_menus.skyboard_unlocks(p, base, code)
                except RuntimeError as exc:
                    logger.warning("[RAC] Kalidon race unlocks unavailable: %s", exc)
                else:
                    unlocks.install()
                    self.plans.append(unlocks)
                if self.vendor_scouts is not None:
                    try:
                        # Resolve verified spare row storage without installing purchase hooks.
                        storage = vendor_patch.prepare(p, code_start=base, code=code,
                                                       base_locations={}, titan_locations={})
                        text = vendor_presentation.prepare(p, base, code)
                        self._reward_menus_pending = reward_menus.prepare_race_text(p, text, storage.arena)
                    except RuntimeError as exc:
                        logger.warning("[RAC] Kalidon race descriptions unavailable: %s", exc)
            self.module = target
            self._attach_reload_requested = False
            return
        if target == 24:
            address_maps.bind_treehouse(base, code)
            if options.ship_menu:
                self.plans.append(self._prepare_ship_menu(base, code))
            name = Rac5ShrinkRayGrindrail.HIG_TREEHOUSE_GRINDRAIL
            if self.allowed_locations is None or name in self.allowed_locations:
                self.treehouse_grindrail = treehouse_grindrail.prepare(
                    p, code_start=base, code=code, checked=name in self.checked,
                )
                self.plans.append(self.treehouse_grindrail)
            for plan in self.plans:
                plan.install()
            self.module = target
            self._attach_reload_requested = False
            return
        if options.balance_patch:
            self.balance = balance_patch.prepare(p, planet=target, code_start=base, code=code)
        if target not in PLANET_ADDRESSES:
            if self.balance is not None:
                self.plans.append(self.balance)
            for patch in self.plans:
                patch.install()
            self.module = target
            self._attach_reload_requested = False
            return
        pieces = [ArmourPiece.CHESTPLATE, ArmourPiece.HELMET, ArmourPiece.GLOVES, ArmourPiece.BOOTS]
        armour_locations = {
            ArmourStruct.SET_FIELDS.index(pickup.set_key) * 4 + pieces.index(pickup.piece): pickup.name
            for pickup in ARMOUR_PICKUPS
            if self.allowed_locations is None or pickup.name in self.allowed_locations
        }
        self.armour = (
            armour_pickup.prepare(
                p,
                code_start=base,
                code=code,
                locations=armour_locations,
                checked=self.checked,
                bypass_tier_gate=not self.progressive_challenge_mode_enabled,
            )
            if options.armour_pickup
            else None
        )
        # Shrink Ray only binds here: its door locks are live objects, so Core
        # installs it via set_skip() once the planet has initialised them.
        if self.shrink_ray is not None and options.shrink_ray:
            self.shrink_ray.bind(target, base, code)
        presentation = (
            vendor_presentation.prepare(p, base, code)
            if self.vendor_scouts is not None and options.vendor_presentation
            else None
        )
        base_locations = {
            WEAPON_VENDOR_IDS[name]: loc
            for name, loc in (WEAPON_TO_LOCATION | GADGET_TO_LOCATION).items()
            if self.allowed_locations is None or loc in self.allowed_locations
        }
        titans = {
            WEAPON_VENDOR_IDS[name]: loc
            for name, loc in TITAN_TO_LOCATION.items()
            if self.allowed_locations is None or loc in self.allowed_locations
        }
        plan = (
            vendor_patch.prepare(
                p,
                code_start=base,
                code=code,
                base_locations=base_locations,
                titan_locations=titans,
                checked=self.checked,
            )
            if options.vendor
            else None
        )
        hud_plans = []
        if presentation is not None and plan is not None:
            try:
                self._reward_menus_pending = reward_menus.prepare(p, base, code, presentation, plan.arena, target)
            except RuntimeError as exc:
                logger.warning("[RAC] Reward menus unavailable for this level: %s", exc)
            else:
                if self._reward_menus_pending.unlock_plan is not None:
                    hud_plans.append(self._reward_menus_pending.unlock_plan)
        box = PLANET_ADDRESSES[target].small_text_box
        if plan is not None and options.item_toast and box is not None:
            self.toast = item_toast.prepare(p, code_start=base, code=code, small_box=box, starter=plan.starter)
            if options.connection_warning:
                self.connection_warning = connection_warning.prepare(
                    p, arena=plan.arena, font=self.toast.font, colour=self.toast.colour, text=self.toast.text
                )
                hud_plans.append(self.connection_warning)
                self.toast = item_toast.prepare(
                    p,
                    code_start=base,
                    code=code,
                    small_box=box,
                    starter=plan.starter,
                    status_hook=self.connection_warning.entry,
                )
        if self.balance is not None and target in (2, 10):
            if plan is None:
                raise RuntimeError("Balance patch conditional effects require the native vendor storage")
            if self.toast is None:
                self.toast = item_toast.prepare(p, code_start=base, code=code, small_box=box, starter=plan.starter)
            callback = balance_patch.prepare_callback(
                p, balance=self.balance, arena=plan.arena,
                max_health=PLANET_ADDRESSES[target].max_health, toast=self.toast,
            )
            self.balance_callback = callback
            hud_plans.append(callback)
            self.toast = item_toast.prepare(
                p, code_start=base, code=code, small_box=box, starter=plan.starter,
                status_hook=self.connection_warning.entry if self.connection_warning is not None else None,
                balance_hook=callback.entry,
            )
        if self.toast is not None:
            hud_plans.append(self.toast)
        planet_plans = []
        if target == 10:
            gated = self._otto_gate is not None
            if gated and plan is None:
                logger.warning("[RAC] Lock Otto needs the vendor patch; Otto is not locked.")
            replay = quodrona_replay.prepare(
                p, code_start=base, code=code,
                gate_arena=plan.arena if gated and plan is not None else None, gate_open=bool(self._otto_gate),
            )
            if hasattr(replay, "gate_flag"):
                self.quodrona_gate = replay
            planet_plans.append(replay)
        if target == 1 and options.pokitaru_ship:
            planet_plans.append(pokitaru_ship.prepare(p, gate=self.gate))
        elif target == 2 and options.sprout_pickup:
            self.pickup = sprout_pickup.prepare(p, gate=self.gate, checked=Rac5Locations.RYLLUS_SPROUT in self.checked)
            planet_plans.append(self.pickup)
        if target == 9 and plan is not None and options.inside_clank_exit:
            planet_plans.append(
                inside_clank_exit.prepare(p, code_start=base, code=code, arena=plan.arena, gate=self.gate)
            )
        # Install order: armour pickup, balance, ship menu, vendor, HUD
        # (connection warning, balance callback, item toast), then planet-specific.
        self.plans = [
            patch
            for patch in (
                self.armour,
                self.balance,
                self._prepare_ship_menu(base, code) if options.ship_menu else None,
                plan,
                *hud_plans,
                *planet_plans,
            )
            if patch is not None
        ]
        installed = []
        try:
            for patch in self.plans:
                patch.install()
                installed.append(patch)
        except (ConnectionError, TimeoutError):
            raise
        except Exception:
            for patch in reversed(installed):
                patch.restore()
            self.plans = []
            self.pickup = None
            raise
        self.vendor.native_plan = plan
        if self.missions is not None:
            for name in self.missions.prepare_replay(target):
                self._report(name)
        # Stage 5 follows the held relocation stage. Keep the new display
        # pending until gameplay is ready so loading cleanup cannot discard it.
        self._presentation_pending = presentation
        self.module = target
        self._attach_reload_requested = False
        self.log(f"[RAC] Native vendor checks active for planet {target}.")

    def _eligible_titans(self):
        if not self.vendor.planet.is_ready or self.vendor.planet.planet_id != self.module:
            return set()
        return {WEAPON_VENDOR_IDS[name] for name in TITAN_TO_LOCATION if self.vendor._is_titan_pending(name)}

    def notify(self, text, planet_id=None):
        """A planet_id scopes the message to that planet; it is dropped if shown elsewhere."""
        self.notifications.append((text, planet_id))

    def _drop_stale_notifications(self):
        current = self.vendor.planet.planet_id
        if current is not None:
            self.notifications = deque(entry for entry in self.notifications if entry[1] in (None, current))

    def _report(self, name):
        if name not in self.checked and (self.allowed_locations is None or name in self.allowed_locations):
            self.send_location(name)
            self.checked.add(name)

    def _poll(self):
        if (self.ship_menu is not None and self.planet_summary is not None
                and getattr(self.ship_menu, "progress_header", None) is not None and self.vendor.planet.is_ready
                and self.vendor.planet.menu.get() == MenuStateValue.PLANET_MENU):
            try:
                planet_progress.refresh(self.ship_menu, self.planet_summary)
            except RuntimeError as exc:
                # Never let the summary stop check detection below; the next level retries.
                logger.warning("[RAC] Planet progress disabled for this level: %s", exc)
                self.ship_menu.progress_header = None
        if self.treehouse_grindrail is not None:
            self.treehouse_grindrail._validate(replacement=True)
            if self.pine.read_int8(self.treehouse_grindrail.journals[0][0]) == 2:
                self._report(Rac5ShrinkRayGrindrail.HIG_TREEHOUSE_GRINDRAIL)
        if (self.balance_callback is not None and self.balance_callback.needs_doors
                and self.vendor.planet.is_ready):
            balance_patch.bind_doors(self.balance_callback)
        if self.connection_warning is not None:
            connection_warning.refresh(self.connection_warning, self.ap_connected)
        if self.vendor.planet.is_ready and self._presentation_pending is not None:
            self.presentation = self._presentation_pending
            self._presentation_pending = None
        if self.vendor.planet.is_ready and self._reward_menus_pending is not None:
            self.reward_menus = self._reward_menus_pending
            self._reward_menus_pending = None
        if self.presentation is not None and self.vendor.planet.is_ready:
            try:
                self.presentation.tick(
                    self.vendor.planet.menu.get() == MenuStateValue.WEAPONS_VENDOR, self.vendor_scouts
                )
            except RuntimeError as exc:
                logger.warning("[RAC] Vendor display disabled for this level: %s", exc)
                try:
                    self.presentation.close()
                except RuntimeError as cleanup:
                    logger.warning("[RAC] Vendor display cleanup needs a level reload: %s", cleanup)
                self.presentation = None
        plan = self.vendor.native_plan
        if self.reward_menus is not None and self.vendor.planet.is_ready:
            try:
                self.reward_menus.tick(self.vendor.planet.menu.get(), self.vendor_scouts)
            except RuntimeError as exc:
                logger.warning("[RAC] Reward menu text disabled for this level: %s", exc)
                try:
                    self.reward_menus.close()
                except RuntimeError as cleanup:
                    logger.warning("[RAC] Reward menu cleanup needs a level reload: %s", cleanup)
                self.reward_menus = None
        if plan is not None:
            plan._validate(replacement=True)
            for kind, table in plan.tables.items():
                flags = self.pine.read_bytes(table, 32 if kind == "base" else 16)
                for slot, name in plan.locations[kind].items():
                    if flags[slot] == 2 and name not in self.checked:
                        self.vendor.record_native_purchase(kind, name)
                        self._report(name)
                    elif name in self.checked and flags[slot] != 2:
                        self.pine.write_int8(table + slot, 2)
            table = plan.tables["titan"]
            for slot in self._eligible_titans():
                if self.pine.read_int8(table + slot) == 3:
                    self.pine.write_int8(table + slot, 1)
        if self.pickup is not None:
            self.pickup._validate(replacement=True)
            journal = self.pickup.journals[0][0]
            if self.pine.read_int8(journal) == 2:
                self._report(Rac5Locations.RYLLUS_SPROUT)
            elif Rac5Locations.RYLLUS_SPROUT in self.checked:
                self.pine.write_int8(journal, 2)
        if self.armour is not None:
            self.armour._validate(replacement=True)
            flags = self.pine.read_bytes(self.armour.table, 32)
            for slot, name in self.armour.locations.items():
                if flags[slot] == 2:
                    self._report(name)
                elif name in self.checked:
                    self.pine.write_int8(self.armour.table + slot, 2)
        self._drop_stale_notifications()
        if (
            self.toast is not None
            and self.notifications
            and self.vendor.planet.is_ready
            and self.vendor.planet.menu.get() == MenuStateValue.CLOSED
            and self.pine.read_int32(self.toast.timer) == 0
        ):
            item_toast.show(self.toast, self.notifications[0][0])
            self.notifications.popleft()

    def tick(self):
        """Return True while normal Core polling must wait for the loader."""
        self.waiting = self._tick()
        return self.waiting

    def _tick(self):
        if not self.enabled:
            return False
        self.starting_planet.service(self.vendor.planet.starting_planet_id)
        p = self.pine
        state = p.read_int32(self.gate.STATE)
        # The frontend is a loaded module too (state 6). CURRENT_PLANET can
        # still describe the previous save; it is not permission to reload it.
        # Keep servicing New Game destination patches above, but wait for the
        # player to leave the frontend before driving gameplay or attach reloads.
        if state == 6 and p.read_int32(self.gate.TARGET) == 0:
            self.module = None
            self._attach_reload_requested = False
            self._released = False
            self.vendor.planet.is_ready = False
            return True
        if self._released:
            if state == 4:
                return True
            self._released = False
        if self.gate.armed and p.read_int32(self.gate.SITE) != self.gate.HELD:
            self.gate.armed = False
        self.gate.arm()
        held = self.gate.held_module()
        if held is not None:
            try:
                self._prepare(*held)
            except (ConnectionError, TimeoutError):
                logger.error(
                    "[RAC] PINE failed during native patch installation. Stop and restart "
                    "the game in PCSX2 before reconnecting; the level may be partially patched."
                )
                raise
            except Exception:
                self.gate.release()
                self._released = True
                raise
            else:
                self.gate.release()
                self._released = True
            return True
        if state != 6:
            if self.reward_menus is not None:
                try:
                    self.reward_menus.close()
                except RuntimeError:
                    pass
                self.reward_menus = None
            if self.presentation is not None:
                try:
                    self.presentation.close()
                except RuntimeError:
                    pass
                self.presentation = None
            return state in (4, 5)
        target = p.read_int32(address_maps.CURRENT_PLANET_ADDRESS)
        if self._installed_balance_option != self.patch_options.balance_patch:
            self.module = None
        if self.module == target and (
            self.vendor.native_plan is not None
            or not self.patch_options.vendor
            or target in (15, 24, reward_menus.KALIDON_RACE)
        ):
            try:
                if self.vendor.native_plan is not None:
                    self.vendor.native_plan._validate(replacement=True)
                if self.shrink_ray is not None and self.shrink_ray.plan is not None:
                    self.shrink_ray.plan._validate(replacement=self.shrink_ray.plan.installed)
                if self.balance is not None:
                    self.balance._validate(replacement=True)
            except RuntimeError:
                self.module = None
            else:
                self._poll()
                return False
        balance_flying_level = target == 15 and (self.patch_options.balance_patch or self.balance is not None)
        if ((target in PLANET_ADDRESSES or target in (24, reward_menus.KALIDON_RACE) or balance_flying_level)
                and self.module != target and not self._attach_reload_requested):
            if p.read_int32(address_maps.NEW_PLANET_START_LOAD_ADDR) == 0xFFFFFFFF:
                self._attach_reload_requested = True
                self.vendor.planet.is_ready = False
                p.write_int32(address_maps.NEW_PLANET_START_LOAD_ADDR, target)
                self.log("[RAC] Reloading this planet once to install native checks before object initialization.")
                return True
        # The game can remain in state 6 for several polls after a reload is
        # requested. Do not run Core against the previous overlay in that gap.
        return self._attach_reload_requested
