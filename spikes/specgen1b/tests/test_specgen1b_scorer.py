"""Stage 1b's scorer, run sets, label formats and labelling sets (brief §5, §7, §8; plan §4, §5, §6; checklist W11;
build round 1's folds)."""

from __future__ import annotations

import argparse
import ast
import dataclasses
import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import generate
import numpy as np
import pytest
import score
import yaml
from _support import (
    ARMS_YAML,
    C2_MODEL,
    CLEAN,
    HEAVY,
    INST,
    NOW,
    OVERLAP,
    PROV,
    TEST_IDS,
    FakeAPI,
    FakeModel,
    Message,
    head,
    pack_for,
)
from specgen1b import (
    HERE,
    drift,
    freeze,
    hosted,
    labels,
    labelsets,
    loop,
    outcomes,
    prompts,
    provenance,
    run,
    runcell,
    runset,
    scorer,
    serve,
    stats,
)
from specgen1b.arms import ARMS, B_ARMS, HOSTED
from specgen1b.instrument import read_instrument
from specgen1b.labels import Label
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey, read_run, sample_record
from specgen1b.strict import FileRefused

ALL_TIERS = bool(os.environ.get("MAXIM_OVERDRIVE_ALL_TIERS"))  # tests/conftest.py's switch, which the gate sets

POOL = {p["id"]: p for p in prompts.tuning_pool()}
TEST_RUN = ("b-arms", "test", None)
SLICE = prompts.slice_ids(2, INST)
R0_CRATE = json.dumps({"intent": "x", "name": "crate", "primitives": [
    {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 50], "material": "wood"}]})  # fmt: skip
R0_HEAVY = json.dumps({"intent": "x", "name": "block", "primitives": [
    {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [100, 100, 100], "material": "concrete"}]})  # fmt: skip


def mk(model: str, arm: str, pid: str, *, m1: bool = True, deg: bool = False, step5: int = 0) -> Outcome:
    pk = "stage1-a3" if arm == "A3" else "p" * 64
    return Outcome(SampleKey(pk, model, arm, pid, 0), "furniture", None, None, "accepted",
                   None, m1, deg, (), step5, 1, True, 1, False, 10, 1.0)  # fmt: skip


def lab(o: Outcome, value: str = "yes", *, weight: float = 1.0, drawn_as: str = "c1", label_set: str = "test") -> Label:
    return Label(label_set, o.key, value, (), drawn_as, weight)


def _run(tmp_path: Path, arm: str, replies: list[str | generate.Reply], ids: list[str], **h: Any) -> Path:
    out = tmp_path / f"{h.get('model', 'S')}-{arm}-{h.get('run_set', ('', '', 1))[2]}.jsonl"
    h.setdefault("run_set", ("b-arms", "tuning", 2))  # SLICE's iteration
    sampler = runcell.b_arm_sampler(FakeModel(replies), pack_for(h["run_set"][1]), ARMS[arm], INST, ARMS_YAML)
    runcell.run_cell(head(arm, **h), out, [POOL[i] for i in ids], sampler, inst=INST)
    return out


def load(paths: list[Path], *, rescore: bool = False) -> tuple[list[Outcome], runset.Context]:
    return runset.load(paths, POOL, INST, PROV["frozen"], NOW, rescore=rescore, test_ids=TEST_IDS)


# --- re-derivation ------------------------------------------------------------------------------------------------


def test_every_verdict_is_re_derived_from_the_raw_replies(tmp_path: Path) -> None:
    out = _run(tmp_path, "B2", [OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY], SLICE[:2])
    h, samples = read_run(out)
    packs = outcomes.packs_by_hash(INST)
    got = [
        outcomes.outcome(s, h, POOL[s["key"]["prompt_id"]], packs=packs, inst=INST, arms_yaml=ARMS_YAML)
        for s in samples
    ]
    assert [(o.m1_pass, o.c1_candidate, o.attempts, o.code, o.s2_codes) for o in got] == [
        (True, True, 2, None, ()),
        (False, False, 4, "over_budget", ("over_budget",)),
    ]
    samples[0]["attempts"][1]["klass"] = "refused"  # a recorded verdict is never read
    samples[0]["scored"] = 0
    o = outcomes.outcome(
        samples[0], h, POOL[samples[0]["key"]["prompt_id"]], packs=packs, inst=INST, arms_yaml=ARMS_YAML
    )
    assert (o.m1_pass, o.scored_disagrees) == (True, True)
    with pytest.raises(FileRefused, match="no pack"):
        outcomes.outcome(samples[0], h, POOL[samples[0]["key"]["prompt_id"]], packs={}, inst=INST, arms_yaml=ARMS_YAML)
    with pytest.raises(FileRefused, match="schema digest"):  # DB5: a header naming another schema than its pack's
        outcomes.outcome(
            samples[0], {**h, "schema_digest": "0" * 64}, POOL[SLICE[0]], packs=packs, inst=INST, arms_yaml=ARMS_YAML
        )


def _a3_record(raw: str, pid: str) -> dict[str, Any]:
    attempt = {
        "raw": raw,
        "finish": "stop",
        "context_overflow": False,
        "prompt_tokens": 1,
        "completion_tokens": 1,
        "wall_s": 0.1,
    }
    key = {"pack": "stage1-a3", "model": "R", "arm": "A3", "prompt_id": pid, "seed": 0}
    prompt = {"stratum": "furniture", "family": None, "seen": None}
    return {"key": key, "prompt": prompt, "scored": 0, "attempts": [attempt]}


def test_the_a3_rerun_is_scored_by_stage_1s_protocol_and_meets_step_5_for_c1() -> None:
    overlap = json.dumps({"intent": "x", "name": "pair", "primitives": [
        {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 40], "material": "wood"},
        {"kind": "box", "min_cm": [20, 0, 0], "max_cm": [60, 40, 40], "material": "wood"}]})  # fmt: skip
    h = head("A3")
    o = outcomes.outcome(_a3_record(overlap, SLICE[0]), h, POOL[SLICE[0]], packs={}, inst=INST, arms_yaml=ARMS_YAML)
    assert (o.m1_pass, o.c0_candidate, o.c1_candidate, o.step5_faults, o.s2_codes) == (
        True,
        True,
        False,
        1,
        ("parts_overlap",),
    )
    o = outcomes.outcome(_a3_record(R0_HEAVY, SLICE[0]), h, POOL[SLICE[0]], packs={}, inst=INST, arms_yaml=ARMS_YAML)
    assert o.s2_codes == ("over_budget",)  # WB9: the A3 rerun's S2 counts steps 2 to 4 too, as the B arms' does


def test_an_overflowed_attempt_is_re_derived_as_truncated(tmp_path: Path) -> None:
    # X8, O5: the server reports an overflow as an empty reply with no finish; re-derived, it is truncated, as the loop
    # judged it, not a parse failure.
    overflow = generate.Reply("", None, 0, None, None, context_overflow=True)
    ((o,), _) = load([_run(tmp_path, "B2", [overflow], SLICE[:1])])
    assert (o.klass, o.scored_disagrees) == ("truncated", False)


def test_an_overflowed_a3_attempt_is_re_derived_as_truncated(tmp_path: Path) -> None:
    # XN3: the A3 rerun's twin of X8's mapping, read by stage 1's classify.
    out = tmp_path / "a3.jsonl"
    server: Any = _Server([generate.Reply("", None, 0, None, None, context_overflow=True)])
    runcell.run_cell(head("A3"), out, [POOL[SLICE[0]]], runcell.a3_sampler(server, ARMS_YAML, INST), inst=INST)
    ((o,), _) = load([out])
    assert o.klass == "truncated"


def test_c2_is_re_derived_without_the_grammar_it_ran_without(tmp_path: Path) -> None:
    # X16, O6: a C2 run without the provider's constraint (its schema digest null) is parsed as A0, so prose around its
    # JSON parses; the shipped C2 runs constrained (O110), which test_the_scorer_scores_and_draws_alike... covers.
    attempts = loop.run_sample(FakeModel(["Sure. " + CLEAN]), pack=pack_for("test"), arm=ARMS["C2"], prompt_text="x",
                               seed=0, inst=INST, arms_yaml=ARMS_YAML, constrained=False)  # fmt: skip
    pid = TEST_IDS[0]
    out = tmp_path / "c2.jsonl"
    h = head("C2", run_set=("c2", "test", None), schema_digest=None)
    key = SampleKey(h["pack"]["key"], h["model"]["id"], "C2", pid, 0)
    rows = [h, sample_record(key, POOL[pid], attempts, loop.scored(attempts))]
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))  # fmt: skip
    ((o,), _) = load([out])
    assert (o.m1_pass, o.attempts, o.scored_disagrees) == (True, 1, False)


def test_c2_is_re_derived_under_the_full_schema_the_loop_held_it_to(tmp_path: Path) -> None:
    # O110: the scorer holds a C2 reply to the arm's full schema as the loop did, so the scored attempt agrees.
    off = CLEAN.replace('"name": "a"', '"name": "SEAT!!"')
    assert off != CLEAN
    attempts = loop.run_sample(FakeModel([off, CLEAN]), pack=pack_for("test"), arm=ARMS["C2"], prompt_text="x", seed=0,
                               inst=INST, arms_yaml=ARMS_YAML)  # fmt: skip
    assert [a["klass"] for a in attempts] == ["parse_failure", "accepted"]
    pid = TEST_IDS[0]
    out = tmp_path / "c2.jsonl"
    h = head("C2", run_set=("c2", "test", None))
    key = SampleKey(h["pack"]["key"], h["model"]["id"], "C2", pid, 0)
    out.write_text("".join(json.dumps(r) + "\n" for r in [h, sample_record(key, POOL[pid], attempts, 1)]))
    ((o,), _) = load([out])
    assert (o.m1_pass, o.attempts, o.scored_disagrees) == (True, 2, False)


