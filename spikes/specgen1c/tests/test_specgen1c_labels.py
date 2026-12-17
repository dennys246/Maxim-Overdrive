"""Stage 1c's labels (brief §7, §9; plan step 5's exit test: labels round-trip, and a label set shows no arm) and its
labelling page. No test calls a model; the outcomes are built by hand."""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path
from typing import Any

import pytest
from _support1c import checked
from specgen1b import labelpage as page_1b
from specgen1b.arms import ARMS
from specgen1b.strict import FileRefused
from specgen1c import labelpage, labels
from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey
from test_specgen1c_alone import GOOD

PIPES = ("sha256/c14n-1:" + "1" * 64, "sha256/c14n-1:" + "2" * 64)
SPEC = checked(GOOD, ARMS["B3"]).spec  # a stool stage 1b's check converted: the page's shapes come from it


def _outcome(pipe: str, prompt_id: str, seed: int = 0) -> Outcome:
    return Outcome(
        key=SampleKey("P", pipe, "f" * 64, prompt_id, seed), name="p", batch=1, stratum="furniture", m1_pass=True,
        m2_flags=(), step5_faults=0, list_faults=0, calls={"geometry": 1}, budget_refusals=0, scored_disagrees=False,
        verdicts_disagree=False, tokens=0, wall_s=0.0, oor_repeat=False, long_overlap=False, spec=SPEC,
    )  # fmt: skip


DRAWN = [_outcome(p, f"f{n:02d}") for p in PIPES for n in range(1, 6)]
TEXTS = {f"f{n:02d}": f"prompt {n}" for n in range(1, 6)}


@pytest.fixture
def drawn(tmp_path: Path) -> Path:
    labels.write_set(tmp_path, "P-b01", DRAWN, TEXTS)
    return tmp_path


def _rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text().splitlines()]


def _labels(set_dir: Path, rows: list[dict[str, Any]], **head: Any) -> Path:
    h = {**labels.header(labels.LABELS, "P-b01", rater="owner"), **head}
    path = set_dir / "labels.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in [h, *rows]))
    return path


def test_labels_round_trip_through_their_key(drawn: Path) -> None:
    _, key = labels.read_key(drawn / "key" / "key.jsonl")
    assert sorted(key.values()) == sorted(o.key for o in DRAWN)
    rows: list[dict[str, Any]] = [
        {"id": "r001", "value": "yes", "reason": None},
        {"id": "r002", "value": "not_yes", "reason": "world_type", "note": "a table"},
    ]
    rater, got = labels.read_labels(drawn / "key" / "key.jsonl", _labels(drawn, rows))
    assert rater == "owner"
    assert got == {
        "r001": labels.Label("P-b01", key["r001"], "yes", None),
        "r002": labels.Label("P-b01", key["r002"], "not_yes", "world_type"),
    }


def test_a_label_set_shows_no_arm(drawn: Path) -> None:
    # Brief §7: blind to arm. The sheet and the page's items hold ids, prompts and shapes; no pipeline, seed or step.
    for name in ("sheet.jsonl", "items.jsonl"):
        text = (drawn / name).read_text()
        assert not any(p in text for p in PIPES), name
        assert {k for row in _rows(drawn / name)[1:] for k in row} <= {"id", "prompt", "prims"}, name
    order = [_rows(drawn / "key" / "key.jsonl")[i]["pipeline"] for i in range(1, 11)]
    assert order != sorted(order), "the blind order interleaves the arms"


def test_the_blind_order_doesnt_depend_on_the_order_runs_were_read(tmp_path: Path) -> None:
    labels.write_set(tmp_path / "a", "P-b01", DRAWN, TEXTS)
    labels.write_set(tmp_path / "b", "P-b01", list(reversed(DRAWN)), TEXTS)
    for name in ("sheet.jsonl", "items.jsonl", "key/key.jsonl"):
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()


def test_a_set_is_never_drawn_over_and_never_empty(drawn: Path, tmp_path: Path) -> None:
    with pytest.raises(FileExistsError):
        labels.write_set(drawn, "P-b01", DRAWN, TEXTS)
    with pytest.raises(FileRefused, match="no C1 candidate"):
        labels.write_set(tmp_path / "empty", "P-b01", [], TEXTS)


