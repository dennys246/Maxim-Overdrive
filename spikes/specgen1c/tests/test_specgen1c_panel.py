"""Step 5's evolution panel page (plan step 5; brief §7) and the record that closes a step's labels (O189): only
closed steps' arms reach the panel, in stage order, and a closed step takes no more batches."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest
from _runs1c import STAGE1B_PROVENANCE, entry, load, make_run, tree
from specgen1b import labelpage as page_1b
from specgen1b import provenance as provenance_1b
from specgen1b.strict import FileRefused
from specgen1c import closed, draws, panelpage, runset, runsets


@pytest.fixture(autouse=True)
def _fixed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    monkeypatch.setattr(runsets, "current_tree", tree)


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> list[Path]:
    """Two panel runs: ``p5-b3`` at P and ``aa-t1``, a T1 pipeline, at T1. Names sort against stage order."""
    out, mp = tmp_path_factory.mktemp("panel"), pytest.MonkeyPatch()
    mp.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    try:
        return [make_run(out, entry("p5-b3"), "P", None), make_run(out, T1_PIPE, "T1", None)]
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def rs(runs: list[Path]) -> runsets.RunSet:
    return load(runs)


T1_PIPE = entry("aa-t1", t2=True, step="T1")
BOTH = closed.Closed({"P": ("P-b01",), "T1": ("T1-b01", "T1-b02")})


# --- the closed record -----------------------------------------------------------------------------------------------


def test_the_trees_record_reads_and_is_as_its_writer_writes_it() -> None:
    # Not that it is empty: the owner's own `scorer --close` commit must pass the gate (review 5p, Exec SF1).
    shipped = Path(closed.__file__).parent / "state" / "closed.yaml"
    assert shipped.read_text(encoding="utf-8") == closed.text(closed.read_closed(shipped))


def test_closing_a_step_moves_no_runs_provenance(tmp_path: Path) -> None:
    # Review 5p, Wire SF-1: the record is state, outside the spike tree's digest, or a close would drift every run.
    from specgen1b.provenance import spike_tree  # noqa: PLC0415 - one test's

    here = Path(closed.__file__).parent
    copy = tmp_path / "specgen1c"
    for f in [*here.glob("*.py"), *here.glob("*.yaml"), *(here / "packs").glob("*.yaml")]:
        (copy / f.relative_to(here)).parent.mkdir(parents=True, exist_ok=True)
        (copy / f.relative_to(here)).write_bytes(f.read_bytes())
    record = copy / closed.CLOSED_IN_TREE
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(closed.text(closed.Closed({})), encoding="utf-8")
    before = spike_tree(copy)
    record.write_text(closed.text(BOTH), encoding="utf-8")
    assert spike_tree(copy) == before
    (copy / "panel.yaml").write_text("changed", encoding="utf-8")
    assert spike_tree(copy) != before  # the digest still sees the instrument


def test_a_missing_record_is_refused_not_a_traceback(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="is missing: the closed record is committed"):
        closed.read_closed(tmp_path / "nowhere.yaml")


def test_a_closed_steps_other_batches_are_never_labelled_or_scored() -> None:
    closed.check_sets(["P-b02"])
    closed.write_closed(closed.close(closed.Closed({}), "P", ["P-b01"]))
    closed.check_sets(["P-b01", "T1-b01"])
    with pytest.raises(FileRefused, match=r"set P-b02: step P closed on \['P-b01'\]"):
        closed.check_sets(["P-b01", "P-b02"])


def test_steps_close_in_stage_order_each_once_and_the_record_round_trips(tmp_path: Path) -> None:
    c = closed.close(closed.Closed({}), "P", ["P-b02", "P-b01"])
    assert c.steps == {"P": ("P-b01", "P-b02")}
    assert c.is_closed("P")
    assert not c.is_closed("T1")
    with pytest.raises(FileRefused, match="closed already"):
        closed.close(c, "P", ["P-b01"])
    with pytest.raises(FileRefused, match="the next to close is T1, not T2"):
        closed.close(c, "T2", ["T2-b01"])
    with pytest.raises(FileRefused, match="isn't a batch of step T1"):
        closed.close(c, "T1", ["P-b01"])
    closed.write_closed(c)
    assert closed.read_closed() == c
    assert not closed.CLOSED.with_suffix(".yaml.tmp").exists()
    every = closed.Closed({s: (f"{s}-b01",) for s in draws.R_AND_D})
    with pytest.raises(FileRefused, match="the next to close is None"):
        closed.close(every, "P2", ["P-b01"])


@pytest.mark.parametrize(
    ("body", "match"),
    [
        ("format: other\nversion: 1\nsteps: {}\n", "isn't 'specgen1c-closed'"),
        ("format: specgen1c-closed\nversion: 2\nsteps: {}\n", "version"),
        ("format: specgen1c-closed\nversion: 1\nsteps: {}\nnote: x\n", "note"),
        ("format: specgen1c-closed\nversion: 1\nsteps: [P]\n", "a mapping of each closed step"),
        ("format: specgen1c-closed\nversion: 1\nsteps:\n  T1: [T1-b01]\n", "steps close in stage order"),
        ("format: specgen1c-closed\nversion: 1\nsteps:\n  P: []\n", "a list of label set names"),
        ("format: specgen1c-closed\nversion: 1\nsteps:\n  P: [T1-b01]\n", "isn't a batch of step P"),
        ("format: specgen1c-closed\nversion: 1\nsteps:\n  P: [P-b02, P-b01]\n", "distinct, in batch order"),
        ("format: specgen1c-closed\nversion: 1\nsteps:\n  P: [P-b01, P-b01]\n", "distinct, in batch order"),
    ],
)
def test_a_record_outside_its_format_is_refused(tmp_path: Path, body: str, match: str) -> None:
    (tmp_path / "c.yaml").write_text(body, encoding="utf-8")
    with pytest.raises(FileRefused, match=match):
        closed.read_closed(tmp_path / "c.yaml")


def test_a_closed_step_is_refused_more_batches() -> None:
    closed.check_open("P")
    closed.write_closed(closed.close(closed.Closed({}), "P", ["P-b01"]))
    with pytest.raises(FileRefused, match="step P's labels closed"):
        closed.check_open("P")
    closed.check_open("T1")


# --- the panel's columns and rows ------------------------------------------------------------------------------------


@pytest.mark.slow
def test_only_closed_steps_arms_show_and_in_stage_order_not_name_order(rs: runsets.RunSet) -> None:
    with pytest.raises(FileRefused, match=r"^p5-b3 \(step P\), aa-t1 \(step T1\): the labels"):
        panelpage.columns(rs, closed.Closed({}))
    with pytest.raises(FileRefused, match=r"^aa-t1 \(step T1\): the labels"):
        panelpage.columns(rs, closed.Closed({"P": ("P-b01",)}))
    assert panelpage.columns(rs, BOTH) == [("P", "p5-b3"), ("T1", "aa-t1")]


@pytest.mark.slow
def test_a_run_file_at_another_step_than_its_pipelines_is_refused(tmp_path: Path) -> None:
    # O189 (3), at the reader: a run file written past the runner (a hand edit, another tool) is held all the same.
    shown_late = make_run(tmp_path / "a", entry("p5-b3"), "T1", None)
    with pytest.raises(FileRefused, match="its pipeline enters at step P, so its panel run shows there"):
        load([shown_late])
    early = make_run(tmp_path / "b", T1_PIPE, "P", 1)
    with pytest.raises(FileRefused, match="its pipeline enters at step T1, after this batch's step P"):
        load([early])


@pytest.mark.slow
def test_batch_runs_and_runs_that_stopped_short_never_reach_the_panel(rs: runsets.RunSet) -> None:
    with pytest.raises(FileRefused, match="the panel page reads panel runs"):
        panelpage.columns(dataclasses.replace(rs, kind="P"), BOTH)
    with pytest.raises(FileRefused, match="stopped short"):
        panelpage.columns(dataclasses.replace(rs, incomplete={"panel-p5-b3.jsonl": 3}), BOTH)


def _rows() -> Any:
    return runset.draw(draws.R_AND_D[0], None, panel=True).rows


@pytest.mark.slow
def test_every_row_holds_each_column_and_a_sample_with_no_object_says_so(rs: runsets.RunSet) -> None:
    cols = panelpage.columns(rs, BOTH)
    items, rows = panelpage.page_data(rs, cols, _rows())
    assert len(rows) == len(_rows()) == len(draws.load_panel()) * 3
    by = {(o.name, o.key.prompt_id, o.key.seed): o for o in rs.outcomes}
    for r, ((row, seed), got) in enumerate(zip(_rows(), rows, strict=True)):
        assert [(c["step"], c["name"]) for c in got["cols"]] == cols
        for c in got["cols"]:
            o = by[(c["name"], row["id"], seed)]
            if o.spec is None:
                assert c["item"] == -1
            else:
                it = items[c["item"]]
                assert (it["row"], it["prompt"], it["id"]) == (
                    r,
                    row["text"],
                    f"{row['id']} s{seed} · {c['step']} {c['name']}",
                )
    none = sum(o.spec is None for o in rs.outcomes)
    assert len(items) == len(rs.outcomes) - none
    gone = dataclasses.replace(rs, outcomes=tuple(dataclasses.replace(o, spec=None) for o in rs.outcomes))
    _, rows = panelpage.page_data(gone, cols, _rows())
    assert {c["item"] for row in rows for c in row["cols"]} == {-1}


# --- the page ---------------------------------------------------------------------------------------------------------


def _const(page: str, name: str) -> Any:
    start = page.index(f"const {name} = ") + len(f"const {name} = ")
    return json.loads(page[start : page.index(";\n", start)])


def test_every_substitution_matches_stage_1s_page_once() -> None:
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, as the page reads it
    for old, _ in panelpage.substitutions(page):
        assert page.count(old) == 1, old[:60]


@pytest.mark.slow
def test_the_page_holds_the_rows_and_no_labelling(rs: runsets.RunSet) -> None:
    page = panelpage.build(rs, BOTH)
    items, rows = panelpage.page_data(rs, panelpage.columns(rs, BOTH), _rows())
    assert _const(page, "ITEMS") == items
    assert _const(page, "ROWS") == rows
    assert 'id="strip"' in page
    assert "function drawStrip" in page
    assert "drawStrip(it.row)" in page
    script = page[page.index("const ITEMS = ") :]
    assert 'setLabel("yes")' not in script
    assert '"specgen1c-panel"' in script
    assert "__ITEMS__" not in page
    assert "__ROWS__" not in page  # __THREE__ is three.js's own global, so not checked
    # The strip's promises, pinned as text: the page's script runs in no gate (S6; review 5p, Exec SF4, Client S1, S3).
    strip = script[script.index("function primR") : script.index("function drawStrip")]
    assert "b.getBoundingSphere(s); return Math.max(s.radius, 0.02)" in strip  # loadItem's radius, from the parts
    draw = script[script.index("function drawStrip") :]
    assert "radius = rowR; helpers.visible = false;" in draw  # one scale per row, no rulers
    assert "xray = false;" in draw  # always the caster
    assert "xray = xr; loadItem(back);" in draw  # the viewer as it was


@pytest.mark.slow
def test_a_row_with_no_object_is_named_not_lost(rs: runsets.RunSet) -> None:
    # Review 5p, Client S2: a row of -1s has no item to go to, so the page names it.
    gone = dataclasses.replace(
        rs, outcomes=tuple(dataclasses.replace(o, spec=None) if o.key.prompt_id == "f16" else o for o in rs.outcomes)
    )
    _, rows = panelpage.page_data(gone, panelpage.columns(gone, BOTH), _rows())
    empty = [r["label"] for r in rows if all(c["item"] < 0 for c in r["cols"])]
    assert {"f16 at seed 0", "f16 at seed 1", "f16 at seed 2"} <= set(empty)  # the fake model fails g19 too
    assert all(r["label"] not in empty for r in rows if any(c["item"] >= 0 for c in r["cols"]))
    page = panelpage.build(gone, BOTH)
    assert 'id="empty"' in page
    assert "row.cols.every(c => c.item < 0)" in page


@pytest.mark.slow
def test_a_prompt_naming_a_hole_or_closing_the_script_stays_text(
    rs: runsets.RunSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    items, rows = panelpage.page_data(rs, panelpage.columns(rs, BOTH), _rows())
    items[0]["prompt"] = "a __ROWS__ and __THREE__ </script><script>alert(1)</script> <!-- <script>"
    monkeypatch.setattr(panelpage, "page_data", lambda *_: (items, rows))
    page = panelpage.build(rs, BOTH)
    assert _const(page, "ITEMS")[0]["prompt"] == items[0]["prompt"]
    assert "</script><script>alert" not in page
    assert page.count("<!--") == page_1b._stage1_page().count("<!--")  # noqa: SLF001 - no comment opened by data


@pytest.mark.slow
def test_a_change_to_stage_1s_page_or_nothing_to_show_refuses_the_build(
    rs: runsets.RunSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    gone = dataclasses.replace(rs, outcomes=tuple(dataclasses.replace(o, spec=None) for o in rs.outcomes))
    with pytest.raises(FileRefused, match="no panel sample here has an object"):
        panelpage.build(gone, BOTH)
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, as the page reads it
    monkeypatch.setattr(page_1b, "_stage1_page", lambda: page.replace("<title>Spec Labelling 3D</title>", ""))
    with pytest.raises(FileRefused, match="0 copies of '<title>Spec Labelling 3D</title>'"):
        panelpage.build(rs, BOTH)
    monkeypatch.setattr(page_1b, "_stage1_page", lambda: page.replace("    <h2>Saving</h2>", ""))
    with pytest.raises(FileRefused, match="lacks an anchor the panel replaces"):
        panelpage.build(rs, BOTH)
    monkeypatch.setattr(page_1b, "_stage1_page", lambda: page + "__ROWS__")
    with pytest.raises(FileRefused, match="2 copies of __ROWS__"):
        panelpage.build(rs, BOTH)


@pytest.mark.slow
def test_the_page_tool_writes_the_page_and_refuses_without_a_traceback(
    tmp_path: Path, runs: list[Path], capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "panel.html"
    argv = ["--runs", *map(str, runs), "--out", str(out)]
    assert panelpage.main(argv) == 2
    assert not out.exists()
    assert "haven't closed" in capsys.readouterr().err
    closed.write_closed(BOTH)
    assert panelpage.main(argv) == 0
    assert _const(out.read_text(encoding="utf-8"), "ROWS")[0]["cols"][0]["name"] == "p5-b3"
    assert panelpage.main(["--runs", str(tmp_path / "nowhere.jsonl"), "--out", str(out)]) == 2
    assert "isn't a run file" in capsys.readouterr().err
    assert panelpage.main(["--runs", *map(str, runs), "--out", str(tmp_path / "no" / "dir.html")]) == 2
    assert "a local file" in capsys.readouterr().err
