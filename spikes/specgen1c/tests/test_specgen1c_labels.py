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
from specgen1c import closed, labelpage, labels
from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey
from test_specgen1c_alone import GOOD

PIPES = ("sha256/c14n-1:" + "1" * 64, "sha256/c14n-1:" + "2" * 64)
SPEC = checked(GOOD, ARMS["B3"]).spec  # a stool stage 1b's check converted: the page's shapes come from it


def _outcome(pipe: str, prompt_id: str, seed: int = 0) -> Outcome:
    return Outcome(
        key=SampleKey("P", pipe, "f" * 64, prompt_id, seed), name="p", batch=1, m1_pass=True,
        m2_flags=(), step5_faults=0, calls={"geometry": 1}, budget_refusals=0, scored_disagrees=False,
        verdicts_disagree=False, tokens=0, wall_s=0.0, oor_repeat=False, long_overlap=False, spec=SPEC,
    )  # fmt: skip


DRAWN = [_outcome(p, f"f{n:02d}") for p in PIPES for n in range(1, 6)]
TEXTS = {f"f{n:02d}": f"prompt {n}" for n in range(1, 6)}


@pytest.fixture
def drawn(tmp_path: Path) -> Path:
    labels.write_set(tmp_path / "set", "P-b01", DRAWN, TEXTS)
    return tmp_path / "set"


def _draw(set_dir: Path) -> str:
    return labels.read_key(set_dir / "key" / "key.jsonl").draw


def _rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in path.read_text().splitlines()]


def _labels(set_dir: Path, rows: list[dict[str, Any]], **head: Any) -> Path:
    h = {**labels.header(labels.LABELS, "P-b01", _draw(set_dir), rater="owner"), **head}
    path = set_dir / "labels.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in [h, *rows]))
    return path


def test_labels_round_trip_through_their_key(drawn: Path) -> None:
    key = labels.read_key(drawn / "key" / "key.jsonl").samples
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


def test_a_set_is_never_drawn_over_never_empty_and_never_half_written(
    drawn: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(FileExistsError):
        labels.write_set(drawn, "P-b01", DRAWN, TEXTS)
    (tmp_path / "made").mkdir()
    with pytest.raises(FileExistsError):  # an empty directory too: a set appears whole or not at all
        labels.write_set(tmp_path / "made", "P-b01", DRAWN, TEXTS)
    with pytest.raises(FileRefused, match="no C1 candidate"):
        labels.write_set(tmp_path / "empty", "P-b01", [], TEXTS)
    assert not (tmp_path / "empty").exists()

    def fail(*_: Any) -> list[dict[str, Any]]:
        raise OSError("the disk filled")

    monkeypatch.setattr(labels, "page_prims", fail)  # the last file fails: nothing of the set is left
    with pytest.raises(OSError, match="disk filled"):
        labels.write_set(tmp_path / "half", "P-b01", DRAWN, TEXTS)
    assert not (tmp_path / "half").exists()
    assert sorted(x.name for x in tmp_path.iterdir()) == ["made", "set"]


def test_labels_of_another_draw_of_their_set_are_refused(drawn: Path, tmp_path: Path) -> None:
    # Review 5b, S5: a set drawn again under its name (another tree's candidates) is another draw; labels made on the
    # first never join the second's samples, though the ids and the set's name are the same.
    labels.write_set(tmp_path / "again", "P-b01", DRAWN[:-1], TEXTS)
    assert _draw(tmp_path / "again") != _draw(drawn)
    rows = [{"id": "r001", "value": "yes", "reason": None}]
    with pytest.raises(FileRefused, match="another draw"):
        labels.read_labels(tmp_path / "again" / "key" / "key.jsonl", _labels(drawn, rows))


def _key_rows(drawn: Path) -> list[dict[str, Any]]:
    return _rows(drawn / "key" / "key.jsonl")


def _with_digest(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # The header's draw made right again for edited rows, so the check under test is the one that refuses.
    rows[0]["draw"] = labels._key_digest(rows[1:])  # noqa: SLF001 - the digest the writer makes
    return rows


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        # Two ids swapped (the two arms of one prompt, say): the order isn't the blind one, so a yes can't move.
        (lambda r: _with_digest([r[0], {**r[2], "id": "r001"}, {**r[1], "id": "r002"}, *r[3:]]), "blind order"),
        (lambda r: _with_digest([r[0], *r[2:]]), "blind order"),  # an id missing: r001 no longer leads
        (lambda r: [{**r[0], "draw": "sha256:" + "0" * 64}, *r[1:]], "isn't the digest of its rows"),
        (lambda r: _with_digest([r[0], {**r[1], "step": "T1"}, *r[2:]]), "a sample of step 'T1' in set P-b01"),
    ],
)
def test_a_key_not_as_its_draw_wrote_it_is_refused(drawn: Path, edit: Any, match: str) -> None:
    path = drawn / "key" / "key.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in edit(_key_rows(drawn))))
    with pytest.raises(FileRefused, match=match):
        labels.read_key(path)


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
        ({"draw": 3}, "its draw sha256:<64 hex digits>"),
        ({"draw": 'sha256:a"+alert(1)+"' + "0" * 51}, "its draw sha256:<64 hex digits>"),
        ({"format": "specgen1b-labels"}, "not a specgen1c-labels"),
        ({"extra": 1}, "header"),
    ],
)
def test_a_labels_header_outside_the_format_is_refused(drawn: Path, head: dict[str, Any], match: str) -> None:
    with pytest.raises(FileRefused, match=match):
        labels.read_labels(drawn / "key" / "key.jsonl", _labels(drawn, [], **head))


