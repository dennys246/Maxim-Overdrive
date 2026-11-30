"""Stage 1b's scorer, label formats and labelling sets (brief §5, §7, §8; plan §4, §5, §6; checklist W11)."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import protocol
import pytest
from _support import ARMS_YAML, CLEAN, HEAVY, INST, OVERLAP, FakeModel, pack
from specgen1b import HERE, freeze, labels, labelsets, outcomes, prompts, run, scorer, stats
from specgen1b.arms import ARMS, B_ARMS
from specgen1b.labels import Label
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey, read_run
from specgen1b.strict import FileRefused
from test_specgen1b_runs import PROV, head

POOL = {p["id"]: p for p in prompts.tuning_pool()}
SLICE = prompts.slice_ids(2, INST)


def mk(model: str, arm: str, pid: str, *, m1: bool = True, deg: bool = False, step5: int = 0) -> Outcome:
    pk = "stage1-a3" if arm == "A3" else "p" * 64
    return Outcome(SampleKey(pk, model, arm, pid, 0), "furniture", None, None, "accepted", None, m1, deg, (), step5,
                   1, True, 1, False, 10, 1.0)  # fmt: skip


def yes(o: Outcome, value: str = "yes", weight: float = 1.0, drawn_as: str = "c1") -> tuple[SampleKey, Label]:
    return o.key, Label(o.key, value, (), drawn_as, weight)


# --- re-derivation ------------------------------------------------------------------------------------------------


def _b_run(tmp_path: Path, arm: str, replies: list[str], ids: list[str]) -> Path:
    out = tmp_path / f"{arm}.jsonl"
    chosen = [POOL[i] for i in ids]
    run.run_cell(
        head(arm), out, chosen, run.b_arm_sampler(FakeModel(replies), pack(), ARMS[arm], INST, ARMS_YAML), seed=0
    )
    return out


def test_every_verdict_is_re_derived_from_the_raw_replies(tmp_path: Path) -> None:
    out = _b_run(tmp_path, "B2", [OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY], SLICE[:2])
    h, samples = read_run(out)
    packs = outcomes.packs_by_hash(INST)
    got = [
        outcomes.outcome(s, h, POOL[s["key"]["prompt_id"]], packs=packs, inst=INST, arms_yaml=ARMS_YAML)
        for s in samples
    ]
    assert [(o.m1_pass, o.c1_candidate, o.attempts, o.code) for o in got] == [
        (True, True, 2, None),
        (False, False, 4, "over_budget"),
    ]
    samples[0]["attempts"][1]["klass"] = "refused"  # a recorded verdict is never read
    samples[0]["scored"] = 0
    o = outcomes.outcome(
        samples[0], h, POOL[samples[0]["key"]["prompt_id"]], packs=packs, inst=INST, arms_yaml=ARMS_YAML
    )
    assert (o.m1_pass, o.scored_disagrees) == (True, True)
    with pytest.raises(FileRefused, match="no pack"):
        outcomes.outcome(samples[0], h, POOL[samples[0]["key"]["prompt_id"]], packs={}, inst=INST, arms_yaml=ARMS_YAML)


def test_a_degenerate_m1_pass_is_no_candidate(tmp_path: Path) -> None:
    # Stage 1's M2 (a): one primitive where the prompt doesn't allow one. It passes M1 and isn't a C0 candidate.
    single = next(p for p in POOL.values() if p["stratum"] == "furniture" and not p.get("single_ok"))
    one_box = '{"format": "r1", "intent": "x", "name": "slab", "parts": [{"name": "slab", "function": "other", '
    one_box += '"rests_on": ["floor"]}], "primitives": [{"part": 0, "kind": "box", "min_cm": [0, 0, 0], '
    one_box += '"max_cm": [40, 40, 50], "material": "wood"}]}'
    out = tmp_path / "one.jsonl"
    run.run_cell(
        head("B1"), out, [single], run.b_arm_sampler(FakeModel([one_box]), pack(), ARMS["B1"], INST, ARMS_YAML), seed=0
    )
    (o,) = scorer.load([out], POOL, INST, PROV["frozen"])
    assert (o.m1_pass, o.degenerate, o.c0_candidate) == (True, True, False)


def test_the_a3_rerun_is_scored_by_stage_1s_protocol_and_meets_step_5_for_c1() -> None:
    overlap_r0 = json.dumps({"intent": "x", "name": "pair", "primitives": [
        {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 40], "material": "wood"},
        {"kind": "box", "min_cm": [20, 0, 0], "max_cm": [60, 40, 40], "material": "wood"}]})  # fmt: skip
    rec = {"key": {"pack": "stage1-a3", "model": "R", "arm": "A3", "prompt_id": SLICE[0], "seed": 0},
           "prompt": {"stratum": "furniture", "family": None, "seen": None}, "scored": 0,
           "attempts": [{"raw": overlap_r0, "finish": "stop", "context_overflow": False}]}  # fmt: skip
    o = outcomes.outcome(rec, {}, POOL[SLICE[0]], packs={}, inst=INST, arms_yaml=ARMS_YAML)
    assert (o.m1_pass, o.c0_candidate, o.c1_candidate, o.step5_faults) == (True, True, False, 1)


# --- metrics, composites and the rule -------------------------------------------------------------------------------


def test_cell_metrics_report_m1_s1_s2_s3_and_the_candidates(tmp_path: Path) -> None:
    out = _b_run(tmp_path, "B1", [OVERLAP, CLEAN, HEAVY, HEAVY, HEAVY, HEAVY], SLICE[:3])
    outs = scorer.load([out], POOL, INST, PROV["frozen"])
    m = scorer.cell_metrics(("S", "B1"), outs, INST)
    assert m["m1"]["rate"] == pytest.approx(2 / 3)
    assert m["s1_rules_pass"]["rate"] == pytest.approx(1 / 2)  # B1 kept the overlap: no H2
    assert m["s2_fault_mix"] == {"over_budget": 1, "parts_overlap": 1}
    assert m["c1_candidate"]["rate"] == pytest.approx(1 / 3)
    with pytest.raises(FileRefused, match="other frozen files"):
        scorer.load([out], POOL, INST, {"stage1": {}, "stage1b": {}})
    with pytest.raises(FileRefused, match="two run files"):
        scorer.load([out, out], POOL, INST, PROV["frozen"])


def test_the_objective_is_the_mean_c1_candidate_rate_over_the_four_b_arms() -> None:
    cells = {("S", a): [mk("S", a, "p1"), mk("S", a, "p2", step5=1 if a != "B0" else 0)] for a in B_ARMS}
    assert scorer.objective(cells) == {"S": pytest.approx((1 + 0.5 * 3) / 4)}
    del cells[("S", "B3")]
    assert scorer.objective(cells) == {}  # three arms are not the objective


def test_c0_counts_the_fault_sample_four_times_and_c1_needs_every_candidate_labelled() -> None:
    clean, faulty, undrawn = mk("R", "B2", "a"), mk("R", "B2", "b", step5=1), mk("R", "B2", "c", step5=1)
    lab = dict([yes(clean), yes(faulty, weight=4.0, drawn_as="fault_sample")])
    assert [scorer.c0_weighted(o, lab) for o in (clean, faulty, undrawn)] == [(1.0, 1.0), (4.0, 1.0), (0.0, 1.0)]
    assert [scorer.c1_value(o, lab) for o in (clean, faulty)] == [1.0, 0.0]
    scorer.require_labels([clean, faulty, undrawn], lab, ["R"])
    with pytest.raises(FileRefused, match="every C1 candidate"):
        scorer.require_labels([clean, mk("R", "B3", "z")], lab, ["R"])
    scorer.require_labels([mk("S", "B3", "z")], lab, ["R"])  # S cut: its candidates go unlabelled


def _arms(rates: dict[str, float], n: int = 60) -> tuple[list[Outcome], dict[SampleKey, Label]]:
    """n prompts per B arm; the first rate·n of each arm's C1 candidates labelled yes, the rest no."""
    outs, lab = [], {}
    for a, r in rates.items():
        for i in range(n):
            o = mk("R", a, f"p{i:03d}")
            outs.append(o)
            lab[o.key] = Label(o.key, "yes" if i < round(r * n) else "no", (), "c1", 1.0)
    return outs, lab


