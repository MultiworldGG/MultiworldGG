"""Seed-filtered progress text for the highlighted ship destination."""
from collections import defaultdict

from ..constants import Rac5CutsceneLocations, Rac5Planets
from ..locations import ALL_LOCATIONS
from ..locations.model import TIERED_SKILL_POINT_CATEGORIES
from ..locations.shared import PLANET_ORDER
from ..options import Goal

DESTINATIONS = dict(enumerate(PLANET_ORDER[:10], 1)) | {23: Rac5Planets.OUTPOST_OMEGA, 24: Rac5Planets.HIG_TREEHOUSE}
# Native text colour table slots (EE 0xF47304): 1 white, 3 red, 10 blue, 11 green.
WHITE = 0x01
UNAVAILABLE_COLOUR = 0x03
HINTED_COLOUR = 0x0A
COMPLETE_COLOUR = 0x0B
# First match wins: cutscenes also carry the mission tag, and challenge skill
# points must remain skill points rather than being counted as races/challenges.
CATEGORIES = (
    ("Skill points", {"skill_point"}),
    ("Titanium bolts", {"titanium_bolt"}),
    ("Cutscenes", {"cutscene"}),
    ("Missions", {"story_mission", "mission"}),
    ("Armour pieces", {"armour_pickup"}),
    ("Bosses", {"boss"}),
    ("Clank challenges", {"challenge", "all_clank"}),
    ("Skyboard challenges", {"skyboard_item", "extra_skyboard"}),
    ("Weapon vendors", {"weapon_vendor"}),
    ("Titan vendors", {"weapon_titan_vendor"}),
    ("Mod vendors", {"weapon_mod_vendor"}),
    ("Gadget vendors", {"gadget_vendor"}),
    ("Gadget pickups", {"gadget_pickup"}),
    ("Shrink Ray checks", {"shrink_ray_skip"}),
    ("All skill points", {"all_skill_points"}),
    ("Armour sets", {"armour_set_check"}),
    ("Weapon levels", {"weapon_level"}),
    ("Nanotech levels", {"nanotech_level"}),
)


def on_destination(location, destination):
    if location.planet != DESTINATIONS.get(destination):
        return False
    if destination not in (6, 23):
        return True
    if location.native_planets:
        return destination in location.native_planets
    native_planet = getattr(location.completed, "planet_id", None)
    if native_planet in (6, 23):
        return destination == native_planet
    if location.completed.source == "skyboard":
        return destination == 23
    # Shared pickups/vendors can be collected on either visit.
    return True


def _line(label, names, done, hinted, in_logic, allowed):
    remaining = names - done
    if not remaining:
        colour = COMPLETE_COLOUR
    elif remaining & hinted:
        colour = HINTED_COLOUR
    elif in_logic is not None and remaining & allowed and not remaining & in_logic:
        colour = UNAVAILABLE_COLOUR
    else:
        colour = WHITE
    return f"\x90{chr(WHITE)}{label}: \x90{chr(colour)}{len(names & done)}/{len(names)}\x90{chr(WHITE)}"


def describe(destination, allowed, checked, goals=(), goal_completed=(), hinted=(), in_logic=None):
    if allowed is None:
        return "Waiting for seed location data..."
    allowed, checked, hinted = set(allowed), set(checked), set(hinted)
    in_logic = None if in_logic is None else set(in_logic)
    groups = defaultdict(set)
    goal_locations = set()
    for name in allowed:
        location = ALL_LOCATIONS.get(name)
        if location is None or not on_destination(location, destination):
            continue
        label = next((label for label, tags in CATEGORIES if location.categories & tags), "Other checks")
        groups[label].add(name)
        if ((Goal.option_all_skill_points in goals and location.categories & TIERED_SKILL_POINT_CATEGORIES)
                or (Goal.option_all_clank_challenges in goals and location.completed.source == "challenges")
                or (Goal.option_all_titanium_bolts in goals and "titanium_bolt" in location.categories)):
            goal_locations.add(name)
    if destination == 10 and Goal.option_defeat_otto in goals:
        # Otto is an event rather than a scouted location in a Defeat Otto seed.
        goal_locations.add(Rac5CutsceneLocations.QUODRONA_GOAL)
    lines = [_line(label, names, checked, hinted, in_logic, allowed)
             for label in [*(label for label, _ in CATEGORIES), "Other checks"]
             if (names := groups.get(label))]
    if goal_locations:
        lines.append(_line("Goal condition", goal_locations, checked | set(goal_completed), hinted,
                           in_logic, allowed))
    return "\n".join(lines) if lines else "No location checks on this planet."


def refresh(plan, summary):
    """Publish the current row's summary into storage outside the 12 ship rows."""
    p = plan.pine
    plan._validate(replacement=True)
    header, buffer = plan.progress_header, plan.progress_buffer
    pointer, count, selected = (p.read_int32(header + offset) for offset in (0, 4, 8))
    if count == 0:
        return
    if not 0 < count <= 12 or selected >= count or not 0x100000 <= pointer < 0x2000000 - count * 4:
        raise RuntimeError("Invalid ship progress selection")
    row = p.read_int32(pointer + selected * 4)
    if not 0x100000 <= row <= 0x2000000 - 0xE8:
        raise RuntimeError("Invalid ship progress row")
    destination = p.read_int32(row + 0xD0)
    if destination == 6 and p.read_int32(row + 0xD4) == 0:
        destination = 23
    # latin-1 keeps the 0x90 colour escapes as single bytes.
    value = summary(destination).encode("latin-1", "replace")
    if len(value) >= 1024:
        raise RuntimeError("Planet progress exceeds reserved text storage")
    payload = value + b"\0"
    if p.read_bytes(buffer, len(payload)) != payload:
        p.write_bytes(buffer, payload)
