"""Simulator varied-sim-v1 follows evaluation/varied_data_protocol.md."""

import ast
import json
import math
from collections import Counter
from pathlib import Path

import pytest

from app.release import load_release
from synthetic.varied import (
    GUESS,
    SLIP,
    SPLITS,
    SUFFIXES,
    learner_ids,
    location,
    p_correct,
    simulate,
)

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def release():
    return load_release(ROOT, "learngraph-full-v1")


def run(release, learner):
    g = release.graph
    return simulate(learner, g.order, g.parents, release.activities)


def test_protocol_constants():
    assert SPLITS == (("train", 80), ("development", 30), ("test", 60))
    assert location(0.4) == 0 and location(0.2) == pytest.approx(-0.8)
    assert p_correct(location(0.5), 0.5) == pytest.approx(GUESS + (1 - GUESS - SLIP) / 2)
    assert p_correct(50, 0.2) == pytest.approx(1 - SLIP)
    assert p_correct(-50, 0.6) == pytest.approx(GUESS)
    skill = 0.3
    expected = 0.25 + 0.70 / (1 + math.exp(-1.7 * (skill - 4 * (0.55 - 0.4))))
    assert p_correct(skill, 0.55) == pytest.approx(expected)


def test_learner_ids_are_fixed_unique_and_disjoint():
    ids = learner_ids()
    assert Counter(split for split, _ in ids) == {"train": 80, "development": 30, "test": 60}
    assert len({learner for _, learner in ids}) == 170
    assert ids[0] == ("train", "varied_train_001") and ids[-1] == ("test", "varied_test_060")


def test_simulation_is_deterministic_per_learner(release):
    first = run(release, "varied_train_007")
    second = run(release, "varied_train_007")
    assert first == second
    assert run(release, "varied_train_008") != first


def test_sequences_follow_the_declared_structure(release):
    order = release.graph.order
    for _, learner in learner_ids():
        responses, truth = run(release, learner)
        assert 3 <= truth["concepts_studied"] <= 12
        studied = order[: truth["concepts_studied"]]
        assert list(dict.fromkeys(r["concept_id"] for r in responses)) == list(studied)
        rate = truth["learning_rate"]
        assert 0.05 <= rate <= 0.35
        if truth["gap_concept_id"] is None:
            assert truth["gap_penalty"] == 0
        else:
            assert 1.0 <= truth["gap_penalty"] <= 2.5
        for concept in studied:
            rows = [r for r in responses if r["concept_id"] == concept]
            assert 2 <= len(rows) <= 6
            assert [r["activity"]["id"] for r in rows] == [
                f"{concept}_{s}" for s in SUFFIXES[: len(rows)]
            ]
            step = rate / 2 if concept == truth["gap_concept_id"] else rate
            assert rows[0]["skill_before"] == pytest.approx(truth["initial_skill"][concept])
            for before, after in zip(rows, rows[1:], strict=False):
                assert after["skill_before"] - before["skill_before"] == pytest.approx(step)
            for r in rows:
                assert r["p_correct"] == pytest.approx(
                    p_correct(r["skill_before"], r["activity"]["difficulty"])
                )


def test_initial_skill_combines_ability_offset_gap_and_prerequisite_drag(release):
    g = release.graph
    gaps = 0
    for _, learner in learner_ids():
        _, truth = run(release, learner)
        skill, gap = truth["initial_skill"], truth["gap_concept_id"]
        gaps += gap is not None
        for concept in g.order:
            parents = sorted(g.parents[concept])
            drag = 0.4 * sum(min(0.0, skill[p]) for p in parents) / len(parents) if parents else 0
            expected = (
                truth["ability"]
                + truth["concept_offsets"][concept]
                - (truth["gap_penalty"] if concept == gap else 0)
                + drag
            )
            assert skill[concept] == pytest.approx(expected)
    assert 0 < gaps < 170


def test_scenarios_carry_no_hidden_truth(release):
    from scripts.freeze_varied_data import build

    files = build()
    scenarios = json.loads(files["evaluation/varied-scenarios.v1.json"])
    text = json.dumps(scenarios["cases"])
    for hidden in ("p_correct", "skill_before", "ability", "learning_rate", "gap_concept_id"):
        assert hidden not in text
    assert {e["hints_used"] for c in scenarios["cases"] for e in c["events"]} == {0}
    manifest = json.loads(files["evaluation/varied-manifest.v1.json"])
    assert manifest["model_outputs"].startswith("None")
    assert manifest["split_counts"] == {"train": 80, "development": 30, "test": 60}


def test_production_code_does_not_import_the_simulator():
    for path in (ROOT / "backend/app").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            assert not any(n.split(".")[0] in {"synthetic", "research"} for n in names), path