def test_s2_counts_steps_2_to_5_and_never_a_parse_failure(tmp_path: Path) -> None:
    # WB9: brief §5's S2 is steps 2 to 5; a B arm whose every attempt fails to parse adds nothing to it.
    out = _run(tmp_path, "B1", ["{not json"] * 4, SLICE[:1])
    ((o,), _) = load([out])
    assert (o.klass, o.s2_codes) == ("parse_failure", ())


def test_a_degenerate_m1_pass_is_no_candidate(tmp_path: Path) -> None:
    single = next(pid for pid in TEST_IDS if POOL[pid]["stratum"] == "furniture" and not POOL[pid].get("single_ok"))
    out = _run(tmp_path, "B0", [R0_CRATE], [single], run_set=TEST_RUN)
    ((o,), _) = load([out])
    assert (o.m1_pass, o.degenerate, o.c0_candidate) == (True, True, False)


# --- one run set (DB1, WB1, X4), on the tree it ran on (DB2, X5) ---------------------------------------------------


def test_cell_metrics_report_m1_s1_s2_s3_and_the_candidates(tmp_path: Path) -> None:
    out = _run(tmp_path, "B1", [OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY], SLICE[:3])
    outs, ctx = load([out])
    assert (ctx.split, ctx.iteration, ctx.moved) == ("tuning", 2, ())
    m = scorer.cell_metrics(("S", "B1"), outs, INST)
    assert m["m1"]["rate"] == pytest.approx(2 / 3)
    assert m["s1_rules_pass"]["rate"] == pytest.approx(1 / 2)  # B1 kept the overlap: no H2
    assert m["s2_fault_mix"] == {"over_budget": 1, "parts_overlap": 1}
    assert m["c1_candidate"]["rate"] == pytest.approx(1 / 3)
    with pytest.raises(FileRefused, match="other frozen files"):
        runset.load([out], POOL, INST, {"stage1": {}, "stage1b": {}}, NOW, rescore=False, test_ids=None)
    with pytest.raises(FileRefused, match="two run files"):
        load([out, out])


class _Server:
    def __init__(self, replies: list[str]) -> None:
        self.model = FakeModel(replies)

    def chat(self, body: dict[str, Any]) -> Any:
        return self.model(body)[0]


def test_a_run_set_is_one_split_one_iteration_and_one_pack_per_cell(tmp_path: Path) -> None:
    k1 = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1])
    k3 = _run(tmp_path, "B1", [CLEAN], prompts.slice_ids(3, INST)[:1], run_set=("b-arms", "tuning", 3))
    with pytest.raises(FileRefused, match="more than one split or iteration"):
        load([k1, k3])
    test = _run(tmp_path, "B1", [CLEAN], TEST_IDS[:1], run_set=("b-arms", "test", None))
    with pytest.raises(FileRefused, match="more than one split or iteration"):
        load([k1, test])
    a3_test = tmp_path / "a3.jsonl"
    runcell.run_cell(head("A3", run_set=("a3-rerun", "test", None)), a3_test, [POOL[TEST_IDS[0]]],
                 runcell.a3_sampler(_Server([R0_CRATE]), ARMS_YAML, INST), inst=INST)  # type: ignore[arg-type]  # fmt: skip
    with pytest.raises(FileRefused, match="reads the A3 rerun of dev"):
        load([k1, a3_test])
    assert load([test, a3_test])[1].split == "test"
    other = tmp_path / "other"
    other.mkdir()
    twin = _run(other, "B1", [CLEAN], SLICE[1:2], pack={"number": 2, "sha256": "9" * 64, "key": "9" * 64})
    with pytest.raises(FileRefused, match="more than one pack"):
        load([k1, twin])


def test_a_run_set_reads_one_pack_across_its_b_arms_and_c2(tmp_path: Path) -> None:
    # WB1, DD2: one pack per iteration, not per (model, arm).
    b0 = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1])
    b1 = _run(tmp_path, "B1", [CLEAN], SLICE[:1], pack={"number": 2, "sha256": "9" * 64, "key": "9" * 64})
    with pytest.raises(FileRefused, match="more than one pack"):
        load([b0, b1])


def test_a_run_is_held_to_the_prompts_its_kind_samples(tmp_path: Path) -> None:
    # AD1, WD5: the header's ids are the frozen choice's, and every sample is of one of them.
    shuffled = {"source": "slice", "sha256": "x", "ids": SLICE[::-1]}
    with pytest.raises(FileRefused, match="header's prompts"):
        load([_run(tmp_path, "B0", [R0_CRATE], SLICE[:1], prompts=shuffled)])
    off = next(p for p in prompts.slice_ids(1, INST) if p not in SLICE)
    with pytest.raises(FileRefused, match="doesn't sample"):
        load([_run(tmp_path, "B1", [CLEAN], [off])])
    test = _run(tmp_path, "B2", [CLEAN], TEST_IDS[:1], run_set=TEST_RUN)
    with pytest.raises(FileRefused, match="sealed test prompts"):
        runset.load([test], POOL, INST, PROV["frozen"], NOW, rescore=False, test_ids=None)
    assert load([test])[1].split == "test"


@pytest.mark.parametrize(
    ("arm", "run_set", "over"),
    [
        ("B2", ("a3-rerun", "dev", None), {}),  # TD3: a B arm relabelled as the A3 rerun
        ("B2", ("c2", "test", None), {}),
        ("A3", ("b-arms", "tuning", 2), {}),
        ("B2", ("b-arms", "tuning", 2), {"pack": {"number": None, "sha256": None, "key": "stage1-a3"}}),
        ("B2", ("a3-rerun", "dev", None), {"pack": {"number": None, "sha256": None, "key": "stage1-a3"}}),  # XN1
    ],
)
def test_a_runs_kind_matches_its_arm_and_pack(
    tmp_path: Path, arm: str, run_set: tuple[str, str, int | None], over: dict[str, Any]
) -> None:
    out = tmp_path / "r.jsonl"
    rows = [head(arm, run_set=run_set, **over)]
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(FileRefused, match="run can't be arm"):
        load([out])


def _rewrite(path: Path, edit: Callable[[list[dict[str, Any]]], None]) -> Path:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    edit(rows)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def test_a_run_is_held_to_the_instruments_sample_seed(tmp_path: Path) -> None:
    # SA1, WN1, DR1: a second seed would count each prompt twice; runcell writes the instrument's seed, and runset
    # refuses any other.
    out = _run(tmp_path, "B1", [CLEAN, CLEAN], SLICE[:2])
    assert {o.key.seed for o in load([out])[0]} == {INST.seeds["sample"]}
    _rewrite(out, lambda rows: rows[2]["key"].update(seed=INST.seeds["sample"] + 7))
    with pytest.raises(FileRefused, match="seeds"):
        load([out])


@pytest.mark.parametrize("iteration", [0, 11, -1])
def test_a_tuning_iteration_outside_the_plans_range_is_refused(tmp_path: Path, iteration: int) -> None:
    # TE1, WN2: slice_ids' ValueError reached the scorer as a traceback.
    out = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1])
    _rewrite(out, lambda rows: rows[0]["run"].update(iteration=iteration))
    with pytest.raises(FileRefused, match="iterations count"):
        load([out])


def test_a_run_that_stopped_short_is_named(tmp_path: Path) -> None:
    # SA2 (owner, 2026-11-30): scored, and listed with how many prompts it is missing.
    short = _run(tmp_path, "B1", [CLEAN] * 3, SLICE[:3])
    full = _run(tmp_path, "B0", [R0_CRATE] * 20, SLICE)
    ctx = load([short, full])[1]
    assert ctx.incomplete == ((short.name, "b-arms", 17),)


def test_the_rule_reads_only_complete_runs_of_every_arm_it_reads() -> None:
    # SA2, XN6: an arm with no runs, or a B-arm run that stopped short, refuses the rule; a short A3 rerun doesn't.
    outs = [mk("R", a, p) for a in B_ARMS for p in TEST_IDS]
    test = runset.Context("test", None, ())
    scorer.require_complete(outs, test, INST, ["R"])
    with pytest.raises(FileRefused, match="no runs of"):
        scorer.require_complete([o for o in outs if o.key.arm != "B3"], test, INST, ["R"])
    with pytest.raises(FileRefused, match="no runs of"):
        scorer.require_complete([mk("R", "A3", TEST_IDS[0])], test, INST, ["R"])
    with pytest.raises(FileRefused, match="stopped short"):
        scorer.require_complete(outs, runset.Context("test", None, (), (("b2.jsonl", "b-arms", 3),)), INST, ["R"])
    scorer.require_complete(outs, runset.Context("test", None, (), (("a3.jsonl", "a3-rerun", 3),)), INST, ["R"])
    # Wire review S1 (O58): C2 stops at its cap by design, so its shortfall is reported but never blocks the rule.
    scorer.require_complete(outs, runset.Context("test", None, (), (("c2.jsonl", "c2", 28),)), INST, ["R"])
    with pytest.raises(FileRefused, match="final test"):
        scorer.require_complete(outs, runset.Context("tuning", 2, ()), INST, ["R"])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("spike_tree", "x"),  # TD2: a crash in provenance.drift before the fold
        ("spike_tree", {"stage1": 1, "stage1b": "3"}),
        ("src_tree", None),
        ("lockfile", ["py3.12.txt"]),
        ("data_sha256", {"materials/core.yaml": 5}),
        ("prompts", {"ids": "f01"}),
        ("prompts", []),
    ],
)
def test_a_header_types_what_scoring_compares(tmp_path: Path, field: str, value: Any) -> None:
    out = tmp_path / "r.jsonl"
    out.write_text(json.dumps(head("B0", run_set=("b-arms", "tuning", 2), **{field: value})) + "\n")
    with pytest.raises(FileRefused, match="must be typed"):
        load([out])