def test_the_rule_reads_rule_1_then_rule_2_then_rule_3() -> None:
    outs, lab = _arms({"B0": 0.6, "B1": 0.85, "B2": 1.0, "B3": 1.0})
    d = scorer.decision(outs, lab, INST, "R")
    assert (d["rule"], d["candidates"]) == (1, ["B2", "B3"])  # B1's 0.85 clears P, its lower bound doesn't
    assert d["rule1"]["B1"]["rate"] >= 0.8 > d["rule1"]["B1"]["lo"]
    assert d["rule1"]["B0"]["level"] == pytest.approx(0.9875)
    outs, lab = _arms({"B0": 0.1, "B1": 0.6, "B2": 0.6, "B3": 0.6})
    d = scorer.decision(outs, lab, INST, "R")
    assert (d["rule"], d["adopted"]) == (2, ["B1-B0"])
    assert (d["rule2"]["B3-B2"]["metric"], d["rule2"]["B1-B0"]["level"]) == ("m1", pytest.approx(1 - 0.05 / 3))
    outs, lab = _arms({"B0": 0.3, "B1": 0.35, "B2": 0.35, "B3": 0.35})
    d = scorer.decision(outs, lab, INST, "R")
    assert d["rule"] == 3
    assert d["rule2"]["B1-B0"]["lo"] <= 0 < d["rule2"]["B1-B0"]["delta"]  # higher, but its interval reaches zero