@pytest.mark.parametrize(
    ("row", "match"),
    [
        ({"id": "r001", "value": "partly", "reason": None}, "value 'partly'"),
        ({"id": "r001", "value": "yes", "reason": "other"}, "a yes has no reason"),
        ({"id": "r001", "value": "not_yes", "reason": None}, "one main reason"),
        ({"id": "r001", "value": "not_yes", "reason": "ugly"}, "one main reason"),
        ({"id": "r001", "value": "yes", "reason": None, "note": 3}, "a note is text"),
        ({"id": "r001", "value": "yes"}, "reason"),
        ({"id": "r999", "value": "yes", "reason": None}, "no such id"),
        ({"id": 1, "value": "yes", "reason": None}, "no such id"),
    ],
)
def test_a_label_outside_the_format_is_refused(drawn: Path, row: dict[str, Any], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(drawn / "key" / "key.jsonl", _labels(drawn, [row]))


def test_an_id_labelled_twice_is_refused(drawn: Path) -> None:
    row = {"id": "r001", "value": "yes", "reason": None}
    with pytest.raises(FileRefused, match="labelled twice"):
        labels.read_labels(drawn / "key" / "key.jsonl", _labels(drawn, [row, row]))


@pytest.mark.parametrize(
    ("head", "match"),
    [
        ({"rater": "model"}, "rater 'model'"),
        ({"label_set": "P-b02"}, "its key is set"),
        ({"label_set": "k04"}, "neither"),
        ({"version": 2}, "version 2"),
        ({"format": "specgen1b-labels"}, "not a specgen1c-labels"),
        ({"extra": 1}, "header"),
    ],
)
def test_a_labels_header_outside_the_format_is_refused(drawn: Path, head: dict[str, Any], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(drawn / "key" / "key.jsonl", _labels(drawn, [], **head))


def test_a_key_outside_its_format_is_refused(tmp_path: Path) -> None:
    head = labels.header(labels.KEY, "P-b01")
    good = {"id": "r001", "step": "P", "pipeline": PIPES[0], "prompt_set": "f" * 64, "prompt_id": "f01", "seed": 0}
    for rows, match in (
        ([head, good, good], "appears twice"),
        ([head, {**good, "seed": "0"}], "whole-number seed"),
        ([head, {**good, "arm": "B3"}], "r001"),
        ([], "empty"),
    ):
        path = tmp_path / "key.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        with pytest.raises(FileRefused, match=match):
            labels.read_key(path)


def test_set_names_are_a_steps_batch_or_the_final_test() -> None:
    assert labels.set_name("T3", 10) == "T3-b10"
    assert all(labels.SET_NAME.fullmatch(n) for n in ("P-b01", "T4-b10", "final"))
    assert not any(labels.SET_NAME.fullmatch(n) for n in ("P-b00", "P-b11", "T5-b01", "panel", "k04"))


# --- the page --------------------------------------------------------------------------------------------------------


def test_the_page_offers_yes_and_each_reason_and_saves_the_versioned_header(drawn: Path) -> None:
    html = labelpage.build(drawn / "items.jsonl")
    assert '<button data-l="yes">' in html
    for r in labels.REASONS:
        assert f'<button data-l="{r}">not yes: {labelpage.REASON_TEXT[r]}</button>' in html
    assert '<button data-l="partly"' not in html
    assert '"format": "specgen1c-labels"' in html
    assert '"rater": "owner"' in html
    assert 'const KEY = "specgen1c-labels-P-b01"' in html
    assert "<title>Spec Labelling 3D, stage 1c, P-b01</title>" in html
    assert not any(p in html for p in PIPES), "the page reads the items, never the key"


def test_a_change_to_stage_1s_page_refuses_the_build(drawn: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, as the page reads it
    monkeypatch.setattr(page_1b, "_stage1_page", lambda: page.replace("<kbd>P</kbd> partly", "partly"))
    with pytest.raises(FileRefused, match="0 copies"):
        labelpage.build(drawn / "items.jsonl")


def test_the_pages_reasons_are_the_labels_reasons(drawn: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(labelpage, "REASON_TEXT", {**labelpage.REASON_TEXT, "colour": "colour"})
    with pytest.raises(FileRefused, match="reason texts"):
        labelpage.build(drawn / "items.jsonl")


@pytest.mark.parametrize(
    "edit",
    [
        lambda rows: rows.__setitem__(slice(1, None), []),
        lambda rows: rows.append(dict(rows[1])),
        lambda rows: rows[1].update(arm="B3"),
        lambda rows: rows[1].update(prims=[]),
        lambda rows: rows[0].update(format="specgen1b-items"),
    ],
)
def test_items_outside_their_format_are_refused(drawn: Path, edit: Any) -> None:
    rows = _rows(drawn / "items.jsonl")
    edit(rows)
    (drawn / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(FileRefused):
        labelpage.build(drawn / "items.jsonl")


def test_the_page_tool_writes_the_page_and_refuses_without_a_traceback(
    drawn: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "page.html"
    assert labelpage.main([str(drawn), str(out)]) == 0
    assert out.read_text().startswith("<!DOCTYPE html>") or "<html" in out.read_text()[:200]
    assert labelpage.main([str(tmp_path / "nowhere"), str(out)]) == 2
    assert labelpage.main([]) == 2
    assert "refused" in capsys.readouterr().err


def test_every_substitution_replaces_exactly_one_line_of_stage_1s_page() -> None:
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, as the page reads it
    for old, _ in labelpage.substitutions("P-b01"):
        assert page.count(old) == 1, old[:60]
    rebuilt = page
    for old, new in labelpage.substitutions("P-b01"):
        rebuilt = rebuilt.replace(old, new)
    script = rebuilt[rebuilt.index("const ITEMS = ") :]  # stage 1's dead CSS for partly may stay; its script may not
    assert not re.search(r'"partly"|\bn\.partly\b|setLabel\("no"\)|label: labels', script)


def test_page_shapes_are_stage_1bs_form() -> None:
    o = dataclasses.replace(DRAWN[0])
    assert labels.page_prims(o)[0]["t"] == "box"