def test_the_a3_reruns_alone_are_one_split(tmp_path: Path) -> None:
    # XD3, RS3: a dev and a test A3 rerun scored together would merge into one cell.
    dev = tmp_path / "a3-dev.jsonl"
    dev.write_text(json.dumps(head("A3")) + "\n")
    test = tmp_path / "a3-test.jsonl"
    test.write_text(json.dumps(head("A3", run_set=("a3-rerun", "test", None))) + "\n")
    with pytest.raises(FileRefused, match="A3 reruns are of"):
        load([dev, test])
    assert load([dev])[1] == runset.Context("dev", None, (), ((dev.name, "a3-rerun", 150),))  # header only: all short


@pytest.mark.parametrize(
    "field",
    [
        ("src_tree", "9" * 40),
        ("data_sha256", {}),
        ("lockfile", {"name": "py3.12.txt", "sha256": "9"}),
        ("spike_tree", {"stage1": "x", "stage1b": "3"}),
    ],
)
def test_a_run_made_on_another_tree_is_refused_unless_rescored_on_purpose(
    tmp_path: Path, field: tuple[str, Any]
) -> None:
    out = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1], **{field[0]: field[1]})
    with pytest.raises(FileRefused, match="another tree"):
        load([out])
    assert load([out], rescore=True)[1].moved == (out.name,)


# --- the composites and the rule ------------------------------------------------------------------------------------


def test_the_objective_is_the_mean_c1_candidate_rate_over_the_four_b_arms() -> None:
    cells = {("S", a): [mk("S", a, "p1"), mk("S", a, "p2", step5=1 if a != "B0" else 0)] for a in B_ARMS}
    cells[("S", "C2")] = [mk("S", "C2", "p1"), mk("S", "C2", "p2")]  # a perfect hosted cell never counts
    assert scorer.objective(cells) == {"S": pytest.approx((1 + 0.5 * 3) / 4)}
    del cells[("S", "B3")]
    assert scorer.objective(cells) == {}


def test_c1_needs_every_candidate_labelled_at_the_final_test() -> None:
    clean, faulty = mk("R", "B2", "a"), mk("R", "B2", "b", step5=1)
    labelled = {clean.key: lab(clean)}
    assert [scorer.c1_value(o, labelled) for o in (clean, faulty)] == [1.0, 0.0]
    scorer.require_labels([clean, faulty], labelled, ["R"])
    with pytest.raises(FileRefused, match="every C1 candidate"):
        scorer.require_labels([clean, mk("R", "B3", "z")], labelled, ["R"])
    scorer.require_labels([mk("S", "B3", "z")], labelled, ["R"])  # S cut: its candidates go unlabelled


def _cell(arm: str, n: int, *, c1: int, faulty: int) -> list[Outcome]:
    """n samples: c1 C1 candidates, then faulty C0 candidates with a step 5 fault, the rest failing M1."""
    out = [mk("R", arm, SLICE[i]) for i in range(c1)]
    out += [mk("R", arm, SLICE[i], step5=1) for i in range(c1, c1 + faulty)]
    return out + [mk("R", arm, SLICE[i], m1=False) for i in range(c1 + faulty, n)]


def _labelled(outs: list[Outcome], lab: dict[SampleKey, Label], label_set: str = "k02") -> dict[str, Any]:
    pop = None if label_set == "test" else set(SLICE)  # k02: slice 2's prompts
    return scorer.labelled(outs, lab, INST, label_set=label_set, drawn=set(lab), pop=pop)


def test_an_iterations_four_labels_stand_for_their_whole_cell() -> None:
    # X1: 4 of a cell's 14 C1 candidates drawn, all yes: each stands for 14/4 candidates, so C1 is 14/20, not 4/20.
    cell = _cell("B1", 20, c1=14, faulty=3)
    drawn = {o.key: lab(o, weight=14 / 4, label_set="k02") for o in cell[:4]}
    got = _labelled(cell, drawn)["R/B1"]
    assert got["c1"]["rate"] == pytest.approx(14 / 20)
    assert got["c0"] == {"rate": None, "why": "the draw covers only C1 candidates"}  # WB2: C0 isn't estimable here


def test_the_a3_reruns_c0_and_the_final_tests_c0_count_every_candidate_once_in_expectation() -> None:
    a3 = [mk("R", "A3", p) for p in SLICE[:10]] + [mk("R", "A3", p, m1=False) for p in SLICE[10:]]
    off_slice = [mk("R", "A3", p, m1=False) for p in POOL if p not in SLICE]  # XD1: the rerun runs the whole dev pool
    drawn = {o.key: lab(o, weight=10 / 4, drawn_as="c0", label_set="k02") for o in a3[:4]}
    got = _labelled(a3 + off_slice, drawn)["R/A3"]
    assert (got["samples"], got["c0"]["rate"]) == (20, pytest.approx(10 / 20))
    b2 = _cell("B2", 20, c1=8, faulty=8)
    final = {o.key: lab(o) for o in b2[:8]}
    final |= {o.key: lab(o, weight=4.0, drawn_as="fault_sample") for o in b2[8:10]}  # two of the eight drawn, weight 4
    got = _labelled(b2, final, "test")["R/B2"]
    assert (got["c1"]["rate"], got["c0"]["rate"]) == (pytest.approx(8 / 20), pytest.approx(16 / 20))


def test_a_cell_with_no_labels_or_only_c1_draws_reports_none_with_its_reason() -> None:
    c2 = [mk("R", "C2", f"p{i:03d}") for i in range(4)] + [mk("R", "C2", "q", step5=1)]
    got = _labelled(c2, {o.key: lab(o) for o in c2[:4]}, "test")["R/C2"]
    assert got["c0"]["rate"] is None  # C2's step 5 faults are never drawn (plan §5)
    s_cut = [mk("S", "B1", "p")]
    assert _labelled(s_cut, {}, "test")["S/B1"]["c1"] == {"rate": None, "why": "not drawn in this set"}
    # WD1: a drawn item left unlabelled leaves the others' weights standing for it: no estimate.
    b1 = _cell("B1", 20, c1=8, faulty=0)
    some = {o.key: lab(o, weight=2.0) for o in b1[:3]}
    got = scorer.labelled(b1, some, INST, label_set="test", drawn={o.key for o in b1[:4]}, pop=None)["R/B1"]
    assert got["c1"] == {"rate": None, "why": "1 of 4 drawn items unlabelled"}


def _arms(rates: dict[str, float], n: int = 60) -> tuple[list[Outcome], dict[SampleKey, Label]]:
    outs, labelled = [], {}
    for a, r in rates.items():
        for i in range(n):
            o = mk("R", a, f"p{i:03d}")
            outs.append(o)
            labelled[o.key] = lab(o, "yes" if i < round(r * n) else "no")
    return outs, labelled


def test_the_rule_reads_rule_1_then_rule_2_then_rule_3() -> None:
    outs, labelled = _arms({"B0": 0.6, "B1": 0.85, "B2": 1.0, "B3": 1.0, "C2": 1.0})
    d = scorer.decision(outs, labelled, INST, "R")
    assert (d["rule"], d["candidates"]) == (1, ["B2", "B3"])  # B1's 0.85 clears P_q, its bound doesn't; C2 never
    assert d["rule1"]["B1"]["precision"]["rate"] >= 0.8 > d["rule1"]["B1"]["precision"]["lo"]
    assert d["rule1"]["B0"]["precision"]["level"] == pytest.approx(0.9875)
    outs, labelled = _arms({"B0": 0.1, "B1": 0.6, "B2": 0.6, "B3": 0.6})
    d = scorer.decision(outs, labelled, INST, "R")
    assert (d["rule"], d["adopted"]) == (2, ["B1-B0"])
    assert (d["rule2"]["B3-B2"]["metric"], d["rule2"]["B1-B0"]["level"]) == ("m1", pytest.approx(1 - 0.05 / 3))
    outs, labelled = _arms({"B0": 0.3, "B1": 0.35, "B2": 0.35, "B3": 0.35})
    d = scorer.decision(outs, labelled, INST, "R")
    assert d["rule"] == 3
    assert d["rule2"]["B1-B0"]["lo"] <= 0 < d["rule2"]["B1-B0"]["delta"]  # higher, but its interval reaches zero


