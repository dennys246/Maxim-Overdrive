"""Step 5b's scorer (plan step 5): every outcome re-derived by replaying the recorded replies through the pipeline's
own code, one run set per scoring, and the run-set refusals (O186 W-1; O187 (2), N4). No test calls a model or reads
git: the runs are the runner's own files from a scripted fake model (``_runs1c``)."""

from __future__ import annotations

import dataclasses
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
from _runs1c import STAGE1B_PROVENANCE, entry, load, make_run, mixed, tree
from specgen1b import provenance as provenance_1b
from specgen1b.strict import FileRefused
from specgen1c import labels, outcomes, records, runsets, scorer
from test_specgen1c_round import STOOL, round1
from test_specgen1c_t2 import LEG_A, LEG_B, SEAT

HISTORY = "Earlier revisions:"  # texts_05.yaml's history heading: a round after the first shows it


@pytest.fixture(autouse=True)
def _fixed_provenance(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    monkeypatch.setattr(runsets, "current_tree", tree)


def _fixed() -> Any:
    mp = pytest.MonkeyPatch()
    mp.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    return mp


@pytest.fixture(scope="module")
def step_p(tmp_path_factory: pytest.TempPathFactory) -> list[Path]:
    """Step P's batch 1 on both pipelines, made once for the tests that only read it."""
    out, mp = tmp_path_factory.mktemp("p"), _fixed()
    try:
        return [make_run(out, entry(n), "P", 1) for n in ("p4-b3", "p5-b3")]
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def scored_p(step_p: list[Path]) -> runsets.RunSet:
    return load(step_p)


def _keep_once(role: str, prompt: str, attempt: int) -> str:
    """Round 1 revises to the same stool (kept: no worse), round 2 is done; every other call as ``mixed``."""
    if role == "round":
        return json.dumps({"format": "done-1"}) if HISTORY in prompt else round1(STOOL, SEAT, LEG_A, LEG_B)
    return mixed(role, prompt, attempt)


@pytest.fixture(scope="module")
def t_runs(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """T2's batch 1 on a T2 pipeline and on a T3 one whose rounds keep a revision."""
    out, mp = tmp_path_factory.mktemp("t"), _fixed()
    try:
        return (
            make_run(out, entry("t2x", t2=True), "T2", 1),
            make_run(out, entry("t3x", t2=True, t3=True), "T2", 1, reply=_keep_once),
        )
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def panel(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out, mp = tmp_path_factory.mktemp("panel"), _fixed()
    try:
        return make_run(out, entry("p4-b3"), "P", None)
    finally:
        mp.undo()


def _lines(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text().splitlines()]


def _write(path: Path, rows: list[dict[str, Any]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def _copy(src: Path, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    return dst


def _edited(src: Path, dst: Path, edit: Any) -> Path:
    rows = _lines(src)
    edit(rows)
    return _write(dst, rows)


# --- re-derivation -----------------------------------------------------------------------------------------------


def test_a_steps_batch_scores_each_pipeline_from_its_replayed_replies(step_p: list[Path]) -> None:
    rs = load(step_p)
    assert rs.kind == "P"
    assert sorted(rs.digests) == ["p4-b3", "p5-b3"]
    assert len(rs.outcomes) == 40
    assert not any(o.scored_disagrees or o.verdicts_disagree for o in rs.outcomes)
    for name in ("p4-b3", "p5-b3"):
        counts = scorer.pipeline_counts([o for o in rs.outcomes if o.name == name])
        assert (counts["samples"], counts["batches"]) == (20, [1])
        assert 0 < counts["c1_candidates"] < counts["m1"] < 20  # the mix holds every kind of outcome
        assert counts["calls"]["geometry"] > 20  # retries
        assert counts["calls_per_c1_candidate"]["all"] == sum(counts["calls"].values()) / counts["c1_candidates"]


def test_each_outcome_is_the_scored_objects_check_not_the_records_verdict(tmp_path: Path, step_p: list[Path]) -> None:
    # Every verdict the record carries is flipped, and the scored index moved: the outcome stands, each difference
    # counted (stage 1b's scorer counts scored_disagrees the same way).
    def lie(rows: list[dict[str, Any]]) -> None:
        for rec in rows[1:]:
            for c in rec["calls"]:
                c["m1_pass"], c["passes"] = not c["m1_pass"], not c["passes"]
            rec["scored"] = 0

    honest = {o.key: o for o in load(step_p[:1]).outcomes}
    lied = load([_edited(step_p[0], tmp_path / "lied.jsonl", lie)]).outcomes
    assert all(o.verdicts_disagree for o in lied)
    moved = [o for o in lied if honest[o.key].calls["geometry"] > 1]
    assert moved
    assert all(o.scored_disagrees for o in moved)
    strip = ("verdicts_disagree", "scored_disagrees")
    assert [{**vars(o), **dict.fromkeys(strip)} for o in lied] == [
        {**vars(honest[o.key]), **dict.fromkeys(strip)} for o in lied
    ]


def test_a_request_this_tree_builds_differently_from_the_run_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    # S-1: a call's recorded messages aren't the ones this tree builds (an edited feedback sentence, a rebuilt round).
    def other(rows: list[dict[str, Any]]) -> None:
        rows[1]["calls"][0]["messages_digest"] = "sha256/c14n-1:" + "0" * 64

    with pytest.raises(FileRefused, match="S-1"):
        load([_edited(step_p[0], tmp_path / "x.jsonl", other)])


def test_a_retry_whose_feedback_differs_is_refused_at_that_retry(tmp_path: Path, step_p: list[Path]) -> None:
    # The first attempt's reply edited: the retry this tree builds feeds back other words than the run sent.
    rows = _lines(step_p[0])
    n = next(i for i, rec in enumerate(rows[1:], start=1) if len(rec["calls"]) > 1)
    rows[n]["calls"][0]["raw"] = rows[n]["calls"][-1]["raw"]  # now the first attempt passes: no retry is made
    with pytest.raises(FileRefused, match="calls the pipeline doesn't make"):
        load([_write(tmp_path / "x.jsonl", rows)])


def test_a_t3_sample_whose_scored_attempt_passed_m1_with_no_round_is_refused(
    tmp_path: Path, t_runs: tuple[Path, Path]
) -> None:
    def no_rounds(rows: list[dict[str, Any]]) -> None:
        for rec in rows[1:]:
            rec["calls"] = [c for c in rec["calls"] if c["role"] != "round"]
            if rec["scored"] is not None and rec["scored"] >= len(rec["calls"]):  # a kept round was scored
                rec["scored"] = max(i for i, c in enumerate(rec["calls"]) if c["role"] == "geometry")

    with pytest.raises(FileRefused, match="T3 sample whose scored attempt passed M1 makes a round"):
        load([_edited(t_runs[1], tmp_path / t_runs[1].name, no_rounds)])


def test_a_kept_round_is_the_scored_object_and_rounds_are_costed_apart(t_runs: tuple[Path, Path]) -> None:
    rs = load(list(t_runs))
    t3 = [o for o in rs.outcomes if o.name == "t3x"]
    kept = [o for o in t3 if o.calls.get("round") == 2]  # a kept revision, then done
    assert kept
    assert all(o.m1_pass for o in kept)
    rec = {records.SampleKey(**r["key"]): r for r in _lines(t_runs[1])[1:]}
    assert all(rec[o.key]["calls"][rec[o.key]["scored"]]["role"] == "round" for o in kept)
    c3, c2 = (scorer.pipeline_counts([o for o in rs.outcomes if o.name == n]) for n in ("t3x", "t2x"))
    assert {k: v for k, v in c3["calls"].items() if k != "round"} == c2["calls"]  # one list and geometry path
    per = c3["calls_per_c1_candidate"]
    assert per["without_rounds"] == (sum(c3["calls"].values()) - c3["calls"]["round"]) / c3["c1_candidates"]
    assert per["all"] == sum(c3["calls"].values()) / c3["c1_candidates"] > per["without_rounds"]
    never = [o for o in rs.outcomes if "geometry" not in o.calls]  # a list that never passed: no object, M1 failed
    assert never
    assert not any(o.m1_pass or o.c1_candidate for o in never)
    assert all(o.calls["list"] == 4 for o in never)  # 1 + 3 retries


# --- the run set ---------------------------------------------------------------------------------------------------


def test_a_key_two_files_hold_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    # O187, N4: the same batch file under two names.
    with pytest.raises(FileRefused, match="both hold"):
        load([step_p[0], _copy(step_p[0], tmp_path / "again.jsonl")])


def test_a_pipelines_panel_made_in_two_directories_is_refused(tmp_path: Path, panel: Path) -> None:
    # O187 (2): the runner refuses a second panel run into one directory; the scorer refuses it across two.
    with pytest.raises(FileRefused, match="both hold"):
        load([panel, _copy(panel, tmp_path / "b" / panel.name)])


def test_panel_runs_are_rederived_and_counted_by_pipeline_only(panel: Path) -> None:
    rs = load([panel])
    assert rs.kind == "panel"
    assert {o.batch for o in rs.outcomes} == {None}
    assert len(rs.outcomes) == 30


def test_runs_of_two_steps_or_of_batches_and_the_panel_are_refused(
    tmp_path: Path, step_p: list[Path], panel: Path
) -> None:
    def t1(rows: list[dict[str, Any]]) -> None:
        rows[0]["step"] = "T1"
        for rec in rows[1:]:
            rec["key"]["step"] = "T1"

    for mixed_runs in ([step_p[0], _edited(step_p[1], tmp_path / "t1.jsonl", t1)], [step_p[0], panel]):
        with pytest.raises(FileRefused, match="score one R&D step's batches, or panel runs"):
            load(mixed_runs)


def test_a_final_test_run_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    def final(rows: list[dict[str, Any]]) -> None:
        rows[0]["step"] = "final"
        for rec in rows[1:]:
            rec["key"]["step"] = "final"

    with pytest.raises(FileRefused, match="final test's"):
        load([_edited(step_p[0], tmp_path / "f.jsonl", final)])


def test_a_run_drawn_by_another_instrument_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    def other(rows: list[dict[str, Any]]) -> None:
        rows[0]["provenance"]["instrument_sha256"] = "0" * 64

    with pytest.raises(FileRefused, match="another instrument"):
        load([_edited(step_p[0], tmp_path / "x.jsonl", other)])


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda h: h["provenance"]["draw"].update(batch=2), "isn't the one this tree's instrument makes"),
        (lambda h: h["provenance"]["draw"].pop("batch"), "names no batch"),
        (lambda h: h["provenance"].pop("draw"), "draw isn't a dict"),
        (lambda h: h["provenance"].update(pipeline_name=3), "pipeline_name isn't a str"),
    ],
)
def test_a_run_whose_draw_isnt_this_trees_is_refused(tmp_path: Path, step_p: list[Path], edit: Any, match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        load([_edited(step_p[0], tmp_path / "x.jsonl", lambda rows: edit(rows[0]))])


def test_a_sample_outside_its_draw_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    def outside(rows: list[dict[str, Any]]) -> None:
        rows[1]["prompt"]["stratum"] = "impossible"

    with pytest.raises(FileRefused, match="outside its draw"):
        load([_edited(step_p[0], tmp_path / "x.jsonl", outside)])


def test_a_run_that_stopped_short_is_scored_and_named(tmp_path: Path, step_p: list[Path]) -> None:
    short = _edited(step_p[0], tmp_path / "short.jsonl", lambda rows: rows.pop())
    rs = load([short])
    assert rs.incomplete == {"short.jsonl": 1}
    assert len(rs.outcomes) == 19


@pytest.mark.parametrize("field", ["src_tree", "spike_tree.stage1c", "files"])
def test_a_run_on_a_moved_tree_is_refused_unless_rescored_and_then_named(
    tmp_path: Path, step_p: list[Path], field: str
) -> None:
    def moved(rows: list[dict[str, Any]]) -> None:
        prov = rows[0]["provenance"]
        if field == "src_tree":
            prov["src_tree"] = "elsewhere"
        elif field == "files":
            prov["files"]["spikes/specgen1c/pipelines.yaml"] = "0" * 64
        else:
            prov["spike_tree"]["stage1c"] = "0" * 64

    path = _edited(step_p[0], tmp_path / "m.jsonl", moved)
    with pytest.raises(FileRefused, match="another tree"):
        load([path])
    assert load([path], rescore=True).moved == {"m.jsonl": (field,)}


def test_two_pipelines_under_one_name_are_refused(tmp_path: Path, step_p: list[Path]) -> None:
    renamed = _edited(step_p[1], tmp_path / "r.jsonl", lambda rows: rows[0]["provenance"].update(pipeline_name="p4-b3"))
    with pytest.raises(FileRefused, match="two pipelines are named"):
        load([step_p[0], renamed])


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda p: p.update(pack="0" * 64), "no pack"),
        (lambda p: p.update(engine="sha256/c14n-1:" + "0" * 64), "no engine.yaml entry"),
        (lambda p: p["texts"].update({"feedback.yaml": "0" * 64}), "text files aren't this tree's"),
    ],
)
def test_a_pipeline_this_tree_cant_rebuild_is_refused(
    tmp_path: Path, step_p: list[Path], edit: Any, match: str
) -> None:
    def rebuilt(rows: list[dict[str, Any]]) -> None:
        pipe = rows[0]["pipeline"]
        edit(pipe)
        pipe["digest"] = records.pipeline(**{k: pipe[k] for k in records.PIPELINE_KEYS - {"digest"}})["digest"]
        for rec in rows[1:]:
            rec["key"]["pipeline"] = pipe["digest"]

    with pytest.raises(FileRefused, match=match):
        load([_edited(step_p[0], tmp_path / "x.jsonl", rebuilt)])


def test_a_header_whose_decoding_isnt_this_trees_is_refused(tmp_path: Path, step_p: list[Path]) -> None:
    # The block rebuilt from the header's parts differs from the header's: a sampler this tree doesn't send.
    def hotter(rows: list[dict[str, Any]]) -> None:
        pipe = rows[0]["pipeline"]
        pipe["decoding"]["temperature"] = 1.5
        pipe["digest"] = records.pipeline(**{k: pipe[k] for k in records.PIPELINE_KEYS - {"digest"}})["digest"]
        for rec in rows[1:]:
            rec["key"]["pipeline"] = pipe["digest"]

    with pytest.raises(FileRefused, match="isn't the header's block"):
        load([_edited(step_p[0], tmp_path / "x.jsonl", hotter)])


# --- step P's counts -----------------------------------------------------------------------------------------------


def _call(role: str, *faults: tuple[int, str], fed: str | None = None) -> dict[str, Any]:
    return {"role": role, "faults": [{"step": s, "code": c} for s, c in faults], "fed_back": fed}


def test_c4_counts_a_retry_that_repeats_the_worlds_out_of_range() -> None:
    oor = (4, "out_of_range")
    assert outcomes.oor_repeat([_call("geometry", oor), _call("geometry", oor)])
    assert not outcomes.oor_repeat([_call("geometry", oor), _call("geometry")])
    assert not outcomes.oor_repeat([_call("geometry", (2, "out_of_range")), _call("geometry", (2, "out_of_range"))])
    assert not outcomes.oor_repeat([_call("geometry", oor), _call("round", oor)])


def test_a8_counts_an_overlap_message_over_2000_characters() -> None:
    overlap = (5, "parts_overlap")
    assert outcomes.long_overlap([_call("geometry", overlap, fed="x" * 2001)])
    assert not outcomes.long_overlap([_call("geometry", overlap, fed="x" * 2000)])
    assert not outcomes.long_overlap([_call("geometry", (5, "parts_disconnected"), fed="x" * 2001)])
    assert not outcomes.long_overlap([_call("geometry", overlap)])


# --- labels and the command line -----------------------------------------------------------------------------------


def _label(set_dir: Path, values: dict[str, tuple[str, str | None]], rater: str = "owner") -> None:
    rows = [{"id": i, "value": v, "reason": r} for i, (v, r) in values.items()]
    _write(set_dir / "labels.jsonl", [labels.header(labels.LABELS, "P-b01", rater=rater), *rows])


@pytest.fixture(scope="module")
def drawn(tmp_path_factory: pytest.TempPathFactory, scored_p: runsets.RunSet) -> Path:
    set_dir = tmp_path_factory.mktemp("set")
    scorer.draw(set_dir, scored_p, runsets.dev_meta())
    return set_dir


def test_a_batch_draws_its_c1_candidates_blind_and_scores_their_labels(
    tmp_path: Path, step_p: list[Path], scored_p: runsets.RunSet, drawn: Path
) -> None:
    set_dir = _copy_set(drawn, tmp_path / "set")
    _, key = labels.read_key(set_dir / "key" / "key.jsonl")
    assert set(key.values()) == {o.key for o in scored_p.outcomes if o.c1_candidate}
    ids = sorted(key)
    _label(set_dir, {ids[0]: ("yes", None), ids[1]: ("not_yes", "placement"), ids[2]: ("not_yes", "placement")})
    out = tmp_path / "out.json"
    assert scorer.main(["--runs", *map(str, step_p), "--out", str(out), "--labels", str(set_dir)]) == 0
    got = json.loads(out.read_text())["labels"]
    assert sum(v["yes"] for v in got.values()) == 1
    assert sum(sum(v["not_yes"].values()) for v in got.values()) == 2
    assert sum(v["unlabelled_candidates"] for v in got.values()) == len(ids) - 3
    yes_in = {o.key: o.name for o in scored_p.outcomes}[key[ids[0]]]
    assert got[yes_in]["c1"] == 1 / 20


def _copy_set(src: Path, dst: Path) -> Path:
    shutil.copytree(src, dst)
    return dst


def test_labels_of_another_batch_or_sample_or_twice_are_refused(
    tmp_path: Path, scored_p: runsets.RunSet, drawn: Path
) -> None:
    set_dir = _copy_set(drawn, tmp_path / "set")
    _, key = labels.read_key(set_dir / "key" / "key.jsonl")
    first = key[sorted(key)[0]]
    _label(set_dir, {sorted(key)[0]: ("yes", None)})
    with pytest.raises(FileRefused, match="labelled in two sets"):
        scorer.read_label_sets([set_dir, set_dir], scored_p)
    others = dataclasses.replace(scored_p, outcomes=tuple(o for o in scored_p.outcomes if o.key != first))
    with pytest.raises(FileRefused, match="a sample these runs don't hold"):
        scorer.read_label_sets([set_dir], others)
    batch2 = dataclasses.replace(scored_p, outcomes=tuple(dataclasses.replace(o, batch=2) for o in scored_p.outcomes))
    with pytest.raises(FileRefused, match="isn't one of these runs' batches"):
        scorer.read_label_sets([set_dir], batch2)


def test_a_draw_is_one_batchs_and_never_over_a_drawn_set(scored_p: runsets.RunSet, drawn: Path) -> None:
    meta = runsets.dev_meta()
    with pytest.raises(FileExistsError):
        scorer.draw(drawn, scored_p, meta)
    half = [dataclasses.replace(o, batch=2) if i % 2 else o for i, o in enumerate(scored_p.outcomes)]
    with pytest.raises(FileRefused, match="one R&D batch's"):
        scorer.draw(drawn / "two", dataclasses.replace(scored_p, outcomes=tuple(half)), meta)
    with pytest.raises(FileRefused, match="one R&D batch's"):
        scorer.draw(drawn / "panel", dataclasses.replace(scored_p, kind="panel"), meta)
    none = dataclasses.replace(scored_p, outcomes=tuple(o for o in scored_p.outcomes if not o.c1_candidate))
    with pytest.raises(FileRefused, match="no C1 candidate"):
        scorer.draw(drawn / "none", none, meta)


def test_the_scorer_writes_one_result_and_refuses_without_a_traceback(
    tmp_path: Path, step_p: list[Path], panel: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "o.json"
    assert scorer.main(["--runs", *map(str, step_p), "--out", str(out), "--draw", str(tmp_path / "set")]) == 0
    result = json.loads(out.read_text())
    assert sorted(result["pipelines"]) == ["p4-b3", "p5-b3"]
    assert result["run_set"]["kind"] == "P"
    assert (tmp_path / "set" / "key" / "key.jsonl").is_file()
    assert "drew set P-b01" in capsys.readouterr().err
    assert scorer.main(["--runs", str(panel), "--out", str(out)]) == 0
    assert json.loads(out.read_text())["panel_samples"] == {"p4-b3": 30}
    assert scorer.main(["--runs", str(step_p[0]), str(step_p[0]), "--out", str(out)]) == 2
    assert "scorer: refused:" in capsys.readouterr().err


class _Children:
    """``scorer.check``'s two children, stood in: each argv kept, its output written, its exit code scripted."""

    def __init__(self, codes: list[int], outputs: list[str]) -> None:
        self.codes, self.outputs = codes, outputs
        self.argvs: list[list[str]] = []

    def __call__(self, argv: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
        self.argvs.append(argv)
        Path(argv[argv.index("--out") + 1]).write_text(self.outputs.pop(0))
        return subprocess.CompletedProcess(argv, self.codes.pop(0), "", "the child's refusal")


def test_check_hands_its_children_every_flag_and_compares_their_digests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    argv = ["--runs", "r.jsonl", "--out", "o.json", "--labels", "set", "--rescore-on-this-tree", "--check"]
    same = _Children([0, 0], ["{}", "{}"])
    monkeypatch.setattr(subprocess, "run", same)
    assert scorer.main(argv) == 0
    for child in same.argvs:
        rest = child[child.index("specgen1c.scorer") + 1 :]
        assert str(tmp_path / "r.jsonl") in rest
        assert str(tmp_path / "set") in rest
        assert "--rescore-on-this-tree" in rest
        assert "--check" not in rest
    monkeypatch.setattr(subprocess, "run", _Children([0, 0], ["{}", "{ }"]))
    assert scorer.main(argv) == 1
    assert "FAIL" in capsys.readouterr().out
    monkeypatch.setattr(subprocess, "run", _Children([0, 3], ["{}", "{}"]))
    assert scorer.main(argv) == 2
    assert "PYTHONHASHSEED=2 failed" in capsys.readouterr().out


def test_check_and_draw_are_refused_together(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        scorer.parse_args(["--runs", "r", "--out", "o", "--check", "--draw", "d"])
