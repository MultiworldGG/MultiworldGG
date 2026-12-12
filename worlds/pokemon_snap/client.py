import base64
import json
import os
import Utils
import uuid
import zlib

from collections import defaultdict
from CommonClient import logger, CommonContext
from datetime import datetime, timezone
from NetUtils import ClientStatus
from typing import NamedTuple
from worlds.AutoWorld import AutoWorldRegister

from . import addresses as addr
from .constants import *
from .emu import PokemonSnapGenericEmuClient
from .items import item_dictionary, SIGN_PIC_NAMES, POKEMON_PIC_NAMES, fragment, unfragment
from .locations import wonderful_id as wdfl_id, multiple_id as mult_id, special_pose_id, regular_pose_id as pose_id, secret_exit_id, sign_id, bonus_id, report_count_id, report_score_id, POKEMON_TO_SLOTS, POKEMON_IN_MULTIPLE_LEVELS
from .options import PhotoScoring, PressLToStop, PhotoBonusChecks, RainbowCloudUnlocks
from .report_score import achievable_pokemon_scores

class PokemonSnapReportScore(NamedTuple):
    special_bonus: int
    pose_score: int
    last_pose_id: int
    size_score: int
    technique_score: int
    same_pokemon_score: int
    special_pose_bits: int
    total_score: int

class PokemonSnapRawScore(NamedTuple):
    frame: int
    species_slot: int
    special_pose_id: int
    size_score: int
    pose_id: int
    pose_score: int
    is_wonderful: int
    multiple_score: int
    total_score: int
    level_id: int


class PokemonSnapRunEvent(NamedTuple):
    frame: int
    type: int


SPECIES_DATA_SIZE = len(PokemonSnapReportScore._fields)
RAW_SCORE_SIZE = len(PokemonSnapRawScore._fields)
RUN_LOG_SIZE = len(PokemonSnapRunEvent._fields)

NUM_ROLL_PHOTOS = 60
MAX_RUN_EVENTS = 256
RUN_EVENT_NAMES = ["food", "flute", "pester", "dash_on", "dash_off"]

SLOT_TO_LOCATION = {
    slot: course(name, POKEMON_IN_MULTIPLE_LEVELS[name][i]) if name in POKEMON_IN_MULTIPLE_LEVELS else name
    for name, slots in POKEMON_TO_SLOTS.items()
    for i, slot in enumerate(slots)
}

# Bit in gCanUseMask -> item name (Pokemon Food and Apple share bit 0)
CAN_USE_BIT_NAMES: dict[int, str] = {}
for _name, _bit in addr.CAN_USE_BITS.items():
    CAN_USE_BIT_NAMES.setdefault(_bit, _name)


_code_to_name = {data.ps_code: name for name, data in item_dictionary.items()}

def run_event_name(event_type: int) -> str | int:
    return RUN_EVENT_NAMES[event_type] if 0 <= event_type < len(RUN_EVENT_NAMES) else event_type


def photo_record(roll_index: int, raw_score: PokemonSnapRawScore, run_log: list[PokemonSnapRunEvent]) -> dict:
    # Frames since each event type last happened before this photo (None = hadn't happened yet this course).
    # The run log is in chronological order, so the last match wins.
    frames_since = {f"last_{name}": None for name in RUN_EVENT_NAMES}
    for event in run_log:
        if event.frame <= raw_score.frame and 0 <= event.type < len(RUN_EVENT_NAMES):
            frames_since[f"last_{RUN_EVENT_NAMES[event.type]}"] = raw_score.frame - event.frame

    return {
        "roll_index": roll_index,
        "frame": raw_score.frame,
        "location": SLOT_TO_LOCATION.get(raw_score.species_slot),
        "species_slot": raw_score.species_slot,
        "special_pose_id": raw_score.special_pose_id,
        "size_score": raw_score.size_score,
        "pose_id": raw_score.pose_id,
        "pose_score": raw_score.pose_score,
        "is_wonderful": raw_score.is_wonderful,
        "multiple_score": raw_score.multiple_score,
        "total_score": raw_score.total_score,
        **frames_since,
    }