def test_rule_1_needs_both_precision_on_delivery_and_an_affordable_cost() -> None:
    # O106: precision is yes among an arm's C1 candidates (exact bound); cost is model calls per delivered object.
    def arm(name: str, candidates: int, yes: int, n: int = 60) -> tuple[list[Outcome], dict[SampleKey, Label]]:
        # Every other sample passes M1 with a step 5 fault and is labelled "no", as the final test's 25% sample
        # labels some: precision must not count it, since the caller never shows a spec its checks fault.
        outs = [mk("R", name, f"p{i:03d}", step5=0 if i < candidates else 1) for i in range(n)]
        return outs, {o.key: lab(o, "yes" if i < yes else "no") for i, o in enumerate(outs)}

    rare, rare_lab = arm("B1", candidates=6, yes=6)  # every delivered spec right, but 10 calls per delivery
    good, good_lab = arm("B2", candidates=40, yes=40)
    sloppy, sloppy_lab = arm("B3", candidates=60, yes=30)  # one call per delivery, but half of what it shows is wrong
    cases = (("B1", rare, rare_lab), ("B2", good, good_lab), ("B3", sloppy, sloppy_lab))
    rows = {name: scorer.rule1_arm(outs, labs, INST, name) for name, outs, labs in cases}
    assert rows["B1"]["precision"]["rate"] == 1.0
    assert rows["B1"]["cost"]["rate"] == 10.0
    assert rows["B1"]["cost"]["hi"] > INST.rule["C_max"]  # at the bar, so its upper bound passes it
    assert rows["B3"]["cost"]["hi"] == 1.0
    assert rows["B3"]["precision"]["lo"] < INST.rule["P_q"]
    assert [n for n, r in rows.items() if r["candidate"]] == ["B2"]
    assert (rows["B2"]["precision"]["yes"], rows["B2"]["precision"]["candidates"]) == (40, 40)  # candidates only
    assert rows["B2"]["precision"]["lo"] == pytest.approx(stats.exact_lower(40, 40, 0.9875))
    assert scorer.precision_value(rare[10], rare_lab) is None  # not a candidate: never shown, never counted
    costly, costly_lab = arm("B1", candidates=30, yes=30, n=400)  # right on all it shows, at 400 calls for 30
    row = scorer.rule1_arm(costly, costly_lab, INST, "B1")
    assert row["precision"]["lo"] >= INST.rule["P_q"]  # 30 of 30 clears precision's exact bound (0.844)...
    assert row["cost"]["hi"] > INST.rule["C_max"]  # ...but ~13 calls per object doesn't clear the cost bar
    assert not row["candidate"]
    # The cost bar reads the upper bound, not the rate (delta 1 SF-2): an arm right on all it shows whose rate is
    # within C_max but whose bound isn't.
    near, near_lab = arm("B2", candidates=45, yes=45, n=178)
    near = [dataclasses.replace(o, attempts=3 if i % 5 == 0 else 2) for i, o in enumerate(near)]
    row = scorer.rule1_arm(near, near_lab, INST, "B2")
    assert row["precision"]["lo"] >= INST.rule["P_q"]
    assert row["cost"]["rate"] <= INST.rule["C_max"] < row["cost"]["hi"]
    assert not row["candidate"]
    retried = [dataclasses.replace(o, attempts=4) for o in good]  # every attempt is a model call the caller pays for
    assert scorer.rule1_arm(retried, good_lab, INST, "B2")["cost"]["rate"] == pytest.approx(4 * 60 / 40)
    nothing = [mk("R", "B0", f"p{i:03d}", m1=False) for i in range(20)]  # an arm that delivers nothing
    row = scorer.rule1_arm(nothing, {}, INST, "B0")
    assert (row["precision"]["lo"], row["cost"]["hi"], row["candidate"]) == (None, None, False)
    with pytest.raises(FileRefused, match="every C1 candidate's label"):
        scorer.rule1_arm(good, {}, INST, "B2")  # an unlabelled candidate is refused, never dropped


@pytest.mark.parametrize(("k", "n"), [(30, 30), (24, 30), (1, 40), (35, 43), (0, 5), (178, 178), (11, 43)])
def test_precisions_bound_is_the_exact_clopper_pearson_bound(k: int, n: int) -> None:
    # O106: a binomial count over a few dozen candidates, where the bootstrap undercovers; scipy is the oracle.
    from scipy.stats import beta  # noqa: PLC0415 - the oracle, in this test only

    want = 0.0 if k == 0 else float(beta.ppf((1 - 0.9875) / 2, k, n - k + 1))
    assert stats.exact_lower(k, n, 0.9875) == pytest.approx(want, abs=1e-9)
    assert stats.exact_lower(0, 0, 0.9875) is None


def test_a_cost_resample_that_delivers_nothing_costs_without_bound() -> None:
    one = stats.calls_per({"p1": (1.0, 1.0), "p2": (5.0, 0.0)}, "t/cost", 0.9875, INST)
    assert (one["rate"], one["hi"], one["unbounded"]) == (6.0, None, True)  # never 0; never JSON's Infinity
    none = stats.calls_per({"p1": (3.0, 0.0)}, "t/none", 0.9875, INST)
    assert (none["hi"], none["unbounded"]) == (None, True)
    assert stats.exact_lower(550, 1100, 0.9875) == pytest.approx(0.4618, abs=1e-3)  # no overflow past ~1,030


def test_h3_is_read_on_m1_overall() -> None:
    outs, labelled = _arms({"B0": 0.2, "B1": 0.2, "B2": 0.2, "B3": 0.2})
    outs = [
        o if o.key.arm != "B2" or int(o.key.prompt_id[1:]) % 2 else mk("R", "B2", o.key.prompt_id, m1=False)
        for o in outs
    ]
    d = scorer.decision(outs, labelled, INST, "R")
    assert d["rule2"]["B3-B2"]["delta"] == pytest.approx(0.5)
    assert "B3-B2" in d["adopted"]


@pytest.mark.parametrize(
    ("old", "bad"),
    [
        ("  P_q: 0.8", "  P_q: 80"),
        ("  P_q: 0.8", "  P_q: 1.0"),
        ("  C_max: 10", "  C_max: 0.5"),
        ("  C_max: 10", "  C_max: true"),
        ("  C_max: 10", "  C_max: .inf"),
        ("  R: a73f", "  X: a73f"),
        ("  S: 5bf3", "  S: zz"),
        ("  S: 5bf3", "  S: 1111111111111111111111111111111111111111111111111111111111111111\n  Z: 5bf3"),
        ("  S: 5bf312fe6b67d17f8b97a6f893f9d584961eb65891317c835ea69f58329bddb5", "  S: " + "1" * 64),  # an int
        (
            "  S: 5bf312fe6b67d17f8b97a6f893f9d584961eb65891317c835ea69f58329bddb5",
            '  S: "5bf312fe6b67d17f8b97a6f893f9d584961eb65891317c835ea69f58329bddb5\\n"',
        ),  # a trailing newline
    ],
)
def test_the_rule_1_bars_and_the_stage_1_pins_are_held_to_their_form(tmp_path: Path, old: str, bad: str) -> None:
    text = (HERE / "instrument.yaml").read_text()
    assert text.count(old) == 1
    path = tmp_path / "instrument.yaml"
    path.write_text(text.replace(old, bad))
    with pytest.raises(FileRefused, match=r"proportion|C_max|stage1_a3_runs|unknown keys"):
        read_instrument(path)


@pytest.mark.parametrize(
    ("old", "bad"),
    [
        ("  pack_sha256: 8bf0", "  pack_sha256: zz8bf0"),
        (
            "  pack_sha256: 8bf0b8f5f0ce4200e98c147e7718135bcf067f4df6af25bcb7fdb3c4838f7abd",
            "  pack_sha256: " + "1" * 64,
        ),
        ("  c2_model: claude-fable-5-2", "  c2_model: S"),
        ("  c2_model: claude-fable-5-2", "  c2_model: ../claude"),
        ("  c2_model: claude-fable-5-2", "  c2_model: 5"),
        ("  c2_model: claude-fable-5-2", "  c2_model: claude-fable-5-2\n  extra: 1"),
        ("  c2_spend_cap_usd: 150", "  c2_spend_cap_usd: 150.5"),
        ("  c2_spend_cap_usd: 150", "  c2_spend_cap_usd: 0"),
        ("  c2_spend_cap_usd: 150", "  c2_spend_cap_usd: true"),
    ],
)
def test_the_final_tests_pack_and_c2_model_are_held_to_their_form(tmp_path: Path, old: str, bad: str) -> None:
    # O107, O109: the pin is a SHA-256 and C2's model an API id, never a local model's name or a path.
    text = (HERE / "instrument.yaml").read_text()
    assert text.count(old) == 1
    path = tmp_path / "instrument.yaml"
    path.write_text(text.replace(old, bad))
    with pytest.raises(FileRefused, match=r"final_test|unknown keys"):
        read_instrument(path)


def test_the_pinned_pack_is_pack_4s_bytes() -> None:
    # O107: the instrument pins the file the owner froze, read here by its bytes, not by its header's word.
    assert INST.final_test["pack_sha256"] == hashlib.sha256((HERE / "packs" / "pack_04.yaml").read_bytes()).hexdigest()
    assert pack_for("test").sha256 == INST.final_test["pack_sha256"]


def test_a_final_test_run_on_any_pack_but_the_frozen_one_is_refused(tmp_path: Path) -> None:
    # O107: one pack across the run set isn't enough at the final test; it must be the frozen one, even alone.
    off = {"number": 2, "sha256": "9" * 64, "key": "9" * 64}
    for arm, run_set in (("B1", ("b-arms", "test", None)), ("C2", ("c2", "test", None))):
        where = tmp_path / arm
        where.mkdir()
        lone = _run(where, arm, [CLEAN], TEST_IDS[:1], run_set=run_set, pack=off)
        with pytest.raises(FileRefused, match="frozen pack"):
            load([lone])
    on = _run(tmp_path, "B1", [CLEAN], TEST_IDS[:1], run_set=("b-arms", "test", None))
    assert load([on])[1].split == "test"
    tuning = _run(tmp_path, "B1", [CLEAN], SLICE[:1])  # a tuning run is on its iteration's pack, here pack 1
    assert load([tuning])[1].split == "tuning"


