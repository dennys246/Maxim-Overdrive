"""Step P's retry-chain reader (owner, 2026-12-29, "do the preserve and analysis"): every attempt checked again as the
scorer checks one, the objects it counts the objects the scorer scored, and the repair and shrink counts as the chain
says."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import test_specgen1c_panel as panel_tests
from _runs1c import STAGE1B_PROVENANCE, entry, make_run, tree
from specgen1b import provenance as provenance_1b
from specgen1c import chains, runsets

runs, rs = panel_tests.runs, panel_tests.rs  # the panel's run fixtures, by name


@pytest.fixture(autouse=True)
def _fixed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    monkeypatch.setattr(runsets, "current_tree", tree)


OV, PR, OB = (5, "parts_overlap"), (3, "plan_rest"), (3, "plan_budget")  # a step-5 rule fault; two step-3 faults
BUDGET = (4, "over_budget")  # step 4's, as the panel runs record it


def _a(
    faults: tuple[tuple[int, str], ...] = (), prims: int | None = 4, h: float = 1.0, m1: bool = True
) -> chains.Attempt:
    stop = next((step for step, _ in faults if step < 5), chains.ALL_RAN)  # a step 1-4 fault stops the attempt
    klass = "plan_fault" if stop < 5 else "accepted" if prims else "refused"
    return chains.Attempt(klass, faults, stop, None if prims is None else (prims, h), m1)


def test_height_spans_boxes_and_cylinders() -> None:
    spec = {
        "primitives": [
            {"kind": "box", "min_m": [0, 0, 0.1], "max_m": [1, 1, 0.5]},
            {"kind": "cylinder", "center_xy_m": [0, 0], "radius_m": 0.1, "z_m": [0.4, 1.3]},
        ]
    }
    assert chains.height(spec) == pytest.approx(1.2)


def test_a_fault_counts_as_cleared_only_when_the_next_attempt_lacks_its_code() -> None:
    t = chains.Tally()
    chain = [_a((OV, OV, PR)), _a((OV,)), _a()]
    chains.add(t, "f44", chain, 2)
    # overlap seen before two retries (counted once per attempt), cleared on the second; plan_rest cleared at once
    assert (t.seen_before_retry["parts_overlap"], t.cleared["parts_overlap"]) == (2, 1)
    assert (t.seen_before_retry["plan_rest"], t.cleared["plan_rest"]) == (1, 1)
    assert t.faults["parts_overlap"] == 3


def test_a_retry_that_stops_before_the_faults_step_neither_clears_nor_keeps_it() -> None:
    t = chains.Tally()
    # an overlap, then a plan fault: step 5 never ran, so the overlap is unknown; then an overlap again, then none
    chains.add(t, "f44", [_a((OV,)), _a((PR,), prims=None, m1=False), _a((OV,)), _a()], 3)
    assert (t.seen_before_retry["parts_overlap"], t.cleared["parts_overlap"]) == (1, 1)
    assert t.unchecked["parts_overlap"] == 1
    # a step-3 fault, then another step-3 fault: step 3 ran but stopped on the other, so this one is unknown too
    chains.add(t, "m23", [_a((PR,), prims=None), _a((OB,), prims=None)], None)
    assert (t.seen_before_retry["plan_rest"], t.unchecked["plan_rest"]) == (1, 1)
    assert (
        "- not counted, the next attempt stopped before the fault's step: parts_overlap 1, plan_rest 1"
        in chains.report("p", t)
    )


def test_the_object_counted_is_the_scored_attempt_not_the_last() -> None:
    t = chains.Tally()
    chains.add(t, "g19", [_a(prims=7, h=1.1), _a((BUDGET,), prims=None, m1=False)], 0)
    chains.add(t, "g19", [_a(prims=3, h=0.2, m1=False)], None)  # nothing scored: no object
    assert t.made == 1
    assert t.by_prompt == {"g19": [(7, 1.1)]}


def test_shrinking_compares_a_chains_first_and_last_checked_objects() -> None:
    t = chains.Tally()
    chains.add(t, "f44", [_a(prims=10, h=1.2), _a(prims=None), _a(prims=5, h=0.22)], 2)
    chains.add(t, "f16", [_a(prims=6, h=0.8)], 0)  # one object: nothing to compare
    assert t.shrink == [(10, 5, 1.2, 0.22)]
    assert any("1 end with fewer primitives, 1 lower" in line for line in chains.report("p", t))
    flat = chains.Tally()
    chains.add(flat, "g07", [_a(prims=2, h=0.0), _a(prims=1, h=0.0)], 1)  # no height to divide by: said, not a crash
    assert any("height none (every first object is flat)" in line for line in chains.report("p", flat))


def test_the_objects_it_counts_are_the_ones_the_scorer_scored(runs: list[Path], rs: runsets.RunSet) -> None:
    name, t = chains.tally(runs[0])
    want = [o for o in rs.outcomes if o.name == name]
    assert (t.samples, t.made) == (len(want), sum(o.m1_pass for o in want))
    assert sum(len(v) for v in t.by_prompt.values()) == t.made


def test_the_tool_reports_each_run_and_refuses_what_it_cant_read(
    runs: list[Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert chains.main([str(runs[0])]) == 0
    out = capsys.readouterr().out
    assert out.startswith("## p5-b3\n")
    assert "cleared on the next attempt" in out
    assert chains.main([str(tmp_path / "gone.jsonl")]) == 2
    assert "isn't a run file" in capsys.readouterr().err
    batch = make_run(tmp_path, entry("p5-b3"), "P", 1)
    assert chains.main([str(batch)]) == 2
    assert "isn't a panel run" in capsys.readouterr().err
    garbled = tmp_path / "garbled.jsonl"
    garbled.write_bytes(b"\xff\xfe\n")  # undecodable on every OS and user (a chmod is not, as root or on Windows)
    # The run reader refuses it, no traceback. That reader turns an OS error into the same refusal, which
    # test_specgen1c_judge.py's missing verdicts file shows; so chains needs no catch of its own (Arch N5)
    assert chains.main([str(garbled)]) == 2
    assert "not a readable" in capsys.readouterr().err
