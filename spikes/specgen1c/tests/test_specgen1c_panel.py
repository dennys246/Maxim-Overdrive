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
    """Two panel runs: ``p5-b3`` shown at P, ``p4-b3`` at T1. Names sort against stage order, so order is tested."""
    out, mp = tmp_path_factory.mktemp("panel"), pytest.MonkeyPatch()
    mp.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    try:
        return [make_run(out, entry("p5-b3"), "P", None), make_run(out, entry("p4-b3"), "T1", None)]
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def rs(runs: list[Path]) -> runsets.RunSet:
    return load(runs)


BOTH = closed.Closed({"P": ("P-b01",), "T1": ("T1-b01", "T1-b02")})


# --- the closed record -----------------------------------------------------------------------------------------------


def test_the_trees_record_closes_nothing_yet_and_is_as_its_writer_writes_it() -> None:
    shipped = Path(closed.__file__).with_name("closed.yaml")
    assert closed.read_closed(shipped) == closed.Closed({})
    assert shipped.read_text(encoding="utf-8") == closed.text(closed.Closed({}))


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


def test_only_closed_steps_arms_show_and_in_stage_order_not_name_order(rs: runsets.RunSet) -> None:
    with pytest.raises(FileRefused, match=r"^p5-b3 \(step P\), p4-b3 \(step T1\): the labels"):
        panelpage.columns(rs, closed.Closed({}))
    with pytest.raises(FileRefused, match=r"^p4-b3 \(step T1\): the labels"):
        panelpage.columns(rs, closed.Closed({"P": ("P-b01",)}))
    assert panelpage.columns(rs, BOTH) == [("P", "p5-b3"), ("T1", "p4-b3")]


def test_batch_runs_and_runs_that_stopped_short_never_reach_the_panel(rs: runsets.RunSet) -> None:
    with pytest.raises(FileRefused, match="the panel page reads panel runs"):
        panelpage.columns(dataclasses.replace(rs, kind="P"), BOTH)
    with pytest.raises(FileRefused, match="stopped short"):
        panelpage.columns(dataclasses.replace(rs, incomplete={"panel-p5-b3.jsonl": 3}), BOTH)


def _rows() -> Any:
    return runset.draw(draws.R_AND_D[0], None, panel=True).rows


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


def test_a_prompt_naming_a_hole_or_closing_the_script_stays_text(
    rs: runsets.RunSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    items, rows = panelpage.page_data(rs, panelpage.columns(rs, BOTH), _rows())
    items[0]["prompt"] = "a __ROWS__ and __THREE__ </script><script>alert(1)</script>"
    monkeypatch.setattr(panelpage, "page_data", lambda *_: (items, rows))
    page = panelpage.build(rs, BOTH)
    assert _const(page, "ITEMS")[0]["prompt"] == items[0]["prompt"]
    assert "</script><script>alert" not in page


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
    monkeypatch.setattr(page_1b, "_stage1_page", lambda: page + "__ROWS__")
    with pytest.raises(FileRefused, match="2 copies of __ROWS__"):
        panelpage.build(rs, BOTH)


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