def test_the_rule_reads_only_the_local_b_arms(tmp_path: Path) -> None:
    # BB1: O58's fence is the instrument's, refused by the hosted flag, not kept by a tuple's luck.
    assert HOSTED == ("C2",)
    assert "C2" not in B_ARMS
    text = (HERE / "instrument.yaml").read_text()
    path = tmp_path / "instrument.yaml"
    for old, bad in (("rule1_arms: [B0, B1, B2, B3]", "rule1_arms: [B0, B1, B2, B3, C2]"),
                     ("rule1_arms: [B0, B1, B2, B3]", "rule1_arms: [B0, B1, B2, A3]"),
                     ("[B3, B2]]", "[C2, B2]]")):  # fmt: skip
        path.write_text(text.replace(old, bad))
        with pytest.raises(FileRefused, match="O58"):
            read_instrument(path)


def test_intervals_are_two_sided_at_the_bonferroni_level_from_their_own_generator() -> None:
    assert stats.level(4) == pytest.approx(0.9875)
    assert stats.level(3) == pytest.approx(1 - 0.05 / 3)
    draws = np.arange(1001, dtype=float)  # X2: 0.625% and 99.375% of 0..1000
    assert stats.bounds(draws, 0.9875) == (pytest.approx(6.25), pytest.approx(993.75))
    # DB6: the instrument's bootstrap seed, through stage 1's generator formula
    assert stats.rng_for(INST.seeds["bootstrap"], "x").integers(0, 10**9) == score.rng_for("x").integers(0, 10**9)
    v = {f"p{i}": (float(i % 3 == 0), 1.0) for i in range(30)}
    assert stats.rate(v, "x", 0.95, INST) == stats.rate(v, "x", 0.95, INST)
    fine = {f"p{i}": ((i * 0.37) % 1, 1.0) for i in range(30)}  # continuous values: any other seed moves the bound
    keys = sorted(fine)  # the rate's draws are stage 1's generator at the instrument's seed, resampling sorted prompts
    idx = score.rng_for("x").integers(0, len(keys), size=(INST.sizes["resamples"], len(keys)))
    manual = np.array([fine[k][0] for k in keys])[idx].mean(axis=1)
    assert stats.rate(fine, "x", 0.95, INST)["lo"] == pytest.approx(np.percentile(manual, 2.5), rel=1e-12)
    assert stats.rate({}, "x", 0.95, INST)["rate"] is None
    d = stats.paired_delta({"a": (1.0, 1.0), "b": (1.0, 1.0)}, {"a": (0.0, 1.0), "b": (1.0, 1.0)}, "d", 0.95, INST)
    assert d["delta"] == pytest.approx(0.5)
    assert stats.paired_delta({"a": (1.0, 1.0)}, {"b": (1.0, 1.0)}, "d", 0.95, INST)["delta"] is None


# --- the label formats ------------------------------------------------------------------------------------------------

KEY_ROW = {
    "id": "r001",
    "pack": "p",
    "model": "S",
    "arm": "B1",
    "prompt_id": "f01",
    "seed": 0,
    "drawn_as": "c1",
    "weight": 1.0,
}


def _label_files(tmp_path: Path, rows: list[dict[str, Any]], *, key_set: str = "k02", lab_set: str = "k02",
                 key_rows: list[dict[str, Any]] | None = None, cut: Any = None) -> tuple[Path, Path]:  # fmt: skip
    key, labels_path = tmp_path / "key.jsonl", tmp_path / "labels.jsonl"
    head_row = labels.header(labels.KEY, key_set, cut=[] if cut is None else cut)
    key.write_text("".join(json.dumps(r) + "\n" for r in [head_row, *(key_rows or [KEY_ROW])]))
    labels_path.write_text("".join(json.dumps(r) + "\n" for r in [labels.header(labels.LABELS, lab_set), *rows]))
    return key, labels_path


def test_labels_join_through_their_key_with_the_failures_ticked(tmp_path: Path) -> None:
    row = {"id": "r001", "label": "partly", "failures": ["floating", "proportion"], "note": "the seat floats"}
    got = labels.read_labels(*_label_files(tmp_path, [row]), INST)[("k02", "r001")]
    assert (got.label_set, got.sample, got.label, got.failures) == (
        "k02", SampleKey("p", "S", "B1", "f01", 0), "partly", ("floating", "proportion"))  # fmt: skip


