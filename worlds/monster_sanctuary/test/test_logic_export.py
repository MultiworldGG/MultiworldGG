"""The logic sent to the game (slot data "logic") must agree with AP's own rules.

evaluate() below is the same algorithm the game mod runs (LogicTracker.cs):
reach regions from "Menu" over entrances whose clauses hold, collect events in
reached regions, repeat until nothing changes. For many random item sets the
locations it calls "in logic" must be exactly the ones AP can reach.
"""
import ast
from collections import Counter
from random import Random

from BaseClasses import CollectionState
from test.bases import WorldTestBase


def _token_expr(expr: str, tokens: dict, have: Counter) -> bool:
    def run(node):
        if isinstance(node, ast.BoolOp):
            parts = (run(v) for v in node.values)
            return all(parts) if isinstance(node.op, ast.And) else any(parts)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not run(node.operand)
        name = node.id
        if name in tokens["items"]:
            item, count = tokens["items"][name]
            return have[item] >= count
        return any(all(have[item] >= n for item, n in way) for way in tokens["obstacles"][name])
    text = expr.replace("&", " and ").replace("|", " or ").replace("!", " not ")
    return run(ast.parse(text, mode="eval").body)


def evaluate(logic: dict, received: Counter):
    have = Counter(received)
    reach = {logic["start"]}
    got = set()
    tokens = logic["tokens"]

    def ok(clauses):
        for clause in clauses:
            if isinstance(clause, str):
                if not _token_expr(clause, tokens, have):
                    return False
            elif "has" in clause:
                if have[clause["has"]] < clause["n"]:
                    return False
            elif "reach" in clause:
                if not any(r in reach for r in clause["reach"]):
                    return False
            elif "reach_all" in clause:
                if not all(r in reach for r in clause["reach_all"]):
                    return False
            # "unknown": treated as met
        return True

    changed = True
    while changed:
        changed = False
        for row in logic["entrances"]:
            if row[0] in reach and row[1] not in reach and ok(row[2] if len(row) > 2 else []):
                reach.add(row[1])
                changed = True
        for i, (region, item, clauses) in enumerate(logic["events"]):
            if i not in got and region in reach and ok(clauses):
                got.add(i)
                have[item] += 1
                changed = True
    return {int(lid) for lid, row in logic["locations"].items()
            if row[0] in reach and ok(row[1] if len(row) > 1 else [])}


class LogicExportBase(WorldTestBase):
    game = "Monster Sanctuary"

    def check_matches(self, rounds=12):
        world = self.multiworld.worlds[1]
        logic = world.fill_slot_data()["logic"]
        self.assertFalse(any("unknown" in c for row in logic["entrances"] for c in (row[2] if len(row) > 2 else [])
                             if isinstance(c, dict)), "base world rules all have a copy")
        events = [loc for loc in self.multiworld.get_locations(1) if loc.address is None]
        progression = [item for item in self.multiworld.itempool if item.player == 1 and item.advancement]
        rng = Random(1234)
        for round_ in range(rounds):
            picked = rng.sample(progression, rng.randint(0, len(progression)))
            state = CollectionState(self.multiworld)
            for item in picked:
                state.collect(item, prevent_sweep=True)
            state.sweep_for_advancements(locations=events)
            ap = {loc.address for loc in self.multiworld.get_locations(1)
                  if loc.address is not None and loc.can_reach(state)}
            ours = evaluate(logic, Counter(item.name for item in picked)
                            + Counter(item.name for item in self.multiworld.precollected_items[1]))
            names = self.multiworld.worlds[1].location_id_to_name
            self.assertEqual(sorted(names[i] for i in ap - ours), [], f"round {round_}: AP reaches, export does not")
            self.assertEqual(sorted(names[i] for i in ours - ap), [], f"round {round_}: export reaches, AP does not")


class TestLogicExportDefault(LogicExportBase):
    def test_matches_ap(self):
        self.check_matches()


class TestLogicExportRandomMonsters(LogicExportBase):
    options = {"monrangrp": 6, "goal": 1, "champreq": 10}

    def test_matches_ap(self):
        self.check_matches()


class TestLogicExportAbilityLockProgression(LogicExportBase):
    options = {"ability_lock": 4}

    def test_matches_ap(self):
        self.check_matches()


class TestLogicExportAbilityLockCombo(LogicExportBase):
    options = {"ability_lock": 5, "monrangrp": 2}

    def test_matches_ap(self):
        self.check_matches()


class TestLogicExportAbilityLockSpecies(LogicExportBase):
    options = {"ability_lock": 3}

    def test_matches_ap(self):
        self.check_matches()