class PokemonSnapClient:
    should_play_cloud_dialog: bool = True
    camera_inversion: int | None = None
    current_level_id: int = -1
    photo_log_session: str
    photo_log_path: str | None = None
    photo_rolls_logged: int = 0

    def __init__(self):
        self.photo_log_session = str(uuid.uuid4())
        self.photo_log_path = Utils.user_path("pokemon_snap", f"photo_scores_{self.photo_log_session}.jsonl")

    async def check_snap_locations(self, emu: PokemonSnapGenericEmuClient, ctx: CommonContext):
        ((level_id, ), report_scores, sign_flags, (secret_exit_flags, ), (photo_roll_count, )) = await emu.read(ctx, [
            (addr.LEVEL_ID, 4, 's32'),
            (addr.SPECIES_SCORES, addr.NUM_SPECIES_SCORES * SPECIES_DATA_SIZE * 2, 'u16'),
            (addr.SIGN_FLAGS, addr.NUM_SIGNS, 'u8'),
            (addr.SECRET_EXIT_FLAGS, 1, 'u8'),
            (addr.ROLL_COUNT, 4, "u32"),
        ])

        if photo_roll_count != 0:
            await self.log_photo_roll(emu, ctx)

        if level_id != self.current_level_id:
            self.current_level_id = level_id
            data = { "type": "MapUpdate", "mapId": self.current_level_id }
            await ctx.send_msgs([{"cmd": "Bounce", "slots": [ctx.slot], "data": data}])

        all_checks = set()

        scores = [PokemonSnapReportScore(*report_scores[i:i+SPECIES_DATA_SIZE]) 
                    for i in range(0, addr.NUM_SPECIES_SCORES * SPECIES_DATA_SIZE, SPECIES_DATA_SIZE)]
        for slot, report in enumerate(scores):
            if report.total_score == 0: continue

            pokemon_id = slot + 1
            all_checks.add(pokemon_id)
            if report.technique_score > 0:    all_checks.add(wdfl_id(pokemon_id))
            if report.same_pokemon_score > 0: all_checks.add(mult_id(pokemon_id))
            if report.last_pose_id > 0:       all_checks.add(pose_id(report.last_pose_id, pokemon_id))

            poses_seen_ids = [i+1 for i in range(12) if ((1 << i) & report.special_pose_bits) != 0]
            all_checks |= {special_pose_id(pose_id) for pose_id in poses_seen_ids}
        
        all_checks |= {sign_id(i) for i, f in enumerate(sign_flags) if f != 0}
        all_checks |= {secret_exit_id(i) for i in range(6) if (secret_exit_flags & (1 << i)) != 0}

        # PKMN Report Checks
        pkmn_report = await self.update_pkmn_report(emu, ctx)
        pokemon_count = sum(1 for value in pkmn_report.values() if value['score'] > 0)
        report_score = sum(value['score'] for value in pkmn_report.values())

        all_checks |= {report_count_id(n) for n in range(1, pokemon_count + 1)}
        all_checks |= {report_score_id(a) for a in range(1_000, report_score + 1, 1_000)}
        if report_score >= 72_500: all_checks.add(report_score_id(72_500))

        all_checks |= {bonus_id(id) for id in all_checks}
        await ctx.check_locations(all_checks)

    async def update_pkmn_report(self, emu: PokemonSnapGenericEmuClient, ctx: CommonContext):
        report_key = f'POKEMON_SNAP_PKMN_REPORT_{ctx.team}_{ctx.slot}'
        if report_key not in ctx.stored_data:
            # Gate updating here to make sure we restore after disconnect
            await ctx.send_msgs([{
                "cmd": "Set",
                "key": report_key,
                "default": {name: {'score': 0, 'pic': None} for name in ALL_INGAME_POKEMON},
                "want_reply": True,
                "operations": []
            }])
            return {}
        prev_report = ctx.stored_data[report_key]

        photo_data_len = addr.NUM_REPORT_SCORES * addr.PHOTO_DATA_SIZE
        # Separated into two reads because asyncio has a 64KiB limit
        (scores, photo_data1) = await emu.read(ctx, [
            (addr.REPORT_SCORES, addr.NUM_REPORT_SCORES * 4, 'u32'),
            (addr.PHOTO_DATA, photo_data_len // 2, 's32'),
        ])
        (photo_data2, ) = await emu.read(ctx, [
            (addr.PHOTO_DATA + photo_data_len // 2, photo_data_len // 2, 's32'),
        ])

        photo_data_raw = photo_data1 + photo_data2
        photo_data_int_count = addr.PHOTO_DATA_SIZE // 4
        photo_data = [photo_data_raw[i:i+photo_data_int_count] for i in range(0, len(photo_data_raw), photo_data_int_count)]

        pkmn_report = {}
        mailbox_busy = False
        for pokemon_name in ALL_INGAME_POKEMON:
            slot = POKEMON_TO_SLOTS[pokemon_name][0] - 1
            prev_info = prev_report.get(pokemon_name, {'score': 0, 'pic': None})
            slot_empty = photo_data[slot][1] == -1

            if slot_empty:
                # The game does not have a photo
                pkmn_report[pokemon_name] = prev_info
                if prev_info['score'] <= 0 or prev_info['pic'] is None: continue

                if mailbox_busy: continue
                mailbox_busy = (await emu.read(ctx, [(addr.RESTORE_SLOT, 4, 's32')]))[0][0] != -1
                if mailbox_busy: continue

                try:
                    photo_data_ints = self.decode_photo_data(prev_info['pic'])
                except Exception as ex:
                    logger.error(f'Stored photo data for slot {slot} could not be decoded: {ex}')
                    pkmn_report[pokemon_name] = {'score': 0, 'pic': None}
                    continue
                
                if len(photo_data_ints) * 4 != addr.PHOTO_DATA_SIZE:
                    logger.error(f'Stored photo data for slot {slot} mismatched with expected photo data size: {len(photo_data_ints)*4} != {addr.PHOTO_DATA_SIZE}')
                    pkmn_report[pokemon_name] = {'score': 0, 'pic': None}
                    continue

                await emu.write(ctx, [
                    (addr.RESTORE_SCORE, [prev_info['score']], 'u32'),
                    (addr.RESTORE_DATA,  photo_data_ints, 's32'),
                    (addr.RESTORE_SLOT,  [slot], 's32'),
                ])
                mailbox_busy = True  # one restore per tick
            else:
                # The game has a photo
                try:
                    prev_ints = self.decode_photo_data(prev_info['pic']) if prev_info['pic'] is not None else None
                except Exception as ex:
                    logger.error(f'Stored photo data for slot {slot} could not be decoded: {ex}')
                    pkmn_report[pokemon_name] = {'score': 0, 'pic': None}
                    continue
                    
                if scores[slot] != prev_info['score'] or photo_data[slot] != prev_ints:
                    pkmn_report[pokemon_name] = {'score': scores[slot], 'pic': self.encode_photo_data(photo_data[slot])}
                else:
                    pkmn_report[pokemon_name] = prev_info

        if pkmn_report != prev_report:
            await ctx.send_msgs([{
                "cmd": "Set",
                "key": report_key,
                "default": {},
                "want_reply": True,
                "operations": [{"operation": "update", "value": pkmn_report}]
            }])

        return pkmn_report

    def encode_photo_data(self, photo_data: list[int]) -> str:
        bytes = b''.join(x.to_bytes(4, 'big', signed=True) for x in photo_data)
        return base64.b64encode(zlib.compress(bytes)).decode('utf-8')

    def decode_photo_data(self, pic_str: str) -> list[int]:
        bytes = zlib.decompress(base64.b64decode(pic_str.encode('utf-8')))
        return [int.from_bytes(bytes[i:i+4], 'big', signed=True) for i in range(0, len(bytes), 4)]

    async def receive_snap_items(self, emu: PokemonSnapGenericEmuClient, ctx: CommonContext):
        await emu.write(ctx, [
            (addr.CAN_USE_OVERRIDE, [0], "u32"),
            (addr.COURSE_OVERRIDE, [0], "u32")
        ])

        can_use_mask = 0
        can_use_per_course_mask = [0] * len(ALL_LEVELS)
        course_mask = 0
        film = ctx.slot_data['starting_film']
        sign_pic_count = 0
        pokemon_pic_count = 0
        prog_scoring_count = 0
        map_fragments = defaultdict(int)
        for net_item in ctx.items_received:
            if not ctx.finished_game and net_item.item == VICTORY_ITEM_ID:
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                ctx.finished_game = True
                await emu.write(ctx, [(addr.DIALOG_REQUEST_FLAGS, [0x80], "u32")])
                if ctx.slot_data['good_technique_mew_photo'] and ctx.slot_data['photo_bonuses'] != PhotoBonusChecks.option_none:
                    logger.info("Mew photographed with good technique - goal complete!")
                else:
                    logger.info("Mew photographed - goal complete!")

            name = _code_to_name.get(net_item.item)
            if name is None:
                continue
            if name in addr.CAN_USE_FLAGS:
                can_use_mask |= addr.CAN_USE_FLAGS[name]
            elif name in addr.CAN_USE_PER_COURSE_FLAGS:
                i, flag = addr.CAN_USE_PER_COURSE_FLAGS[name]
                can_use_per_course_mask[i] |= flag
            elif name in addr.COURSE_IDS:
                course_mask |= 1 << addr.COURSE_IDS[name]
            elif name in map(fragment, ALL_MAIN_LEVELS):
                map_fragments[name] += 1
                if map_fragments[name] >= ctx.slot_data['map_fragments']:
                    course_mask |= (1 << addr.COURSE_IDS[unfragment(name)])
            elif name == FILM_UPGRADE:
                film = min(film + ctx.slot_data['film_upgrade_amount'], ctx.slot_data['maximum_film'])
            elif name in SIGN_PIC_NAMES:
                sign_pic_count += 1
            elif name in POKEMON_PIC_NAMES:
                pokemon_pic_count += 1
            elif name == PROG_SCORING:
                prog_scoring_count += 1

        REPORT_KEY = f'POKEMON_SNAP_PKMN_REPORT_{ctx.team}_{ctx.slot}'
        pkmn_report = ctx.stored_data.get(REPORT_KEY, {})
        report_count = sum(1 for value in pkmn_report.values() if value['score'] > 0)
        report_score = sum(value['score'] for value in pkmn_report.values())

        can_reach_rainbow_cloud = (
            (RainbowCloudUnlocks.POKEMON_PICTURES not in ctx.slot_data['rainbow_cloud_unlocks']  or pokemon_pic_count >= ctx.slot_data["pokemon_pictures_required"]) and
            (RainbowCloudUnlocks.SIGN_PICTURES not in ctx.slot_data['rainbow_cloud_unlocks']     or sign_pic_count >= ctx.slot_data["sign_pictures_required"]) and
            (RainbowCloudUnlocks.PKMN_REPORT_COUNT not in ctx.slot_data['rainbow_cloud_unlocks'] or report_count >= ctx.slot_data["report_count_goal"]) and
            (RainbowCloudUnlocks.PKMN_REPORT_SCORE not in ctx.slot_data['rainbow_cloud_unlocks'] or report_score >= ctx.slot_data["report_score_goal"] * 1000)
        )

        if can_reach_rainbow_cloud:
            course_mask |= 1 << addr.COURSE_IDS[LVL_CLOUD]
            if self.should_play_cloud_dialog:
                self.should_play_cloud_dialog = False
                stored_request_flags = (await emu.read(ctx, [(addr.DIALOG_REQUEST_FLAGS, 4, "u32")]))[0][0]
                await emu.write(ctx, [(addr.DIALOG_REQUEST_FLAGS, [stored_request_flags | 1], "u32")])

        if ctx.slot_data['left_bumper_to_start_stop'] == PressLToStop.option_start_with:
            can_use_mask |= addr.CAN_USE_FLAGS[L_TO_STOP]
        
        # Check wonderful/multiple scoring unlocks
        scoring_type = ctx.slot_data['photo_scoring']
        if scoring_type == PhotoScoring.option_vanilla:
            can_use_mask |= addr.CAN_USE_FLAGS[WDFL_SCORING] | addr.CAN_USE_FLAGS[MULT_SCORING]
        elif scoring_type == PhotoScoring.option_separate:
            can_use_mask |= addr.CAN_USE_FLAGS[WDFL_SCORING] | addr.CAN_USE_FLAGS[MULT_SCORING] | addr.CAN_USE_FLAGS[MULT_WO_WDFL]
        elif ctx.slot_data['photo_scoring'] == PhotoScoring.option_progressive_unlocks:
            if prog_scoring_count >= 1: can_use_mask |= addr.CAN_USE_FLAGS[WDFL_SCORING]
            if prog_scoring_count >= 2: can_use_mask |= addr.CAN_USE_FLAGS[MULT_SCORING]
        elif ctx.slot_data['photo_scoring'] == PhotoScoring.option_separate_unlocks:
            can_use_mask |= addr.CAN_USE_FLAGS[MULT_WO_WDFL]

        if self.camera_inversion is None:
            self.camera_inversion = 1 if ctx.slot_data['camera_inversion'] else 0

        camera_inversion_flags = (await emu.read(ctx, [(addr.CAMERA_INVERSION, 4, 'u32')]))[0][0]
        change_pending = camera_inversion_flags & addr.CAMERA_INVERSION_REQUEST_FLAG
        change_acked = camera_inversion_flags & addr.CAMERA_INVERSION_ACK_FLAG
        if not change_pending and (not change_acked or (camera_inversion_flags & 0x01) != self.camera_inversion):
            camera_inversion_flags = self.camera_inversion | addr.CAMERA_INVERSION_REQUEST_FLAG

        await emu.write(ctx, [
            (addr.CAN_USE_MASK, [can_use_mask], "u32"),
            (addr.CAN_USE_PER_COURSE_MASK, can_use_per_course_mask, "u32"),
            (addr.COURSE_UNLOCK_MASK, [course_mask], "u32"),
            (addr.MAX_FILM, [film], "u32"),
            (addr.CAMERA_INVERSION, [camera_inversion_flags], "u32"),
            (addr.POKEMON_PIC_COUNT,  [pokemon_pic_count], "u32"),
            (addr.SIGN_PIC_COUNT,     [sign_pic_count], "u32"),
            (addr.REPORT_COUNT_TOTAL, [report_count], "u32"),
            (addr.REPORT_SCORE_TOTAL, [report_score], "u32"),
            (addr.POKEMON_PIC_GOAL,  [ctx.slot_data['pokemon_pictures_required'] if RainbowCloudUnlocks.POKEMON_PICTURES  in ctx.slot_data['rainbow_cloud_unlocks'] else 0], "u32"),
            (addr.SIGN_PIC_GOAL,     [ctx.slot_data['sign_pictures_required']    if RainbowCloudUnlocks.SIGN_PICTURES     in ctx.slot_data['rainbow_cloud_unlocks'] else 0], "u32"),
            (addr.REPORT_COUNT_GOAL, [ctx.slot_data['report_count_goal']         if RainbowCloudUnlocks.PKMN_REPORT_COUNT in ctx.slot_data['rainbow_cloud_unlocks'] else 0], "u32"),
            (addr.REPORT_SCORE_GOAL, [ctx.slot_data['report_score_goal'] * 1000  if RainbowCloudUnlocks.PKMN_REPORT_SCORE in ctx.slot_data['rainbow_cloud_unlocks'] else 0], "u32"),
        ])

    def get_photo_hints(self, ctx: CommonContext) -> list[tuple[str, int]]:
        # Logic lives in Universal Tracker's regenerated world; without UT there is nothing to compare against
        tracker_core = getattr(ctx, 'tracker_core', None)
        world = tracker_core.get_current_world() if tracker_core is not None else None
        if world is None:
            logger.info('Photo hints require Universal Tracker with your YAML installed.')
            return []
        state = ctx.updateTracker().state
        if state is None:
            return []

        REPORT_KEY = f'POKEMON_SNAP_PKMN_REPORT_{ctx.team}_{ctx.slot}'
        pkmn_report = ctx.stored_data.get(REPORT_KEY) or {}
        achievable_scores = achievable_pokemon_scores(world, state)
        deltas = []
        for species, max_score in achievable_scores.items():
            current_score = pkmn_report.get(species, {}).get('score', 0)
            deltas.append((species, max_score - current_score))
        return deltas
    
    def append_photo_log(self, record: dict) -> None:
        if self.photo_log_path is None: return
        os.makedirs(os.path.dirname(self.photo_log_path), exist_ok=True)
        with open(self.photo_log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record) + "\n")

    def build_roll_record(self, raw_scores: list[PokemonSnapRawScore], run_log: list[PokemonSnapRunEvent], ctx: CommonContext) -> dict:
        level_id = raw_scores[0].level_id if raw_scores else -1

        world = AutoWorldRegister.world_types.get(ctx.game)
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "session": self.photo_log_session,
            "roll": self.photo_rolls_logged,
            "apworld_version": world.world_version.as_simple_string() if world else None,
            "seed_name": ctx.seed_name,
            "slot": ctx.slot,
            "level_id": level_id,
            "photo_scoring": ctx.slot_data.get("photo_scoring"),
            "hard_logic": ctx.slot_data.get("hard_logic"),
            "events": [{"frame": event.frame, "type": run_event_name(event.type)} for event in run_log],
            "photos": [photo_record(i, raw_score, run_log) for i, raw_score in enumerate(raw_scores) if raw_score.species_slot > 0],
        }

    async def log_photo_roll(self, emu: PokemonSnapGenericEmuClient, ctx: CommonContext):
        photo_count = min((await emu.read(ctx, [(addr.PHOTO_COUNT, 4, 'u32')]))[0][0], NUM_ROLL_PHOTOS)
        raw_scores = []
        if photo_count > 0:
            raw_score_ints = (await emu.read(ctx, [(addr.RAW_SCORES, photo_count * RAW_SCORE_SIZE * 2, "u16")]))[0]
            raw_scores = [PokemonSnapRawScore(*raw_score_ints[i:i+RAW_SCORE_SIZE]) for i in range(0, photo_count * RAW_SCORE_SIZE, RAW_SCORE_SIZE)]

        event_count = min((await emu.read(ctx, [(addr.RUN_EVENT_COUNT, 4, 'u32')]))[0][0], MAX_RUN_EVENTS)
        run_log = []
        if event_count > 0:
            run_log_ints = (await emu.read(ctx, [(addr.RUN_EVENTS, event_count * RUN_LOG_SIZE * 2, "u16")]))[0]
            run_log = [PokemonSnapRunEvent(*run_log_ints[i:i+RUN_LOG_SIZE]) for i in range(0, event_count * RUN_LOG_SIZE, RUN_LOG_SIZE)]

        try:
            self.photo_rolls_logged += 1
            self.append_photo_log(self.build_roll_record(raw_scores, run_log, ctx))
        except Exception as ex:
            logger.error(f"Failed to write to the photo log: {ex}")

        await emu.write(ctx, [(addr.ROLL_COUNT, [0], "u32")])