@pytest.mark.parametrize(
    ("rows", "match"),
    [
        ([{"id": "r001", "label": "maybe", "failures": []}], "yes, partly or no"),
        ([{"id": "r001", "label": "no", "failures": ["wobbly"]}], "unknown"),
        ([{"id": "r001", "label": "no", "failures": ["floating", "floating"]}], "repeat"),
        ([{"id": "r001", "label": "no"}], "missing"),
        ([{"id": "r001", "label": "no", "failures": [], "colour": 1}], "unknown keys"),
        ([{"id": "r009", "label": "no", "failures": []}], "no such id"),
        ([{"id": ["r001"], "label": "no", "failures": []}], "no such id"),  # TB4: a list id
        ([{"id": "r001", "label": "no", "failures": []}] * 2, "twice"),
        ([{"id": "r001", "label": "no", "failures": [], "note": 3}], "note"),
    ],
)
def test_a_labels_file_outside_its_format_is_refused(tmp_path: Path, rows: list[dict[str, Any]], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(*_label_files(tmp_path, rows), INST)


@pytest.mark.parametrize(
    ("over", "match"),
    [
        ({"seed": "0"}, "whole number"),
        ({"id": ["r001"]}, "text"),
        ({"weight": "abc"}, "weight"),
        ({"weight": 0.5}, "weight"),
        ({"weight": float("inf")}, "not strict JSON"),  # the reader refuses Infinity first (delta 2, TE2)
        ({"weight": 10**400}, "past 2"),  # the reader refuses an integer past 2**53 first (delta 3, N1)
        ({"weight": True}, "weight"),
        ({"drawn_as": "lucky"}, "drawn as"),
    ],
)
def test_a_key_row_outside_its_format_is_refused(tmp_path: Path, over: dict[str, Any], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(*_label_files(tmp_path, [], key_rows=[{**KEY_ROW, **over}]), INST)


def test_a_key_with_an_id_twice_or_an_unregistered_cut_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="twice"):
        labels.read_key(_label_files(tmp_path, [], key_rows=[KEY_ROW, KEY_ROW])[0])
    for set_name, cut in (("k02", ["S"]), ("test", ["R"]), ("test", ["S", "R"]), ("test", "S")):
        with pytest.raises(FileRefused, match="only pre-registered cut"):
            labels.read_key(_label_files(tmp_path, [], key_set=set_name, cut=cut)[0])
    assert labels.read_key(_label_files(tmp_path, [], key_set="test", cut=["S"])[0])[1] == ("S",)
    key, labels_path = _label_files(tmp_path, [])  # XD5, LB7: a key states its cut; a labels file never does
    key.write_text("\n".join([json.dumps(labels.header(labels.KEY, "k02")), json.dumps(KEY_ROW)]) + "\n")
    with pytest.raises(FileRefused, match=r"missing keys \['cut'\]"):
        labels.read_key(key)
    key, labels_path = _label_files(tmp_path, [])
    labels_path.write_text(json.dumps(labels.header(labels.LABELS, "k02", cut=[])) + "\n")
    with pytest.raises(FileRefused, match=r"unknown keys \['cut'\]"):
        labels.read_labels(key, labels_path, INST)


def test_labels_of_another_set_version_or_name_are_refused(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="set"):
        labels.read_labels(*_label_files(tmp_path, [], lab_set="k04"), INST)
    with pytest.raises(FileRefused, match="neither test nor kNN"):
        labels.read_labels(*_label_files(tmp_path, [], key_set="iteration 2", lab_set="iteration 2"), INST)
    key, labels_path = _label_files(tmp_path, [])
    labels_path.write_text(json.dumps({**labels.header(labels.LABELS, "k02"), "version": 2}) + "\n")
    with pytest.raises(FileRefused, match="version"):
        labels.read_labels(key, labels_path, INST)
    o = mk("S", "B1", "f")
    with pytest.raises(FileRefused, match="labelled twice"):
        labels.by_sample({("k02", "r001"): lab(o, label_set="k02"), ("k04", "r003"): lab(o, label_set="k04")})


# --- the labelling sets -------------------------------------------------------------------------------------------


def test_an_iterations_set_is_four_c1_candidates_per_b_cell_and_four_c0_of_the_a3_rerun() -> None:
    outs = [
        mk(m, a, pid, step5=1 if i % 2 or a == "A3" else 0)  # the A3 rerun: C0 but not C1 candidates
        for m in ("S", "R") for a in (*B_ARMS, "A3") for i, pid in enumerate(SLICE)
    ]  # fmt: skip
    outs.append(mk("S", "B0", "x001"))  # off the slice: never drawn
    items, short = labelsets.iteration_items(outs, 2, SLICE, INST)
    assert (len(items), short) == (40, {})
    assert {it.outcome.key.prompt_id for it in items} <= set(SLICE)
    assert all(it.outcome.c1_candidate for it in items if it.outcome.key.arm != "A3")
    assert sum(it.outcome.step5_faults > 0 for it in items) == 8
    assert {it.weight for it in items if it.outcome.key.arm != "A3"} == {10 / 4}  # 10 C1 candidates per B cell
    assert {it.weight for it in items if it.outcome.key.arm == "A3"} == {20 / 4}
    assert labelsets.iteration_items(outs, 2, SLICE, INST)[0] == items
    every = {f"{m}/{a}": 4 for m in labelsets.MODELS for a in labelsets.CELL_ARMS}  # DD4: an absent cell is short
    assert labelsets.iteration_items([mk("S", "B0", SLICE[0])], 4, SLICE, INST)[1] == {**every, "S/B0": 3}
    off = [mk("S", "B0", f"x{i:03d}") for i in range(6)]
    assert labelsets.iteration_items(off, 4, SLICE, INST) == ([], every)
    with pytest.raises(ValueError, match="even"):
        labelsets.iteration_items(outs, 3, SLICE, INST)


def test_a_cells_draw_depends_on_its_own_cell_alone() -> None:
    # DB3: leaving one cell out, or passing another, changes no other cell's draw.
    outs = [mk(m, a, pid) for m in ("S", "R") for a in B_ARMS for pid in SLICE]
    full = labelsets.iteration_items(outs, 2, SLICE, INST)[0]
    fewer = labelsets.iteration_items([o for o in outs if (o.key.model, o.key.arm) != ("S", "B3")], 2, SLICE, INST)[0]
    assert [it for it in full if (it.outcome.key.model, it.outcome.key.arm) != ("S", "B3")] == fewer
    k4 = labelsets.iteration_items(outs, 4, SLICE, INST)[0]
    assert [it.outcome.key for it in k4] != [it.outcome.key for it in full]  # the seed moves with k


def test_the_test_sets_25_percent_coins_are_each_samples_own() -> None:
    outs = [mk(m, a, f"t{i:03d}", step5=i % 2) for m in ("S", "R") for a in B_ARMS for i in range(200)]
    outs += [mk("R", "A3", "t000"), mk("R", "C2", "t001")]
    full = labelsets.test_items(outs, INST, cut_s=False)
    cut = labelsets.test_items(outs, INST, cut_s=True)
    assert [it for it in full if it.outcome.key.model == "R"] == cut
    alone = labelsets.test_items([o for o in outs if o.key.model == "R"], INST, cut_s=False)
    assert alone == cut  # R's coins don't depend on S being passed at all
    sampled = [it for it in full if it.drawn_as == "fault_sample"]
    assert all(it.weight == 4.0 for it in sampled)
    by_arm = {a: [labelsets._coin(INST, mk("R", a, f"t{i:03d}", step5=1)) < 0.25 for i in range(200)] for a in B_ARMS}
    assert by_arm["B1"] != by_arm["B2"]  # each sample's own coin: one prompt's samples in two arms toss apart
    assert 0.18 < len(sampled) / 800 < 0.32
    assert {it.drawn_as for it in full if it.outcome.key.arm in ("A3", "C2")} == {"c0", "c1"}


def test_blinding_and_writing_keep_the_key_apart_record_the_cut_and_never_overwrite(tmp_path: Path) -> None:
    items = [labelsets.Item(mk("S", "B1", pid), "c1", 1.0) for pid in SLICE[:5]]
    blinded = labelsets.blind(items, 4002)
    assert [i for i, _ in blinded] == ["r001", "r002", "r003", "r004", "r005"]
    assert sorted(it.outcome.key for _, it in blinded) == sorted(it.outcome.key for it in items)
    texts = {pid: POOL[pid]["text"] for pid in SLICE}
    labelsets.write_set(tmp_path, "test", blinded, texts, lambda o: [{"t": "box"}], cut=["S"])
    sheet = [json.loads(x) for x in (tmp_path / "sheet.jsonl").read_text().splitlines()]
    assert sheet[0] == labels.header(labels.SHEET, "test")
    assert all(set(r) == {"id", "prompt"} for r in sheet[1:])
    page = (tmp_path / "items.jsonl").read_text()
    assert "B1" not in page
    assert '"S"' not in page
    assert labels.read_key(tmp_path / "key" / "key.jsonl")[:2] == ("test", ("S",))
    with pytest.raises(FileExistsError):
        labelsets.write_set(tmp_path, "test", blinded, texts, lambda o: [], cut=[])


def test_no_set_writes_an_svg_and_no_module_reaches_stage_1s_svg_renderer(tmp_path: Path) -> None:
    # O100 (PR #93): stage 1b retires labelling.py::svg; the 3D page is the only instrument.
    items = [labelsets.Item(mk("S", "B1", pid), "c1", 1.0) for pid in SLICE[:3]]
    texts = {p: POOL[p]["text"] for p in SLICE}
    labelsets.write_set(tmp_path, "k02", labelsets.blind(items, 4002), texts, lambda o: [], cut=[])
    assert not list(tmp_path.rglob("*.svg"))
    for path in sorted(HERE.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Attribute) and node.attr == "svg":
                raise AssertionError(f"{path.name} reaches an svg renderer: {ast.unparse(node)}")
            if isinstance(node, ast.ImportFrom) and node.module == "labelling":
                assert all(a.name != "svg" for a in node.names), path.name


# --- the CLI, in process (X9, X10, X14, A4) -------------------------------------------------------------------------


@pytest.fixture
def cli(monkeypatch: pytest.MonkeyPatch) -> Callable[..., tuple[int, dict[str, Any]]]:
    """The scorer's main, its tree stood in by PROV: the freeze, stage 1's check and the engine's record."""
    monkeypatch.setattr(scorer.freeze, "check", lambda *a: PROV["frozen"]["stage1b"])
    monkeypatch.setattr(scorer.protocol, "check_frozen", lambda *a: PROV["frozen"]["stage1"])
    monkeypatch.setattr(scorer.provenance, "engine", lambda: NOW)

    def call(tmp_path: Path, *argv: str) -> tuple[int, dict[str, Any]]:
        out = tmp_path / "result.json"
        code = scorer.main(["--out", str(out), *argv])
        return code, json.loads(out.read_text()) if code == 0 else {}

    return call


def _all_yes(set_dir: Path, set_name: str) -> list[str]:
    key = labels.read_key(set_dir / "key" / "key.jsonl")[2]
    rows = [labels.header(labels.LABELS, set_name), *({"id": i, "label": "yes", "failures": []} for i in key)]
    (set_dir / "labels.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return ["--labels-dir", str(set_dir), "--labels", str(set_dir / "labels.jsonl")]


@pytest.mark.slow
@pytest.mark.skipif(
    not ALL_TIERS, reason="slow: a full draw and score, 11 s (O157 (4)); set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
def test_the_cli_draws_an_iteration_set_and_scores_its_labels(tmp_path: Path, cli: Any, capsys: Any) -> None:
    runs = [str(_run(tmp_path, a, [R0_CRATE if a == "B0" else CLEAN] * 20, SLICE, run_set=("b-arms", "tuning", 2)))
            for a in B_ARMS]  # fmt: skip
    a3 = tmp_path / "a3-dev.jsonl"  # XD1: the dev A3 rerun, on the whole dev pool, beside the slice's B arms
    server: Any = _Server([R0_CRATE] * len(POOL))  # stands for stage 1's generate.Server
    runcell.run_cell(head("A3"), a3, list(POOL.values()), runcell.a3_sampler(server, ARMS_YAML, INST), inst=INST)
    runs.append(str(a3))
    set_dir = tmp_path / "k02"
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(set_dir), "--draw", "iteration:2")[0] == 0
    outs, _ = load([Path(r) for r in runs])
    per_cell = [min(4, sum(o.c1_candidate for o in outs if o.key.arm == a)) for a in B_ARMS]
    a3_slice = [o for o in outs if o.key.arm == "A3" and o.key.prompt_id in SLICE]
    per_cell.append(min(4, sum(o.c0_candidate for o in a3_slice)))
    assert len(labels.read_key(set_dir / "key" / "key.jsonl")[2]) == sum(per_cell) >= 16
    labels_args = _all_yes(set_dir, "k02")
    code, result = cli(tmp_path, "--runs", *runs, *labels_args)
    assert code == 0
    assert result["run_set"] == {
        "split": "tuning",
        "iteration": 2,
        "rescored_on_a_moved_tree": [],
        "incomplete_runs": {},
    }
    b1 = sum(o.c1_candidate for o in outs if o.key.arm == "B1")  # all yes: each drawn label stands for b1/4 of them
    assert result["labelled"]["S/B1"]["c1"]["rate"] == pytest.approx(b1 / len(SLICE))
    drifted = result["drift_vs_stage1"]["models"]["S"]  # O106: the stand-in rerun's replies aren't stage 1's
    assert (drifted["prompts"], drifted["replies_identical"]) == (150, 0)
    assert drifted["m1_class_agrees"] + len(drifted["class_differs"]) == 150
    a3_c0 = result["labelled"]["S/A3"]  # all yes: C0 is the slice's C0 candidate rate, over the slice's 20 samples
    assert (a3_c0["samples"], a3_c0["c0"]["rate"]) == (20, pytest.approx(sum(o.c0_candidate for o in a3_slice) / 20))
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(set_dir), "--draw", "iteration:2")[0] == 2  # no overwrite
    assert "exists" in capsys.readouterr().err
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(tmp_path / "k04"), "--draw", "iteration:4")[0] == 2
    assert "its own runs" in capsys.readouterr().err
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(tmp_path / "t"), "--draw", "test")[0] == 2  # XD3, SD2
    assert "final test's runs" in capsys.readouterr().err
    k04 = tmp_path / "k04-copy"  # WD2: another iteration's labels never score this one's runs
    (k04 / "key").mkdir(parents=True)
    for name in ("key/key.jsonl", "labels.jsonl"):
        lines = (set_dir / name).read_text().splitlines()
        (k04 / name).write_text("\n".join([lines[0].replace('"k02"', '"k04"'), *lines[1:]]) + "\n")
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(k04), "--labels", str(k04 / "labels.jsonl"))[0] == 2
    assert "isn't this tuning run set's" in capsys.readouterr().err
    assert cli(tmp_path, "--runs", *runs, *labels_args, "--decide")[0] == 2
    assert "final test" in capsys.readouterr().err


