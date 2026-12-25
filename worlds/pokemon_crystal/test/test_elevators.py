from .bases import PokemonCrystalTestBase

from ..data import data
from ..entrance_rando import base_category, build_reverse_conn_lookup
from ..rom import _resolve_arrival, write_entrance_pairings


def _simulate_elevator_writes(world):
    """Run write_entrance_pairings and capture {(label, offset): (warp, group, map)} for elevator labels."""
    elev_addrs = {}
    for conn in data.entrance_connections.values():
        for ew in conn.exit_warps:
            if ew.label and ew.label.startswith("AP_ElevFloor_"):
                base = data.rom_addresses.get(ew.label)
                if base is not None:
                    elev_addrs[base + ew.addr_offset] = (ew.label, ew.addr_offset)

    writes: dict[tuple[str, int], tuple[int, int, int]] = {}

    def capture(byte_values, address):
        if address in elev_addrs:
            writes[elev_addrs[address]] = tuple(byte_values)

    write_entrance_pairings(world, capture)
    return writes


def _lift_floors(world):
    """{lift map: [(label, exit triple, entry triple), ...]} in the order the ROM lists the floors."""
    writes = _simulate_elevator_writes(world)
    lifts: dict[tuple[int, int], list[tuple]] = {}
    for conn in data.entrance_connections.values():
        if base_category(conn.category) != "Elevator" or "ELEVATOR:" not in conn.entrance_region:
            continue
        label = next(ew.label for ew in conn.exit_warps if ew.label)
        lifts.setdefault(tuple(data.map_constants[conn.arrival_map_const]), []).append(
            (label, writes[label, 1], writes[label, 4]))
    return {lift: sorted(floors, key=lambda floor: data.rom_addresses[floor[0]]) for lift, floors in lifts.items()}


def _find_lift_floor(floors, backup, entering):
    """The ROM's floor lookup: the closest door at or before the one used, else the first floor on that map."""
    warp, *map_id = backup
    found, best = None, 0
    for label, exit_, entry in floors:
        door = entry if entering else exit_
        if list(door[1:]) == map_id and best <= door[0] <= warp:
            found, best = label, door[0]
    if found:
        return found
    by_map = [label for label, _exit, entry in floors if list(entry[1:]) == map_id] \
        + [label for label, exit_, _entry in floors if list(exit_[1:]) == map_id]
    return by_map[0] if by_map else floors[0][0]


def _lift_entry_failures(world):
    """Return lift doors, one per warp tile, that the lift resolves to a floor other than the one they lead to."""
    conns = data.entrance_connections
    reverse_lookup = build_reverse_conn_lookup(conns)
    lifts = _lift_floors(world)

    failures = []
    for source_name, target_name in world.er_pairings:
        target = conns.get(target_name)
        if target is None or "ELEVATOR:" not in target.exit_region:
            continue
        expected = target.exit_warps[0].label
        origin = _resolve_arrival(conns, data.map_constants, reverse_lookup, source_name)
        lift = _resolve_arrival(conns, data.map_constants, reverse_lookup, target_name)[1:]
        for exit_warp in conns[source_name].exit_warps:
            if exit_warp.label:
                continue
            found = _find_lift_floor(lifts[lift], (exit_warp.warp_index, *origin[1:]), entering=True)
            if found != expected:
                failures.append((source_name, exit_warp.warp_index, expected, found))
    return failures


def _lift_panel_failures(world):
    """Return floors the panel would not recognise as current after choosing them."""
    return [(label, exit_, found) for floors in _lift_floors(world).values() for label, exit_, _ in floors
            if (found := _find_lift_floor(floors, exit_, entering=False)) != label]


def _get_elevator_labels():
    """Return all AP_ElevFloor_* labels from entrance_data."""
    labels: set[str] = set()
    for conn in data.entrance_connections.values():
        if base_category(conn.category) == "Elevator":
            for ew in conn.exit_warps:
                if ew.label and ew.label.startswith("AP_ElevFloor_"):
                    labels.add(ew.label)
    return sorted(labels)


def _get_elevator_conn_names():
    """Return (forward_names, reverse_names) sets for elevator connections."""
    forward = set()  # "Floor -> Elevator:NF" connections
    reverse = set()  # "Elevator:NF -> Floor" connections
    for name, conn in data.entrance_connections.items():
        if base_category(conn.category) != "Elevator":
            continue
        if "ELEVATOR:" in conn.entrance_region:
            forward.add(name)
        elif "ELEVATOR:" in conn.exit_region:
            reverse.add(name)
    return forward, reverse


