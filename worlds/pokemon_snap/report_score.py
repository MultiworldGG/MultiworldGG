from collections import defaultdict

from rule_builder.rules import CanReachLocation, CollectionState, True_
from worlds.AutoWorld import LogicMixin
from .constants import GAME_NAME
from .locations import special_pose_scores, regular_pose, wonderful, multiple, \
    HARD_LOCATIONS, HARD_POSES, RNG_LOCATIONS, RNG_POSES, POKEMON_LOCATION_TO_SPECIES, PokemonSnapLocationCategory as Category
from .options import PhotoScoring
from .rules import LOCATION_RULES, wonderful_requirement, multiple_requirement
from .poses import PokemonSnapPoseData
from .shots import SHOTS, Shot

class PokemonSnapReportScoreLogic(LogicMixin):
    pokemon_snap_report_scores: dict[int, int | None]

    def init_mixin(self, multiworld):
        self.pokemon_snap_report_scores = {player: None for player in multiworld.get_game_players(GAME_NAME)}

    def copy_mixin(self, new_state):
        new_state.pokemon_snap_report_scores = self.pokemon_snap_report_scores.copy()
        return new_state

    def pokemon_snap_report_score(self, player: int) -> int:
        score = self.pokemon_snap_report_scores[player]
        if score is None:
            score = achievable_report_score(self.multiworld.worlds[player], self)
            self.pokemon_snap_report_scores[player] = score
        return score


def achievable_pokemon_scores(world, state: CollectionState) -> dict[str, int]:
    if not getattr(world, 'scores_by_species', False):
        return {}

    wdfl = world.wonderful_requirement(state)
    mult = world.multiple_requirement(state)
    best_by_species = {}
    for species, locations in world.scores_by_species.items():
        max_score = 0
        for reachable, scores in locations.items():
            if not reachable(state): continue
            for score, rule in scores[(wdfl, mult)]:
                if rule(state):
                    max_score = max(max_score, score)
                    break
        best_by_species[species] = max_score
    return best_by_species


def achievable_report_score(world, state: CollectionState):
    return sum(achievable_pokemon_scores(world, state).values())


def build_scores_by_species(world):
    '''
    At world gen time, we generate a table that looks like this:
        POSSIBLE_SCORES = {
        'Butterfree': {
            CanReachLocation('Butterfree'): {
                (False, False): [
                    (1940, None)
                ],
                (True, False): [
                    (1940*2, None)
                ],
                (False, True): [
                    (1800+440, None)
                ],
                (True, True): [
                    (1800*2 + 440, None)
                ]
            }
        },
        ...
        'Pikachu': {
            CanReachLocation('Pikachu (Beach)'): {
                (False, False): [ ... ],
                (True, False): [ ... ],
                (False, True): [ ... ],
                (True, True): [ ... ],
            },
            CanReachLocation('Pikachu (Tunnel)'): {
                ...
            },
            CanReachLocation('Pikachu (River)'): {
                ...
            },
            CanReachLocation('Pikachu (Cave)'): {
                ...
            },
        }
        ...
        }
    and here the tuples represent (wonderful, multiple) scoring.
    '''
    exclusions = set()
    if not world.options.include_hard_photos: exclusions.update(HARD_LOCATIONS)
    if not world.options.include_hard_poses:  exclusions.update(HARD_POSES)
    if not world.options.include_rng_photos:  exclusions.update(RNG_LOCATIONS)
    if not world.options.include_rng_poses:   exclusions.update(RNG_POSES)

    fudge_multiplier = 0.95 if world.options.hard_logic else 0.75
    mult_wo_wdfl = world.options.photo_scoring.value in (PhotoScoring.option_separate, PhotoScoring.option_separate_unlocks)
    boolean_pairs = [(False, False), (True, False), (True, True)]
    if mult_wo_wdfl:
        boolean_pairs.append((False, True))

    scores_by_species = defaultdict(dict)
    for location, species in POKEMON_LOCATION_TO_SPECIES.items():
        scores = defaultdict(list)
        for wdfl, mult in boolean_pairs:
            resolved_shots = resolve_shots(world, location, wdfl, mult, mult_wo_wdfl, fudge_multiplier, exclusions)
            if resolved_shots:
                scores[(wdfl, mult)] = resolved_shots
        scores_by_species[species][CanReachLocation(location).resolve(world)] = scores
    world.scores_by_species = scores_by_species
    world.wonderful_requirement = wonderful_requirement(world).resolve(world)
    world.multiple_requirement  = multiple_requirement(world).resolve(world)


def resolve_shots(world, location: str, wdfl: bool, mult: bool, mult_wo_wdfl: bool, fudge: float, exclusions: set[str]):
    resolved = []
    for shot in SHOTS[location]:
        resolved.extend(
            filter(
                lambda t: not t[1].always_false, 
                resolve_shot(world, location, shot, wdfl, mult, mult_wo_wdfl, fudge, exclusions)
            )
        )
    return sorted(resolved, key=lambda t: -t[0])


def resolve_shot(world, location: str, shot: Shot, wdfl: bool, mult: bool, mult_wo_wdfl: bool, fudge: float, exclusions: set[str]):
    scores = [(int(200 * fudge), True_().resolve(world))]

    base_rule = shot.rule
    if isinstance(shot.pose, PokemonSnapPoseData):
        if regular_pose(shot.pose) in exclusions: return scores
        base_rule &= LOCATION_RULES[shot.pose][Category.REGULAR_POSE]
        pose_score = shot.pose.score
    else:
        pose_score = int(shot.pose * fudge)

    special_score = 0
    if shot.special is not None:
        if shot.special in exclusions: return scores
        base_rule &= LOCATION_RULES[shot.special][Category.SPECIAL_POSE]
        special_score = special_pose_scores[shot.special]

    base_score = int(shot.size * fudge) + pose_score + special_score
    scores.append((base_score, base_rule.resolve(world)))

    wdfl_rule = True_()
    can_wdfl = False
    if wdfl and shot.wonderful and wonderful(location) not in exclusions:
        can_wdfl = True
        wdfl_rule = LOCATION_RULES[location][Category.WONDERFUL_PHOTO]
        scores.append((base_score * 2, (base_rule & wdfl_rule).resolve(world)))

    if mult and shot.multiple > 0 and multiple(location) not in exclusions:
        mult_score = int(shot.multiple * fudge)
        mult_rule = LOCATION_RULES[location][Category.MULTIPLE_PHOTO]
        if can_wdfl:
            scores.append((base_score * 2 + mult_score, (base_rule & wdfl_rule & mult_rule).resolve(world)))
        if mult_wo_wdfl:
            scores.append((base_score + mult_score, (base_rule & mult_rule).resolve(world)))
    
    return scores