def test_the_cli_decides_on_the_final_test_with_the_cut_its_key_records(
    tmp_path: Path, cli: Any, capsys: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(scorer, "prompt_meta", lambda *a: (POOL, TEST_IDS))  # the sealed file, stood in by dev ids
    runs = [
        str(_run(tmp_path, a, [R0_CRATE if a == "B0" else CLEAN] * 20, TEST_IDS, model=m, run_set=TEST_RUN))
        for m in ("S", "R") for a in B_ARMS
    ]  # fmt: skip
    set_dir = tmp_path / "test"
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(set_dir), "--draw", "test", "--cut-s")[0] == 0
    _, cut, key = labels.read_key(set_dir / "key" / "key.jsonl")
    assert cut == ("S",)
    assert {r["model"] for r in key.values()} == {"R"}
    code, result = cli(tmp_path, "--runs", *runs, *_all_yes(set_dir, "test"), "--decide")
    assert code == 0
    assert (list(result["decision"]), result["decision_cut"]) == (["R"], ["S"])  # A4: the key's cut, nothing else
    assert result["labelled"]["S/B1"]["c1"]["rate"] is None
    assert result["run_set"]["incomplete_runs"] == {}
    short_dir = tmp_path / "short"  # SA2: a B-arm run that stopped short is named, and the rule refuses it
    short_dir.mkdir()
    short = short_dir / Path(runs[4]).name
    short.write_text("\n".join(Path(runs[4]).read_text().splitlines()[:-2]) + "\n")
    code, partial = cli(tmp_path, "--runs", *runs[:4], str(short), *runs[5:])
    assert (code, partial["run_set"]["incomplete_runs"]) == (0, {short.name: 2})
    assert cli(tmp_path, "--runs", *runs[:4], str(short), *runs[5:], *_all_yes(set_dir, "test"), "--decide")[0] == 2
    assert "stopped short" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        scorer.parse_args(["--runs", "x", "--out", "y", "--decide"])  # X10: no labels, no rule
    with pytest.raises(SystemExit):
        scorer.parse_args(["--runs", "x", "--out", "y", "--labels-dir", "d", "--draw", "iteration:2", "--cut-s"])
    capsys.readouterr()