class ElevatorConnectionStructureTest(PokemonCrystalTestBase):
    """Verify elevator connections in entrance_data have the correct format."""
    auto_construct = False

    def test_forward_patches_floor_warp_and_entry_map(self):
        """Forward (Floor -> Elevator:NF) should patch the floor warp_event and elevfloor entry map (offset 4)."""
        for name, conn in data.entrance_connections.items():
            if base_category(conn.category) != "Elevator" or "ELEVATOR:" not in conn.entrance_region:
                continue
            regular_warps = [ew for ew in conn.exit_warps if ew.label is None]
            elev_warps = [ew for ew in conn.exit_warps if ew.label is not None]
            self.assertGreaterEqual(len(regular_warps), 1, f"{name}: expected at least 1 regular warp")
            for ew in regular_warps:
                self.assertEqual(ew.addr_offset, 2, f"{name}: regular warp addr_offset should be 2")
            self.assertEqual(len(elev_warps), 1, f"{name}: expected 1 elevfloor warp")
            self.assertEqual(elev_warps[0].addr_offset, 4, f"{name}: elevfloor addr_offset should be 4")

    def test_reverse_patches_exit_map(self):
        """Reverse (Elevator:NF -> Floor) should patch elevfloor exit map (offset 1)."""
        for name, conn in data.entrance_connections.items():
            if base_category(conn.category) != "Elevator" or "ELEVATOR:" not in conn.exit_region:
                continue
            self.assertEqual(len(conn.exit_warps), 1, f"{name}: expected 1 exit_warp")
            self.assertEqual(conn.exit_warps[0].addr_offset, 1, f"{name}: addr_offset should be 1")

    def test_forward_arrival_points_to_elevator_room(self):
        """Forward connection arrival should point to the elevator room."""
        elevator_rooms = {"CeladonDeptStoreElevator", "GoldenrodDeptStoreElevator"}
        for name, conn in data.entrance_connections.items():
            if base_category(conn.category) != "Elevator" or "ELEVATOR:" not in conn.entrance_region:
                continue
            self.assertIn(conn.arrival_map, elevator_rooms,
                          f"{name}: arrival should be elevator room, got {conn.arrival_map}")

    def test_forward_and_reverse_share_label(self):
        """Forward and reverse for the same floor should patch the same AP_ElevFloor label."""
        labels_by_floor: dict[str, set[str]] = {}
        for conn in data.entrance_connections.values():
            if base_category(conn.category) != "Elevator":
                continue
            for ew in conn.exit_warps:
                if ew.label and ew.label.startswith("AP_ElevFloor_"):
                    labels_by_floor.setdefault(ew.label, set()).add(conn.name)
        for label, conn_names in labels_by_floor.items():
            self.assertEqual(len(conn_names), 2,
                             f"{label}: expected 2 connections, got {conn_names}")


class ElevatorERCoupledTest(PokemonCrystalTestBase):
    options = {
        "randomize_entrances": ["Elevator", "Building"],
        "coupled_entrances": True,
    }

    def test_both_directions_appear_as_source(self):
        """Both forward and reverse elevator connections should appear as pairing sources."""
        forward_names, reverse_names = _get_elevator_conn_names()
        sources = {src for src, _ in self.world.er_pairings}
        for name in forward_names:
            self.assertIn(name, sources, f"Forward '{name}' not in pairing sources")
        for name in reverse_names:
            self.assertIn(name, sources, f"Reverse '{name}' not in pairing sources")

    def test_all_elevator_labels_patched(self):
        """Every elevator label should have both exit (offset 1) and entry (offset 4) writes."""
        writes = _simulate_elevator_writes(self.world)
        for label in _get_elevator_labels():
            self.assertIn((label, 1), writes, f"No exit write (offset 1) for {label}")
            self.assertIn((label, 4), writes, f"No entry write (offset 4) for {label}")

    def test_every_lift_door_resolves_to_its_floor(self):
        self.assertEqual(_lift_entry_failures(self.world), [])

    def test_panel_recognises_every_floor(self):
        self.assertEqual(_lift_panel_failures(self.world), [])


class ElevatorERDecoupledTest(PokemonCrystalTestBase):
    options = {
        "randomize_entrances": ["Elevator", "Building"],
        "coupled_entrances": False,
    }

    def test_decoupled_generates(self):
        """Decoupled ER with elevators should generate without errors."""
        self.assertTrue(len(self.world.er_pairings) > 0)

    def test_all_elevator_labels_patched(self):
        """Every elevator label should have both exit and entry writes."""
        writes = _simulate_elevator_writes(self.world)
        for label in _get_elevator_labels():
            self.assertIn((label, 1), writes, f"No exit write (offset 1) for {label}")
            self.assertIn((label, 4), writes, f"No entry write (offset 4) for {label}")

    def test_every_lift_door_resolves_to_its_floor(self):
        self.assertEqual(_lift_entry_failures(self.world), [])

    def test_panel_recognises_every_floor(self):
        self.assertEqual(_lift_panel_failures(self.world), [])


class ElevatorSharedMapTest(PokemonCrystalTestBase):
    """Several floors of one lift leading to the same map, including through a double door."""
    options = {
        "randomize_entrances": ["Elevator", "Building"],
        "coupled_entrances": True,
        "plando_connections": [
            {"entrance": door, "exit": f"REGION_{floor} -> REGION_{lift}", "direction": "both"}
            for door, floor, lift in (
                ("REGION_GOLDENROD_CITY -> REGION_GOLDENROD_GAME_CORNER",
                 "GOLDENROD_DEPT_STORE_B1F", "GOLDENROD_DEPT_STORE_ELEVATOR:B1F"),
                ("REGION_GOLDENROD_CITY -> REGION_GOLDENROD_NAME_RATER",
                 "GOLDENROD_DEPT_STORE_1F", "GOLDENROD_DEPT_STORE_ELEVATOR:1F"),
                ("REGION_CELADON_CITY -> REGION_CELADON_MANSION_1F",
                 "CELADON_DEPT_STORE_1F", "CELADON_DEPT_STORE_ELEVATOR:1F"),
                ("REGION_CELADON_CITY -> REGION_CELADON_MANSION_1F:STAIRWELL",
                 "CELADON_DEPT_STORE_6F", "CELADON_DEPT_STORE_ELEVATOR:6F"),
            )
        ],
    }

    def test_floors_share_maps(self):
        """Guards the fixture: without a shared map the tests below prove nothing."""
        for floors in _lift_floors(self.world).values():
            maps = [entry[1:] for _label, _exit, entry in floors]
            self.assertLess(len(set(maps)), len(maps))

    def test_every_lift_door_resolves_to_its_floor(self):
        self.assertEqual(_lift_entry_failures(self.world), [])

    def test_panel_recognises_every_floor(self):
        self.assertEqual(_lift_panel_failures(self.world), [])