def test_h3_is_read_on_m1_overall() -> None:
    outs, lab = _arms({"B0": 0.2, "B1": 0.2, "B2": 0.2, "B3": 0.2})
    outs = [
        o if o.key.arm != "B2" or int(o.key.prompt_id[1:]) % 2 else mk("R", "B2", o.key.prompt_id, m1=False)
        for o in outs
    ]
    d = scorer.decision(outs, lab, INST, "R")
    assert d["rule2"]["B3-B2"]["delta"] == pytest.approx(0.5)
    assert "B3-B2" in d["adopted"]


def test_intervals_use_the_bonferroni_levels_and_each_statistics_own_generator() -> None:
    assert stats.level(4) == pytest.approx(0.9875)
    assert stats.level(3) == pytest.approx(1 - 0.05 / 3)
    v = {f"p{i}": (float(i % 3 == 0), 1.0) for i in range(30)}
    a, b = stats.rate(v, "x", 0.95, 1000), stats.rate(v, "x", 0.95, 1000)
    assert a == b
    assert stats.rate(v, "x", 0.99, 1000)["lo"] <= a["lo"]
    assert stats.rate({}, "x", 0.95, 1000)["rate"] is None
    d = stats.paired_delta({"a": (1.0, 1.0), "b": (1.0, 1.0)}, {"a": (0.0, 1.0), "b": (1.0, 1.0)}, "d", 0.95, 1000)
    assert d["delta"] == pytest.approx(0.5)
    assert stats.paired_delta({"a": (1.0, 1.0)}, {"b": (1.0, 1.0)}, "d", 0.95, 1000)["delta"] is None


# --- the label formats ------------------------------------------------------------------------------------------------


def _label_files(
    tmp_path: Path, rows: list[dict[str, Any]], *, key_set: str = "k02", lab_set: str = "k02"
) -> tuple[Path, Path]:
    key, lab = tmp_path / "key.jsonl", tmp_path / "labels.jsonl"
    k = {
        "id": "r001",
        "pack": "p",
        "model": "S",
        "arm": "B1",
        "prompt_id": "f01",
        "seed": 0,
        "drawn_as": "c1",
        "weight": 1.0,
    }
    key.write_text(json.dumps(labels.header(labels.KEY, key_set)) + "\n" + json.dumps(k) + "\n")
    lab.write_text("".join(json.dumps(r) + "\n" for r in [labels.header(labels.LABELS, lab_set), *rows]))
    return key, lab


