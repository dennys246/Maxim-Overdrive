"""Stage 1b's labelling page: stage 1's page plus the `failures` boxes and the versioned file (checklist W11).

The page's JavaScript runs only in a browser, which the gate doesn't have; it was run once in headless Chrome at the
build (label, tick two themes, save) and its file read back by ``labels.read_labels`` (hand-off note). Here the
build itself is held: the delta applies exactly, the boxes are the instrument's themes, and inputs are refused."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from _support import INST
from specgen1b import labelpage, labels
from specgen1b.strict import FileRefused

BOX = {"t": "box", "min": [0, 0, 0], "max": [0.4, 0.4, 0.4], "mat": "wood", "rgb": [1, 2, 3]}
CYL = {"t": "cyl", "c": [0.2, 0.2], "r": 0.1, "z": [0, 0.5], "mat": "wood", "rgb": [1, 2, 3]}
ITEM = {"id": "r001", "prompt": "a stool", "prims": [BOX]}


def _items(tmp_path: Path, head: dict, rows: list[dict]) -> Path:
    path = tmp_path / "items.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in [head, *rows]))
    return path


def test_the_page_carries_a_box_for_each_theme_and_saves_the_versioned_header(tmp_path: Path) -> None:
    html = labelpage.build(_items(tmp_path, labels.header(labelpage.ITEMS_FORMAT, "k02"), [ITEM]))
    assert html.count('type="checkbox"') == len(INST.failures) == 10
    for theme in INST.failures:
        assert f'value="{theme}"' in html
    assert f"HEADER = {json.dumps(labels.header(labels.LABELS, 'k02'))}" in html
    assert 'FAIL_KEY = "specgen1b-failures-k02"' in html  # browser progress per label set
    assert "__ITEMS__" not in html
    assert "<script>__THREE__</script>" not in html  # three.js itself names a global __THREE__
    assert set(labelpage.THEMES) == set(INST.failures)


@pytest.mark.parametrize(
    ("head", "rows"),
    [
        (labels.header("specgen1b-sheet", "k02"), [ITEM]),
        ({**labels.header(labelpage.ITEMS_FORMAT, "k02"), "version": 2}, [ITEM]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "model": "S"}]),  # nothing of the key on a page
    ],
)
def test_items_outside_their_format_are_refused(tmp_path: Path, head: dict, rows: list[dict]) -> None:
    with pytest.raises(FileRefused):
        labelpage.build(_items(tmp_path, head, rows))


def test_a_change_to_stage_1s_page_refuses_the_build_instead_of_drifting(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    page = labelpage._stage1_page()
    head = labels.header(labelpage.ITEMS_FORMAT, "k02")
    monkeypatch.setattr(labelpage, "_stage1_page", lambda: page.replace("Save labels.jsonl", "Save"))
    assert labelpage.build(_items(tmp_path, head, [ITEM]))  # a change outside the delta's text still builds
    changed = page.replace('const KEY = "specgen-labels-v2"', "const KEY = 1")
    monkeypatch.setattr(labelpage, "_stage1_page", lambda: changed)
    with pytest.raises(FileRefused, match="copies"):
        labelpage.build(_items(tmp_path, head, [ITEM]))


def test_a_part_wholly_inside_a_later_one_is_marked_gone_as_stage_1s_page_marks_it() -> None:
    big = {"t": "box", "min": [0, 0, 0], "max": [1, 1, 1]}
    small = {"t": "box", "min": [0.2, 0.2, 0.2], "max": [0.4, 0.4, 0.4]}
    post = {"t": "cyl", "c": [0.5, 0.5], "r": 0.1, "z": [0.1, 0.9]}
    drum = {"t": "cyl", "c": [0.5, 0.5], "r": 0.5, "z": [0, 1]}
    assert labelpage._gone([small, big]) == [[1, 2]]
    assert labelpage._gone([big, small]) == []  # an earlier container stays: the later part wins
    assert labelpage._gone([post, small, drum]) == [[1, 3], [2, 3]]
    assert labelpage.inside(small, drum)
    assert not labelpage.inside(big, drum)  # its corners stick out of the disc
    assert labelpage.inside(post, big)
    assert not labelpage.inside({**post, "z": [0.1, 1.1]}, big)


@pytest.mark.parametrize(
    ("head", "rows"),
    [
        ({**labels.header(labelpage.ITEMS_FORMAT, "k02"), "kind": "row"}, [ITEM]),  # TB6
        ({**labels.header(labelpage.ITEMS_FORMAT, "k02"), "version": True}, [ITEM]),
        (labels.header(labelpage.ITEMS_FORMAT, 'x"</title><script>'), [ITEM]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": []}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "extra": 1}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{"t": "cone"}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "id": 7}]),
        # TB6 (delta 1): values typed too, and one row per id
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "min": "x"}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "max": [0, 0]}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "max": [0, True, 1]}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "rgb": [1, 2, 256]}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**BOX, "mat": 3}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**CYL, "r": "x"}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [{**ITEM, "prims": [{**CYL, "c": [0, None]}]}]),
        (labels.header(labelpage.ITEMS_FORMAT, "k02"), [ITEM, ITEM]),
    ],
)
def test_items_with_an_unchecked_header_or_shapes_are_refused(tmp_path: Path, head: dict, rows: list[dict]) -> None:
    with pytest.raises(FileRefused):
        labelpage.build(_items(tmp_path, head, rows))


def test_a_box_and_a_cylinder_in_the_pages_form_build() -> None:
    assert labelpage._prims_ok([BOX, CYL, {**BOX, "max": [1, 2.5, 3]}, {**BOX, "min": [-(2**53) + 1, 0, 0]}])


@pytest.mark.parametrize(
    "prim",
    [
        {**BOX, "min": [float("nan"), 0, 0]},  # XN2: isfinite guarded
        {**BOX, "max": [float("inf"), 1, 1]},
        {**BOX, "max": [10**400, 1, 1]},  # TE3: an integer past a float's range overflowed isfinite
        {**BOX, "min": [-(2**53), 0, 0]},  # N2: 2**53 alone decides it (below 2**53 is the wire's integer range)
        {**BOX, "max": [0.4, 0.4, 0]},  # TE5: min not below max on an axis
        {**CYL, "r": 0},
        {**CYL, "r": -0.1},
        {**CYL, "z": [0.5, 0.5]},
    ],
)
def test_a_primitive_the_page_cannot_draw_is_refused(prim: dict[str, Any]) -> None:
    assert not labelpage._prims_ok([prim])


def test_an_items_file_with_no_items_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FileRefused, match="no items"):
        labelpage.build(_items(tmp_path, labels.header(labelpage.ITEMS_FORMAT, "k02"), []))  # TE5


def test_the_page_resumes_only_this_sets_file_and_refuses_a_bad_one_whole(tmp_path: Path) -> None:
    # WB3, X6: the load handler is the strict one (driven in headless Chrome at the build: stage 1's labels refused,
    # a good file loaded, a file with one unknown theme refused whole); here, that it is the one the page carries.
    html = labelpage.build(_items(tmp_path, labels.header(labelpage.ITEMS_FORMAT, "k02"), [ITEM]))
    assert labelpage._LOAD in html
    assert labelpage._STAGE1_LOAD not in html
    assert "its first line must be set" in html
    assert "Refused the whole file" in html


def test_the_page_tool_refuses_without_a_traceback(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert labelpage.main([str(tmp_path / "nowhere"), str(tmp_path / "out.html")]) == 2  # X14
    assert "refused" in capsys.readouterr().err
    assert labelpage.main(["one argument"]) == 2