def test_a_key_outside_its_format_is_refused(tmp_path: Path) -> None:
    head = labels.header(labels.KEY, "P-b01", "sha256:" + "0" * 64)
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
    assert [labels.set_batch(n) for n in ("P-b01", "T4-b10", "final")] == [("P", 1), ("T4", 10), None]
    for n in ("P-b00", "P-b11", "T5-b01", "panel", "k04", "P-b1"):
        with pytest.raises(FileRefused, match="neither"):
            labels.set_batch(n)


# --- the page --------------------------------------------------------------------------------------------------------


def test_the_page_offers_yes_and_each_reason_and_saves_the_versioned_header(drawn: Path) -> None:
    html = labelpage.build(drawn / "items.jsonl")
    assert '<button data-l="yes">' in html
    for r in labels.REASONS:
        assert f'<button data-l="{r}">not yes: {labelpage.REASON_TEXT[r]}</button>' in html
    assert '<button data-l="partly"' not in html
    assert '"format": "specgen1c-labels"' in html
    assert '"rater": "owner"' in html
    assert f'const KEY = "specgen1c-labels-P-b01-{_draw(drawn).removeprefix("sha256:")[:16]}"' in html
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


def test_a_crafted_draw_never_reaches_the_pages_script(drawn: Path) -> None:
    # Review 5b, D1-S1: the draw is pasted into the page's script; a header whose draw isn't a digest is refused.
    rows = _rows(drawn / "items.jsonl")
    rows[0]["draw"] = 'sha256:a"+alert(1)+"x</script>'
    (drawn / "items.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(FileRefused, match="64 hex digits"):
        labelpage.build(drawn / "items.jsonl")


def test_the_pages_resume_keeps_its_guards(drawn: Path) -> None:
    # Review 5b, S6 (its static half; running the script needs node, which the gate lacks): each guard the resume and
    # the save rely on is in the built page.
    html = labelpage.build(drawn / "items.jsonl")
    assert labelpage.LINE in html  # the line writer, and in it the save's escapes (S1)
    assert r'.replace(/[\u0085\u2028\u2029]/g, c => "\\u" + c.charCodeAt(0)' in html
    assert 'new TextDecoder("utf-8", { fatal: true, ignoreBOM: true })' in html  # strict decoding (D1-N1)
    assert "if (lines[0] !== line(HEADER))" in html  # the header exactly (S2, S3)
    assert "if (line(own) !== lines[n])" in html  # each row the save's line (S2)
    assert "const lines = [line(HEADER)" in html  # the save writes its header through line
    assert "return line(row);" in html  # and each row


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


def test_a_closed_steps_set_gets_no_page(drawn: Path, tmp_path: Path) -> None:
    # O189: once P closes, none of its sets is labelled: the panel may have been seen (review 5p, delta D1).
    seal = closed.Seal("sha256:" + "0" * 64, "sha256:" + "0" * 64)
    closed.write_closed(closed.close(closed.Closed({}), "P", ["sha256/c14n-1:" + "a" * 64], {"P-b02": seal}))
    with pytest.raises(FileRefused, match="set P-b01: step P's labels closed"):
        labelpage.build(drawn / "items.jsonl")


def test_every_substitution_replaces_exactly_one_line_of_stage_1s_page() -> None:
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, as the page reads it
    for old, _ in labelpage.substitutions("P-b01", "sha256:" + "0" * 64):
        assert page.count(old) == 1, old[:60]
    rebuilt = page
    for old, new in labelpage.substitutions("P-b01", "sha256:" + "0" * 64):
        rebuilt = rebuilt.replace(old, new)
    script = rebuilt[rebuilt.index("const ITEMS = ") :]  # stage 1's dead CSS for partly may stay; its script may not
    assert not re.search(r'"partly"|\bn\.partly\b|setLabel\("no"\)|label: labels', script)


def test_page_shapes_are_stage_1bs_form() -> None:
    o = dataclasses.replace(DRAWN[0])
    assert labels.page_prims(o)[0]["t"] == "box"
