"""Stage 1b's scorer, run sets, label formats and labelling sets (brief §5, §7, §8; plan §4, §5, §6; checklist W11;
build round 1's folds)."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import score
from _support import ARMS_YAML, CLEAN, HEAVY, INST, NOW, OVERLAP, PROV, FakeModel, head, pack
from specgen1b import HERE, freeze, labels, labelsets, outcomes, prompts, provenance, run, runset, scorer, stats
from specgen1b.arms import ARMS, B_ARMS, HOSTED
from specgen1b.instrument import read_instrument
from specgen1b.labels import Label
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey, read_run
from specgen1b.strict import FileRefused

POOL = {p["id"]: p for p in prompts.tuning_pool()}
TEST_RUN = ("b-arms", "test", None)
SLICE = prompts.slice_ids(2, INST)
R0_CRATE = json.dumps({"intent": "x", "name": "crate", "primitives": [
    {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 50], "material": "wood"}]})  # fmt: skip
R0_HEAVY = json.dumps({"intent": "x", "name": "block", "primitives": [
    {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [100, 100, 100], "material": "concrete"}]})  # fmt: skip


def mk(model: str, arm: str, pid: str, *, m1: bool = True, deg: bool = False, step5: int = 0) -> Outcome:
    pk = "stage1-a3" if arm == "A3" else "p" * 64
    return Outcome(SampleKey(pk, model, arm, pid, 0), ("b-arms", "test", None), "furniture", None, None, "accepted",
                   None, m1, deg, (), step5, 1, True, 1, False, 10, 1.0)  # fmt: skip


def lab(o: Outcome, value: str = "yes", *, weight: float = 1.0, drawn_as: str = "c1", label_set: str = "test") -> Label:
    return Label(label_set, o.key, value, (), drawn_as, weight)


def _run(tmp_path: Path, arm: str, replies: list[str], ids: list[str], **h: Any) -> Path:
    out = tmp_path / f"{h.get('model', 'S')}-{arm}-{h.get('run_set', ('', '', 1))[2]}.jsonl"
    sampler = run.b_arm_sampler(FakeModel(replies), pack(), ARMS[arm], INST, ARMS_YAML)
    run.run_cell(head(arm, **h), out, [POOL[i] for i in ids], sampler, seed=0)
    return out


def load(paths: list[Path], *, rescore: bool = False) -> tuple[list[Outcome], runset.Context]:
    return runset.load(paths, POOL, INST, PROV["frozen"], NOW, rescore=rescore)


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


def test_s2_counts_steps_2_to_5_and_never_a_parse_failure(tmp_path: Path) -> None:
    # WB9: brief §5's S2 is steps 2 to 5; a B arm whose every attempt fails to parse adds nothing to it.
    out = _run(tmp_path, "B1", ["{not json"] * 4, SLICE[:1])
    ((o,), _) = load([out])
    assert (o.klass, o.s2_codes) == ("parse_failure", ())


def test_a_degenerate_m1_pass_is_no_candidate(tmp_path: Path) -> None:
    single = next(p for p in POOL.values() if p["stratum"] == "furniture" and not p.get("single_ok"))
    out = _run(tmp_path, "B0", [R0_CRATE], [single["id"]])
    ((o,), _) = load([out])
    assert (o.m1_pass, o.degenerate, o.c0_candidate) == (True, True, False)


# --- one run set (DB1, WB1, X4), on the tree it ran on (DB2, X5) ---------------------------------------------------


def test_cell_metrics_report_m1_s1_s2_s3_and_the_candidates(tmp_path: Path) -> None:
    out = _run(tmp_path, "B1", [OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY], SLICE[:3])
    outs, ctx = load([out])
    assert (ctx.split, ctx.iteration, ctx.moved) == ("tuning", 1, ())
    m = scorer.cell_metrics(("S", "B1"), outs, INST)
    assert m["m1"]["rate"] == pytest.approx(2 / 3)
    assert m["s1_rules_pass"]["rate"] == pytest.approx(1 / 2)  # B1 kept the overlap: no H2
    assert m["s2_fault_mix"] == {"over_budget": 1, "parts_overlap": 1}
    assert m["c1_candidate"]["rate"] == pytest.approx(1 / 3)
    with pytest.raises(FileRefused, match="other frozen files"):
        runset.load([out], POOL, INST, {"stage1": {}, "stage1b": {}}, NOW, rescore=False)
    with pytest.raises(FileRefused, match="two run files"):
        load([out, out])


class _Server:
    def __init__(self, replies: list[str]) -> None:
        self.model = FakeModel(replies)

    def chat(self, body: dict[str, Any]) -> Any:
        return self.model(body)[0]


def test_a_run_set_is_one_split_one_iteration_and_one_pack_per_cell(tmp_path: Path) -> None:
    k1 = _run(tmp_path, "B0", [R0_CRATE], SLICE[:1])
    k3 = _run(tmp_path, "B1", [CLEAN], SLICE[:1], run_set=("b-arms", "tuning", 3))
    with pytest.raises(FileRefused, match="more than one split or iteration"):
        load([k1, k3])
    test = _run(tmp_path, "B1", [CLEAN], SLICE[:1], run_set=("b-arms", "test", None))
    with pytest.raises(FileRefused, match="more than one split or iteration"):
        load([k1, test])
    a3_test = tmp_path / "a3.jsonl"
    run.run_cell(head("A3", run_set=("a3-rerun", "test", None)), a3_test, [POOL[SLICE[0]]],
                 run.a3_sampler(_Server([R0_CRATE]), ARMS_YAML, 0), seed=0)  # type: ignore[arg-type]  # fmt: skip
    with pytest.raises(FileRefused, match="reads the A3 rerun of dev"):
        load([k1, a3_test])
    assert load([test, a3_test])[1].split == "test"
    other = tmp_path / "other"
    other.mkdir()
    twin = _run(other, "B0", [R0_CRATE], SLICE[1:2], pack={"number": 2, "sha256": "9" * 64, "key": "9" * 64})
    with pytest.raises(FileRefused, match="more than one pack"):
        load([k1, twin])


@pytest.mark.parametrize(
    "field",
    [("src_tree", "9" * 40), ("data_sha256", {}), ("lockfile", {}), ("spike_tree", {"stage1": "x", "stage1b": "3"})],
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
    out = [mk("R", arm, f"p{i:03d}") for i in range(c1)]
    out += [mk("R", arm, f"p{i:03d}", step5=1) for i in range(c1, c1 + faulty)]
    return out + [mk("R", arm, f"p{i:03d}", m1=False) for i in range(c1 + faulty, n)]


def test_an_iterations_four_labels_stand_for_their_whole_cell() -> None:
    # X1: 4 of a cell's 14 C1 candidates drawn, all yes: each stands for 14/4 candidates, so C1 is 14/20, not 4/20.
    cell = _cell("B1", 20, c1=14, faulty=3)
    drawn = {o.key: lab(o, weight=14 / 4, label_set="k02") for o in cell[:4]}
    got = scorer.labelled(cell, drawn, INST)["R/B1"]
    assert got["c1"]["rate"] == pytest.approx(14 / 20)
    assert got["c0"] == {"rate": None, "why": "the draw covers only C1 candidates"}  # WB2: C0 isn't estimable here


def test_the_a3_reruns_c0_and_the_final_tests_c0_count_every_candidate_once_in_expectation() -> None:
    a3 = [mk("R", "A3", f"p{i:03d}") for i in range(10)] + [mk("R", "A3", f"q{i:03d}", m1=False) for i in range(10)]
    drawn = {o.key: lab(o, weight=10 / 4, drawn_as="c0", label_set="k02") for o in a3[:4]}
    assert scorer.labelled(a3, drawn, INST)["R/A3"]["c0"]["rate"] == pytest.approx(10 / 20)
    b2 = _cell("B2", 20, c1=8, faulty=8)
    final = {o.key: lab(o) for o in b2[:8]}
    final |= {o.key: lab(o, weight=4.0, drawn_as="fault_sample") for o in b2[8:10]}  # two of the eight drawn, weight 4
    got = scorer.labelled(b2, final, INST)["R/B2"]
    assert (got["c1"]["rate"], got["c0"]["rate"]) == (pytest.approx(8 / 20), pytest.approx(16 / 20))


def test_a_cell_with_no_labels_or_only_c1_draws_reports_none_with_its_reason() -> None:
    c2 = [mk("R", "C2", f"p{i:03d}") for i in range(4)] + [mk("R", "C2", "q", step5=1)]
    got = scorer.labelled(c2, {o.key: lab(o) for o in c2[:4]}, INST)["R/C2"]
    assert got["c0"]["rate"] is None  # C2's step 5 faults are never drawn (plan §5)
    s_cut = [mk("S", "B1", "p")]
    assert scorer.labelled(s_cut, {}, INST)["S/B1"]["c1"] == {"rate": None, "why": "not labelled in this set"}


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
    assert (d["rule"], d["candidates"]) == (1, ["B2", "B3"])  # B1's 0.85 clears P, its bound doesn't; C2 never
    assert d["rule1"]["B1"]["rate"] >= 0.8 > d["rule1"]["B1"]["lo"]
    assert d["rule1"]["B0"]["level"] == pytest.approx(0.9875)
    outs, labelled = _arms({"B0": 0.1, "B1": 0.6, "B2": 0.6, "B3": 0.6})
    d = scorer.decision(outs, labelled, INST, "R")
    assert (d["rule"], d["adopted"]) == (2, ["B1-B0"])
    assert (d["rule2"]["B3-B2"]["metric"], d["rule2"]["B1-B0"]["level"]) == ("m1", pytest.approx(1 - 0.05 / 3))
    outs, labelled = _arms({"B0": 0.3, "B1": 0.35, "B2": 0.35, "B3": 0.35})
    d = scorer.decision(outs, labelled, INST, "R")
    assert d["rule"] == 3
    assert d["rule2"]["B1-B0"]["lo"] <= 0 < d["rule2"]["B1-B0"]["delta"]  # higher, but its interval reaches zero


def test_h3_is_read_on_m1_overall() -> None:
    outs, labelled = _arms({"B0": 0.2, "B1": 0.2, "B2": 0.2, "B3": 0.2})
    outs = [
        o if o.key.arm != "B2" or int(o.key.prompt_id[1:]) % 2 else mk("R", "B2", o.key.prompt_id, m1=False)
        for o in outs
    ]
    d = scorer.decision(outs, labelled, INST, "R")
    assert d["rule2"]["B3-B2"]["delta"] == pytest.approx(0.5)
    assert "B3-B2" in d["adopted"]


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
        ({"weight": float("inf")}, "weight"),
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
    assert labelsets.iteration_items([mk("S", "B0", SLICE[0])], 4, SLICE, INST)[1] == {"S/B0": 3}
    off = [mk("S", "B0", f"x{i:03d}") for i in range(6)]
    assert labelsets.iteration_items(off, 4, SLICE, INST) == ([], {})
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


def test_the_cli_draws_an_iteration_set_and_scores_its_labels(tmp_path: Path, cli: Any, capsys: Any) -> None:
    runs = [str(_run(tmp_path, a, [R0_CRATE if a == "B0" else CLEAN] * 20, SLICE, run_set=("b-arms", "tuning", 2)))
            for a in B_ARMS]  # fmt: skip
    set_dir = tmp_path / "k02"
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(set_dir), "--draw", "iteration:2")[0] == 0
    outs, _ = load([Path(r) for r in runs])
    per_cell = [min(4, sum(o.c1_candidate for o in outs if o.key.arm == a)) for a in B_ARMS]
    assert len(labels.read_key(set_dir / "key" / "key.jsonl")[2]) == sum(per_cell) >= 12
    labels_args = _all_yes(set_dir, "k02")
    code, result = cli(tmp_path, "--runs", *runs, *labels_args)
    assert code == 0
    assert result["run_set"] == {"split": "tuning", "iteration": 2, "rescored_on_a_moved_tree": []}
    b1 = sum(o.c1_candidate for o in outs if o.key.arm == "B1")  # all yes: each drawn label stands for b1/4 of them
    assert result["labelled"]["S/B1"]["c1"]["rate"] == pytest.approx(b1 / len(SLICE))
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(set_dir), "--draw", "iteration:2")[0] == 2  # no overwrite
    assert "exists" in capsys.readouterr().err
    assert cli(tmp_path, "--runs", *runs, "--labels-dir", str(tmp_path / "k04"), "--draw", "iteration:4")[0] == 2
    assert "its own runs" in capsys.readouterr().err
    assert cli(tmp_path, "--runs", *runs, *labels_args, "--decide")[0] == 2
    assert "final test" in capsys.readouterr().err


def test_the_cli_decides_on_the_final_test_with_the_cut_its_key_records(tmp_path: Path, cli: Any, capsys: Any) -> None:
    runs = [
        str(_run(tmp_path, a, [R0_CRATE if a == "B0" else CLEAN] * 4, SLICE[:4], model=m, run_set=TEST_RUN))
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
    with pytest.raises(SystemExit):
        scorer.parse_args(["--runs", "x", "--out", "y", "--decide"])  # X10: no labels, no rule
    with pytest.raises(SystemExit):
        scorer.parse_args(["--runs", "x", "--out", "y", "--labels-dir", "d", "--draw", "iteration:2", "--cut-s"])
    capsys.readouterr()


# --- the whole scorer, frozen, in two processes (DB4) --------------------------------------------------------------


def _frozen_copy(tmp_path: Path) -> Path:
    root = tmp_path / "spikes"
    base = root / "specgen1b"
    (base / "packs").mkdir(parents=True)
    for p in [*HERE.glob("*.py"), *HERE.glob("*.yaml")]:
        (base / p.name).write_bytes(p.read_bytes())
    for p in (HERE / "packs").glob("*.yaml"):
        (base / "packs" / p.name).write_bytes(p.read_bytes())
    (root / "specgen").symlink_to(HERE.parent / "specgen")
    freeze.write(base, "c" * 64)
    return root


def test_the_scorer_scores_and_draws_alike_under_two_hash_seeds(tmp_path: Path) -> None:
    # Both models, faults of several codes, both kinds of candidate, so an order bug has something to reorder.
    root = _frozen_copy(tmp_path)
    prov = provenance.provenance(root / "specgen1b")
    mix = {
        "B0": [R0_CRATE, R0_HEAVY],
        "B1": [CLEAN, OVERLAP, HEAVY],
        "B2": [OVERLAP, CLEAN],
        "B3": [HEAVY],
    }  # B3 fails every attempt: S2 holds over_budget beside B1's overlaps
    runs = []
    for m in ("S", "R"):
        for a in B_ARMS:
            h = run.header(prov, run={"what": "b-arms", "split": "tuning", "iteration": 2}, pack=pack(), arm=a,
                           model={"id": m}, runtime="b", machine="t", prompt_source={}, schema=pack().schema(ARMS[a]),
                           inst=INST, arms_yaml=ARMS_YAML)  # fmt: skip
            out = tmp_path / f"{m}-{a}.jsonl"
            sampler = run.b_arm_sampler(FakeModel((mix[a] * 80)[:80]), pack(), ARMS[a], INST, ARMS_YAML)
            run.run_cell(h, out, [POOL[i] for i in SLICE], sampler, seed=0)
            runs.append(str(out))
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "PYTHONPATH": str(HERE.parents[1] / "src")}
    scored = [sys.executable, "-m", "specgen1b.scorer", "--runs", *runs]
    checked = subprocess.run([*scored, "--out", str(tmp_path / "r.json"), "--check"], cwd=root, env=env,
                             capture_output=True, text=True, check=False)  # fmt: skip
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert "scorer --check: PASS" in checked.stdout
    subprocess.run([*scored, "--out", str(tmp_path / "once.json")], cwd=root, env=env, check=True, capture_output=True)
    result = json.loads((tmp_path / "once.json").read_text())
    assert len({c for cell in result["cells"].values() for c in cell["s2_fault_mix"]}) >= 2
    drawn = []
    for seed in ("1", "2"):
        set_dir = tmp_path / f"k02-{seed}"
        draw = [
            *scored,
            "--out",
            str(tmp_path / f"d{seed}.json"),
            "--labels-dir",
            str(set_dir),
            "--draw",
            "iteration:2",
        ]
        subprocess.run(draw, cwd=root, env={**env, "PYTHONHASHSEED": seed}, check=True, capture_output=True)
        drawn.append([(set_dir / f).read_bytes() for f in ("sheet.jsonl", "key/key.jsonl", "items.jsonl")])
    assert drawn[0] == drawn[1]