class _Children:
    """``scorer.check``'s two children, stood in: each argv recorded, its output written, its exit code scripted."""

    def __init__(self, codes: list[int]) -> None:
        self.codes, self.argvs = codes, []  # type: list[int], list[list[str]]

    def __call__(self, argv: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
        self.argvs.append(argv)
        Path(argv[argv.index("--out") + 1]).write_text("{}")
        return subprocess.CompletedProcess(argv, self.codes.pop(0), "", "the child's refusal")


def test_check_hands_its_children_every_flag_and_absolute_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    # XD2: --check scores what was asked, from spikes/, so relative paths and the flags must survive the hop.
    monkeypatch.chdir(tmp_path)
    children = _Children([0, 0])
    monkeypatch.setattr(subprocess, "run", children)
    argv = ["--runs", "r.jsonl", "--out", "o.json", "--labels-dir", "k02", "--labels", "k02/l.jsonl",
            "--test-prompts", "t.yaml", "--rescore-on-this-tree", "--check"]  # fmt: skip
    assert scorer.main(argv) == 0
    assert "PASS" in capsys.readouterr().out
    for got in children.argvs:
        rest = got[got.index("specgen1b.scorer") + 1 :]
        assert rest[rest.index("--runs") + 1] == str(tmp_path / "r.jsonl")
        for flag, rel in (("--labels-dir", "k02"), ("--labels", "k02/l.jsonl"), ("--test-prompts", "t.yaml")):
            assert rest[rest.index(flag) + 1] == str(tmp_path / rel)
        assert "--rescore-on-this-tree" in rest
        assert "--check" not in rest
        assert rest[rest.index("--out") + 1] != "o.json"


def test_check_reports_a_child_that_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(subprocess, "run", _Children([0, 3]))
    assert scorer.main(["--runs", "r.jsonl", "--out", "o.json", "--check"]) == 2
    out = capsys.readouterr().out
    assert "refused: the scoring under PYTHONHASHSEED=2 failed" in out
    assert "the child's refusal" in out


# --- the whole scorer, frozen, in two processes (DB4) --------------------------------------------------------------


SEALED = [  # a stand-in sealed test file for the frozen copy: ids no stage 1 split holds
    {"id": f"t{i:03d}", "stratum": "furniture", "text": f"a made-up bench {i}", "expect": ["wood"], "family": "bench",
     "seen": i % 2 == 0}
    for i in range(1, 13)
]  # fmt: skip


def _frozen_copy(tmp_path: Path) -> tuple[Path, Path]:
    """A copy of the package, frozen with a stand-in sealed test file's hash; returns the copy's root and that file."""
    sealed = tmp_path / "prompts_test.yaml"
    sealed.write_text(yaml.safe_dump({"version": 0, "split": "test", "prompts": SEALED}, sort_keys=False))
    root = tmp_path / "spikes"
    base = root / "specgen1b"
    (base / "packs").mkdir(parents=True)
    for p in [*HERE.glob("*.py"), *HERE.glob("*.yaml")]:
        (base / p.name).write_bytes(p.read_bytes())
    for p in (HERE / "packs").glob("*.yaml"):
        (base / "packs" / p.name).write_bytes(p.read_bytes())
    (root / "specgen").symlink_to(HERE.parent / "specgen")
    freeze.write(base, hashlib.sha256(sealed.read_bytes()).hexdigest())
    return root, sealed


def _b_runs(tmp_path: Path, prov: dict[str, Any], run: dict[str, Any], chosen: list[dict[str, Any]]) -> list[str]:
    """Every B arm on both models over ``chosen``: faults of several codes, both kinds of candidate, S and R apart."""
    mix = {
        "B0": [R0_CRATE, R0_HEAVY],
        "B1": [OVERLAP, HEAVY, HEAVY, HEAVY, HEAVY, CLEAN],
        "B2": [OVERLAP, CLEAN],
        "B3": [HEAVY],
    }  # DD1: B1's cell holds parts_overlap and over_budget, so an order bug within one cell's S2 has two to reorder
    runs, p = [], pack_for(run["split"])
    for m in ("S", "R"):
        for a in B_ARMS:
            h = runcell.header(prov, run=run, pack=p, arm=a, model={"id": m}, runtime="b", machine="t",
                               prompt_source={"ids": [p["id"] for p in chosen]}, schema=p.schema(ARMS[a]),
                               inst=INST, arms_yaml=ARMS_YAML)  # fmt: skip
            out = tmp_path / f"{run['split']}-{m}-{a}.jsonl"
            replies = (mix[a] * 80)[:80] if m == "S" else (mix[a] * 81)[1:81]  # R rotated: S and R differ
            sampler = runcell.b_arm_sampler(FakeModel(replies), p, ARMS[a], INST, ARMS_YAML)
            runcell.run_cell(h, out, chosen, sampler, inst=INST)
            runs.append(str(out))
    return runs


def _replay_run(where: Path, prov: dict[str, Any]) -> str:
    """A dev A3 rerun on five prompts, stage 1's own seed-0 attempts, one reply changed: the replay has both an
    identical and a differing prompt to report (O106)."""
    h = runcell.header(prov, run={"what": "a3-rerun", "split": "dev", "iteration": None}, pack=None, arm="A3",
                       model={"id": "S"}, runtime="b", machine="t", prompt_source={"ids": list(POOL)},
                       schema=ARMS_YAML["schema"], inst=INST, arms_yaml=ARMS_YAML)  # fmt: skip
    reference = drift.stage1_replies("S", INST)
    rows = []
    for n, pid in enumerate(sorted(reference)[:5]):
        attempts = json.loads(json.dumps(reference[pid]))
        if n == 2:
            attempts[-1]["raw"] = "{not json"
        rows.append(sample_record(SampleKey("stage1-a3", "S", "A3", pid, 0), POOL[pid], attempts, len(attempts) - 1))
    out = where / "a3-dev-S.jsonl"
    out.write_text("".join(json.dumps(r) + "\n" for r in [h, *rows]))
    return str(out)


def _c2_run(where: Path, prov: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> str:
    """A shipped-shape C2 test run, through the hosted client and the header ``run._run_c2`` writes: passes, faults
    and a decline, so its cell has classes to order (review: Determinism SF2, Wire N6)."""
    replies = [Message(OVERLAP), Message(CLEAN), Message("", stop_reason="refusal"), Message(HEAVY)] * 60
    meter = hosted.Spend.open(where / "c2.spend.jsonl", 1000.0, C2_MODEL)
    chat, runtime = serve.hosted(FakeAPI(replies), C2_MODEL, meter)
    p = pack_for("test")
    monkeypatch.setattr(serve, "today", lambda: "2026-12-02")
    args = argparse.Namespace(provider="anthropic", hosted_model=C2_MODEL)
    out = where / f"p04-test-{C2_MODEL}-C2.jsonl"
    h = runcell.header(prov, run={"what": "c2", "split": "test", "iteration": None}, pack=p, arm="C2",
                       model={"id": C2_MODEL, "provider": "anthropic"}, runtime=runtime, machine="m",
                       prompt_source={"ids": [x["id"] for x in SEALED]}, schema=p.schema(ARMS["C2"]), inst=INST,
                       arms_yaml=ARMS_YAML)  # fmt: skip
    h.update(run.c2_host(out, args, p, 150.0, resumable=True))
    runcell.run_cell(h, out, SEALED, runcell.b_arm_sampler(chat, p, ARMS["C2"], INST, ARMS_YAML), inst=INST)
    return str(out)


@pytest.mark.slow
@pytest.mark.skipif(
    not ALL_TIERS, reason="slow: two scorer processes, 15 s (O157 (4)); set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
def test_the_scorer_scores_and_draws_alike_under_two_hash_seeds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Both models, faults of several codes, both kinds of candidate, so an order bug has something to reorder.
    root, sealed = _frozen_copy(tmp_path)
    prov = provenance.provenance(root / "specgen1b")
    runs = _b_runs(tmp_path, prov, {"what": "b-arms", "split": "tuning", "iteration": 2}, [POOL[i] for i in SLICE])
    runs.append(_replay_run(tmp_path, prov))  # the replay's output is in what --check compares (O106 review)
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "PYTHONPATH": str(HERE.parents[1] / "src")}
    scored = [sys.executable, "-m", "specgen1b.scorer", "--runs", *runs]
    checked = subprocess.run([*scored, "--out", str(tmp_path / "r.json"), "--check"], cwd=root, env=env,
                             capture_output=True, text=True, check=False)  # fmt: skip
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert "scorer --check: PASS" in checked.stdout
    subprocess.run([*scored, "--out", str(tmp_path / "once.json")], cwd=root, env=env, check=True, capture_output=True)
    result = json.loads((tmp_path / "once.json").read_text())
    assert max(len(cell["s2_fault_mix"]) for cell in result["cells"].values()) >= 2
    assert result["cells"]["S/B1"] != result["cells"]["R/B1"]
    replay = result["drift_vs_stage1"]["models"]["S"]
    assert (replay["prompts"], replay["replies_identical"], len(replay["class_differs"])) == (5, 4, 1)
    # DR3: the final test's draw (every C1 candidate, each fault sample's own coin, the blinding) as well as an
    # iteration's: each label set drawn under two hash seeds is the same three files.
    test_dir = tmp_path / "test"
    test_dir.mkdir()
    test_runs = _b_runs(test_dir, prov, {"what": "b-arms", "split": "test", "iteration": None}, SEALED)
    test_runs.append(_c2_run(test_dir, prov, monkeypatch))  # Determinism review SF2: C2 in the digest and the draw
    test_scored = [*scored[: -len(runs)], *test_runs, "--test-prompts", str(sealed)]
    for draw, argv, where in (("iteration:2", scored, tmp_path), ("test", test_scored, test_dir)):
        drawn = []
        for seed in ("1", "2"):
            set_dir = where / f"{draw.replace(':', '')}-{seed}"
            cmd = [*argv, "--out", str(where / f"d{seed}.json"), "--labels-dir", str(set_dir), "--draw", draw]
            subprocess.run(cmd, cwd=root, env={**env, "PYTHONHASHSEED": seed}, check=True, capture_output=True)
            drawn.append([(set_dir / f).read_bytes() for f in ("sheet.jsonl", "key/key.jsonl", "items.jsonl")])
        assert drawn[0] == drawn[1], draw
        assert drawn[0][1].count(b"\n") > 1, draw  # the key holds items, not just its header


# --- the A3 rerun against stage 1's own replies (O106) -------------------------------------------------------------


def _rerun_from_stage1(tmp_path: Path, model: str, pids: list[str], edit: Callable[[list[Any]], None]) -> Path:
    """A dev A3 rerun file whose attempts are stage 1's own seed-0 attempts, `edit` applied to them."""
    reference = drift.stage1_replies(model, INST)
    out = tmp_path / f"a3-dev-{model}.jsonl"
    samples = []
    for pid in pids:
        attempts = json.loads(json.dumps(reference[pid]))
        samples.append(
            sample_record(SampleKey("stage1-a3", model, "A3", pid, 0), POOL[pid], attempts, len(attempts) - 1)
        )
    edit(samples)
    out.write_text("".join(json.dumps(r) + "\n" for r in [head("A3", model=model), *samples]))
    return out


def _replayed(paths: list[Path]) -> dict[str, Any]:
    outs, ctx = load(paths)
    return drift.compare(outs, ctx.a3_dev_attempts, INST, ARMS_YAML)


def test_the_a3_rerun_is_held_to_stage_1s_seed_0_replies_prompt_by_prompt(tmp_path: Path) -> None:
    stage1 = [json.loads(line) for line in (drift.STAGE1_RUNS / "S-A3-dev.jsonl").read_text().splitlines()][1:]
    seed0 = {r["prompt_id"]: r["attempts"] for r in stage1 if r["seed"] == 0}
    reference = drift.stage1_replies("S", INST)
    assert reference == seed0  # the reference is stage 1's seed-0 run, read independently here
    assert len(drift.stage1_replies("R", INST)) == len(POOL)  # R's pin is its committed file's too (O106 N5)
    assert reference != {r["prompt_id"]: r["attempts"] for r in stage1 if r["seed"] == 1}
    pids = [pid for pid in sorted(seed0) if len(seed0[pid]) >= 2][:3]  # several attempts: every one is compared
    assert "f06" not in pids  # stage 1 refused f06 as out_of_range at its last attempt

    def change(samples: list[Any]) -> None:
        samples[1]["attempts"][-1]["raw"] = "{not json"  # a parse failure stage 1 didn't have
        samples[2]["attempts"][0]["raw"] += " "  # an earlier attempt's text differs; the last, which M1 reads, doesn't
        samples[3]["attempts"][-1]["raw"] = R0_HEAVY  # refused too, but over_budget: the code differs (O106)

    out = _rerun_from_stage1(tmp_path, "S", [*pids, "f06"], change)
    got = _replayed([out])["models"]["S"]
    assert (got["prompts"], got["replies_identical"]) == (4, 1)
    assert (got["m1_class_agrees"], got["class_differs"]) == (2, sorted([pids[1], "f06"]))
    assert got["stage1_run_sha256"] == INST.stage1_a3_runs["S"]
    tuning = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1])
    assert _replayed([tuning]) == {"models": {}, "why": "no dev A3 rerun in this run set"}
    test = tmp_path / "a3-test.jsonl"  # the final test's A3 rerun has no stage 1 counterpart: never replayed
    server: Any = _Server([R0_CRATE])
    runcell.run_cell(head("A3", run_set=("a3-rerun", "test", None)), test, [POOL[TEST_IDS[0]]],
                     runcell.a3_sampler(server, ARMS_YAML, INST), inst=INST)  # fmt: skip
    assert _replayed([test])["models"] == {}


def test_a_rerun_prompt_stage_1_lacks_is_refused() -> None:
    o = mk("S", "A3", "zz-no-such-prompt")
    with pytest.raises(FileRefused, match="has no prompt"):
        drift.compare([o], {o.key: [{"raw": "x"}]}, INST, ARMS_YAML)


def test_a_run_of_another_model_or_a_second_file_of_one_cell_is_refused(tmp_path: Path) -> None:
    # The O106 review's Trust blocker: the replay keys stage 1's pins by model; "r" opened R's file on macOS, then
    # crashed.
    for arm, model in (("A3", "r"), ("A3", "../runs/R"), ("A3", "Q"), ("A3", C2_MODEL), ("C2", "S"), ("C2", "R")):
        bad = tmp_path / f"{arm}-{model.replace('/', '_')}.jsonl"  # C2 is the hosted model's alone, and only C2 (O109)
        bad.write_text(json.dumps(head(arm, model=model)) + "\n")
        with pytest.raises(FileRefused, match=f"isn't arm {arm}'s"):
            load([bad])
    first = _run(tmp_path, "B1", [CLEAN], SLICE[:1])
    other = tmp_path / "other"
    other.mkdir()
    second = _run(other, "B1", [CLEAN], SLICE[1:2])  # the other half of one cell, in a second file
    with pytest.raises(FileRefused, match="two run files"):
        load([first, second])


def test_a_stage_1_run_that_isnt_the_pinned_one_is_refused(tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    runs.mkdir()
    (runs / "S-A3-dev.jsonl").write_bytes((drift.STAGE1_RUNS / "S-A3-dev.jsonl").read_bytes() + b"\n")
    with pytest.raises(FileRefused, match="pins"):
        drift.stage1_replies("S", INST, runs)
    with pytest.raises(FileRefused, match="can't be read"):
        drift.stage1_replies("R", INST, runs)