def test_labels_join_through_their_key_with_the_failures_ticked(tmp_path: Path) -> None:
    row = {"id": "r001", "label": "partly", "failures": ["floating", "proportion"], "note": "the seat floats"}
    got = labels.read_labels(*_label_files(tmp_path, [row]), INST)
    lab = got[("k02", "r001")]
    assert (lab.sample, lab.label, lab.failures) == (
        SampleKey("p", "S", "B1", "f01", 0),
        "partly",
        ("floating", "proportion"),
    )


@pytest.mark.parametrize(
    ("rows", "match"),
    [
        ([{"id": "r001", "label": "maybe", "failures": []}], "yes, partly or no"),
        ([{"id": "r001", "label": "no", "failures": ["wobbly"]}], "unknown"),
        ([{"id": "r001", "label": "no", "failures": ["floating", "floating"]}], "repeat"),
        ([{"id": "r001", "label": "no"}], "missing"),
        ([{"id": "r001", "label": "no", "failures": [], "colour": 1}], "unknown keys"),
        ([{"id": "r009", "label": "no", "failures": []}], "no such id"),
        ([{"id": "r001", "label": "no", "failures": []}] * 2, "twice"),
        ([{"id": "r001", "label": "no", "failures": [], "note": 3}], "note"),
    ],
)
def test_a_labels_file_outside_its_format_is_refused(tmp_path: Path, rows: list[dict[str, Any]], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(*_label_files(tmp_path, rows), INST)


def test_labels_of_another_set_or_version_are_refused(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="set"):
        labels.read_labels(*_label_files(tmp_path, [], lab_set="k04"), INST)
    key, lab = _label_files(tmp_path, [])
    lab.write_text(json.dumps({**labels.header(labels.LABELS, "k02"), "version": 2}) + "\n")
    with pytest.raises(FileRefused, match="version"):
        labels.read_labels(key, lab, INST)
    with pytest.raises(FileRefused, match="labelled twice"):
        labels.by_sample({("k02", "r001"): yes(mk("S", "B1", "f"))[1], ("k04", "r003"): yes(mk("S", "B1", "f"))[1]})


# --- the labelling sets -------------------------------------------------------------------------------------------


def test_an_iterations_set_is_four_c1_candidates_per_b_cell_and_four_c0_of_the_a3_rerun() -> None:
    outs = [
        mk(m, a, pid, step5=1 if i % 2 or a == "A3" else 0)  # the A3 rerun: C0 but not C1 candidates
        for m in ("S", "R")
        for a in (*B_ARMS, "A3")
        for i, pid in enumerate(SLICE)
    ]
    outs.append(mk("S", "B0", "x001"))  # off the slice: never drawn
    items, short = labelsets.iteration_items(outs, 2, SLICE, INST)
    assert (len(items), short) == (40, {})
    assert {it.outcome.key.prompt_id for it in items} <= set(SLICE)
    assert all(it.outcome.c1_candidate for it in items if it.outcome.key.arm != "A3")
    assert sum(it.outcome.step5_faults > 0 for it in items) == 8  # the A3 rerun's draws are C0 candidates
    assert labelsets.iteration_items(outs, 2, SLICE, INST)[0] == items
    few = [mk("S", "B0", SLICE[0])]
    assert labelsets.iteration_items(few, 4, SLICE, INST)[1] == {"S/B0": 3}
    off = [mk("S", "B0", f"x{i:03d}") for i in range(6)]  # candidates, every one off the slice
    assert labelsets.iteration_items(off, 4, SLICE, INST) == ([], {})
    with pytest.raises(ValueError, match="even"):
        labelsets.iteration_items(outs, 3, SLICE, INST)


def test_the_test_set_draws_its_25_percent_alike_whether_or_not_s_is_cut() -> None:
    outs = [mk(m, a, f"t{i:03d}", step5=i % 2) for m in ("S", "R") for a in B_ARMS for i in range(200)]
    outs += [mk("R", "A3", "t000"), mk("R", "C2", "t001")]
    full = labelsets.test_items(outs, INST, cut_s=False)
    cut = labelsets.test_items(outs, INST, cut_s=True)
    assert [it for it in full if it.outcome.key.model == "R"] == cut[: len(cut)]
    assert all(it.outcome.key.model == "R" for it in cut)
    sampled = [it for it in full if it.drawn_as == "fault_sample"]
    assert all(it.weight == 4.0 for it in sampled)
    assert 0.18 < len(sampled) / 800 < 0.32
    assert {it.drawn_as for it in full if it.outcome.key.arm in ("A3", "C2")} == {"c0", "c1"}


def test_blinding_and_writing_keep_the_key_apart_and_never_overwrite(tmp_path: Path) -> None:
    items = [labelsets.Item(mk("S", "B1", pid), "c1", 1.0) for pid in SLICE[:5]]
    blinded = labelsets.blind(items, 4002)
    assert [i for i, _ in blinded] == ["r001", "r002", "r003", "r004", "r005"]
    assert sorted(it.outcome.key for _, it in blinded) == sorted(it.outcome.key for it in items)
    texts = {pid: POOL[pid]["text"] for pid in SLICE}
    labelsets.write_set(tmp_path, "k02", blinded, texts, lambda o: [{"t": "box"}])
    sheet = [json.loads(x) for x in (tmp_path / "sheet.jsonl").read_text().splitlines()]
    assert sheet[0] == labels.header(labels.SHEET, "k02")
    assert all(set(r) == {"id", "prompt"} for r in sheet[1:])
    page = (tmp_path / "items.jsonl").read_text()
    assert "B1" not in page  # nothing of the key reaches the page
    assert '"S"' not in page
    assert labels.read_key(tmp_path / "key" / "key.jsonl")[0] == "k02"
    with pytest.raises(FileExistsError):
        labelsets.write_set(tmp_path, "k02", blinded, texts, lambda o: [])


# --- the whole scorer, frozen, in two processes --------------------------------------------------------------------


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
    # The frozen copy's own scorer, run as `python -m specgen1b.scorer --check` from the copy: it scores in two more
    # processes under PYTHONHASHSEED 1 and 2, and both must print one digest (plan §7).
    root = _frozen_copy(tmp_path)
    prov = {**PROV, "frozen": {"stage1": protocol.check_frozen(), "stage1b": freeze.check(root / "specgen1b")}}
    r0_crate = json.dumps({"intent": "x", "name": "crate", "primitives": [
        {"kind": "box", "min_cm": [0, 0, 0], "max_cm": [40, 40, 50], "material": "wood"}]})  # fmt: skip
    runs = []
    for a in B_ARMS:
        h = run.header(prov, run={"what": "b-arms", "split": "tuning", "iteration": 2}, pack=pack(), arm=a,
                       model={"id": "S"}, runtime="b", machine="t", prompt_source={}, schema=pack().schema(ARMS[a]),
                       inst=INST, arms_yaml=ARMS_YAML)  # fmt: skip
        out = tmp_path / f"{a}.jsonl"
        model = FakeModel([CLEAN if a != "B0" else r0_crate] * 20)
        run.run_cell(
            h, out, [POOL[i] for i in SLICE], run.b_arm_sampler(model, pack(), ARMS[a], INST, ARMS_YAML), seed=0
        )
        runs.append(str(out))
    argv = ["--runs", *runs, "--out", str(tmp_path / "result.json"), "--check"]
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "PYTHONPATH": str(HERE.parents[1] / "src")}
    done = subprocess.run(
        [sys.executable, "-m", "specgen1b.scorer", *argv],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    assert "scorer --check: PASS" in done.stdout


def test_no_set_writes_an_svg_and_no_module_reaches_stage_1s_svg_renderer(tmp_path: Path) -> None:
    # O100 (PR #93): stage 1b retires labelling.py::svg; the 3D page is the only instrument.
    items = [labelsets.Item(mk("S", "B1", pid), "c1", 1.0) for pid in SLICE[:3]]
    labelsets.write_set(
        tmp_path, "k02", labelsets.blind(items, 4002), {p: POOL[p]["text"] for p in SLICE}, lambda o: []
    )
    assert not list(tmp_path.rglob("*.svg"))
    for path in sorted(HERE.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert "labelling" not in {a.name for a in node.names}, path.name
            if isinstance(node, ast.ImportFrom):
                assert node.module != "labelling", path.name
            if isinstance(node, ast.Attribute) and node.attr == "svg":
                raise AssertionError(f"{path.name} reaches an svg renderer: {ast.unparse(node)}")
