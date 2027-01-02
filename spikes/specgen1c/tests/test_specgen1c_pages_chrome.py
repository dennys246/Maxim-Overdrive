"""Stage 1c's pages, run in the pinned headless Chrome (O198): the guards the static tests can only find in the page's
text, held by running its script. The label page saves lines the labels' reader accepts, resumes them from the
browser's storage and from the saved file, and refuses a file that isn't this draw's own; the panel page draws every
column of a row at one scale, the viewer's own radius (review 5p, D3), and leaves the viewer as it found it.

They run with ``MAXIM_OVERDRIVE_CHROME=1``, which the gate sets; without the pinned Chrome they fail, never skip.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import os
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import test_specgen1c_panel as panel_tests
from _runs1c import STAGE1B_PROVENANCE, tree
from specgen1b import provenance as provenance_1b
from specgen1c import judgepage, labelpage, labels, panelpage, runsets
from test_specgen1c_labels import DRAWN, TEXTS

ROOT = Path(__file__).resolve().parents[3]
BOTH = panel_tests.BOTH
runs, rs = panel_tests.runs, panel_tests.rs  # the panel's run fixtures, by name


@pytest.fixture(autouse=True)
def _fixed(monkeypatch: pytest.MonkeyPatch) -> None:
    """The panel tests' fixed provenance and tree, so its runs re-derive here as there."""
    monkeypatch.setattr(provenance_1b, "provenance", lambda: json.loads(json.dumps(STAGE1B_PROVENANCE)))
    monkeypatch.setattr(runsets, "current_tree", tree)


pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(
        not os.environ.get("MAXIM_OVERDRIVE_CHROME"), reason="slow: runs Chrome; set MAXIM_OVERDRIVE_CHROME=1"
    ),
]


def _chrome() -> ModuleType:
    spec = importlib.util.spec_from_file_location("chrome", ROOT / "scripts" / "chrome.py")
    assert spec is not None
    assert spec.loader is not None
    module = sys.modules["chrome"] = importlib.util.module_from_spec(spec)  # its dataclass reads its module
    spec.loader.exec_module(module)
    return module


chrome = _chrome()


@pytest.fixture(scope="module")
def binary() -> Path:
    try:
        pinned = chrome.pins()
        found: Path = chrome.find(os.environ, pinned)
        chrome.check_version(found, pinned, {"PATH": os.environ.get("PATH", "/usr/bin:/bin")})
    except chrome.ChromeError as exc:
        pytest.fail(f"{exc} (the gate needs it, O198)")
    return found


@pytest.fixture
def browser(binary: Path, tmp_path: Path) -> Iterator[Any]:
    """A fresh browser, its own profile, so no test sees another's stored labels."""
    with chrome.Browser(binary, tmp_path / "chrome") as b:
        yield b


def _page(tmp_path: Path, html: str, name: str) -> Path:
    path = tmp_path / name
    path.write_text(html, encoding="utf-8")
    return path


# --- the label page --------------------------------------------------------------------------------------------------


@pytest.fixture
def drawn(tmp_path: Path) -> Path:
    labels.write_set(tmp_path / "set", "P-b01", DRAWN, TEXTS)
    return tmp_path / "set"


@pytest.fixture
def label_page(drawn: Path, tmp_path: Path) -> Path:
    return _page(tmp_path, labelpage.build(drawn / "items.jsonl"), "labels.html")


_LABEL_TWO = """(() => {
  setLabel("yes");
  noteBox.value = "a note \\u2028 across \\u2029 three \\u0085 separators"; noteBox.dispatchEvent(new Event("input"));
  setLabel(REASONS[0]);
  return ITEMS.slice(0, 2).map(it => it.id);
})()"""
_SAVE = """(async () => {
  let saved = null, name = null;
  URL.createObjectURL = blob => { saved = blob; return "blob:held"; };
  HTMLAnchorElement.prototype.click = function () { name = this.download; };  // no download: the blob is read here
  document.getElementById("save").click();
  return [await saved.text(), document.getElementById("status").textContent, name];
})()"""


def _load(tab: Any, parts: str) -> str:
    """Hand the page's file input a file made of ``parts`` (a JS array) and return the status it shows."""
    tab.evaluate(
        "setStatus(''); { const dt = new DataTransfer(); dt.items.add(new File(" + parts + ", 'labels.jsonl'));"
        " const el = document.getElementById('load'); el.files = dt.files;"
        " el.dispatchEvent(new Event('change')); }"
    )
    tab.until("document.getElementById('status').textContent.length > 0")
    status: str = tab.evaluate("document.getElementById('status').textContent")
    return status


def _saved(browser: Any, label_page: Path) -> tuple[list[str], str]:
    tab = browser.open(label_page)
    ids = tab.evaluate(_LABEL_TWO)
    text, status, name = tab.evaluate(_SAVE)
    assert status.startswith("Saved 2;"), status
    assert name == "labels.jsonl"  # the name the scorer reads beside the set's key
    assert tab.settled_errors() == []
    return ids, text


@pytest.fixture
def saved(binary: Path, label_page: Path, tmp_path: Path) -> str:
    """Two labels as the page saved them, in a browser of its own."""
    with chrome.Browser(binary, tmp_path / "saver") as b:
        return _saved(b, label_page)[1]


def test_the_label_page_saves_lines_the_labels_reader_takes(browser: Any, label_page: Path, drawn: Path) -> None:
    ids, text = _saved(browser, label_page)
    path = drawn / "labels.jsonl"
    path.write_text(text, encoding="utf-8")
    rater, got = labels.read_labels(drawn / "key" / "key.jsonl", path)
    assert rater == "owner"
    assert {k: (v.value, v.reason) for k, v in got.items()} == {
        ids[0]: ("yes", None),
        ids[1]: ("not_yes", "missing_part"),
    }
    # Each separator escaped (Python's splitlines splits on all three; JSON leaves them bare), so the reader above
    # took the note's line whole. Delta 1, D2: narrowing the page's escape to U+2028 stayed green before this.
    assert [c for c in "\u2028\u2029\u0085" if c in text] == []
    assert [e for e in ("\\u2028", "\\u2029", "\\u0085") if e not in text] == []


def test_the_label_page_resumes_from_storage_and_from_its_saved_file(
    browser: Any, label_page: Path, binary: Path, tmp_path: Path
) -> None:
    ids, text = _saved(browser, label_page)
    again = browser.open(label_page)  # the same profile: the browser's storage
    assert again.evaluate("[labels, Object.keys(notes)]") == [{ids[0]: "yes", ids[1]: "missing_part"}, [ids[1]]]
    with chrome.Browser(binary, tmp_path / "fresh") as fresh:  # a new profile: only the file
        tab = fresh.open(label_page)
        assert tab.evaluate("Object.keys(labels).length") == 0
        assert _load(tab, json.dumps([text])) == "Loaded 2 label(s)."
        assert tab.evaluate("labels") == {ids[0]: "yes", ids[1]: "missing_part"}
        assert tab.settled_errors() == []


def _reorder(lines: list[str]) -> None:
    row = json.loads(lines[1])
    lines[1] = json.dumps({"value": row["value"], "id": row["id"], "reason": row["reason"]}, separators=(",", ":"))


@pytest.mark.parametrize(
    ("edit", "refusal"),
    [
        (lambda lines: lines.__setitem__(0, lines[0].replace('"owner"', '"other"')), "Refused: that file isn't this"),
        (lambda lines: lines.__setitem__(0, "\ufeff" + lines[0]), "Refused: that file isn't this"),  # a BOM kept
        (_reorder, "Refused the whole file: line 2 isn't the line this page writes"),
        (lambda lines: lines.append(lines[1]), "Refused the whole file: a line isn't a label of this set"),
        (lambda lines: lines.__setitem__(1, lines[1][:-1]), "Refused: that file isn't JSON lines."),
        (lambda lines: lines.__setitem__(1, lines[1] + " "), "Refused the whole file: line 2 isn't the line"),
    ],
)
def test_the_label_page_refuses_a_file_that_isnt_its_own_whole(
    browser: Any, label_page: Path, saved: str, edit: Any, refusal: str
) -> None:
    lines = saved.splitlines()
    edit(lines)
    tab = browser.open(label_page)  # a profile the save never touched
    assert _load(tab, json.dumps(["\n".join(lines) + "\n"])).startswith(refusal)
    assert tab.evaluate("labels") == {}  # nothing of a refused file is taken


def test_a_page_s_late_throw_and_console_error_reach_its_errors(browser: Any, label_page: Path) -> None:
    # Review round 1, Exec 2: with Runtime.enable gone every settled_errors() == [] here held vacuously; not now.
    tab = browser.open(label_page)
    tab.evaluate("setTimeout(() => { throw new Error('planted throw'); }); console.error('planted', 'console')")
    planted = [e for e in tab.settled_errors() if "planted" in e]
    assert planted[0] == "console.error: planted console"
    assert "Error: planted throw" in planted[1]
    assert len(planted) == 2


def test_the_label_page_refuses_a_file_that_isnt_utf8(browser: Any, label_page: Path) -> None:
    tab = browser.open(label_page)
    assert _load(tab, "[new Uint8Array([0xff, 0x0a])]") == "Refused: that file isn't UTF-8."


# --- the panel page --------------------------------------------------------------------------------------------------


def _strip_ready(tab: Any) -> None:
    tab.until("document.querySelectorAll('#strip canvas').length === ROWS[stripRow].cols.length")


def test_the_panel_strip_draws_each_column_at_the_viewers_own_radius(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    tab = browser.open(_page(tmp_path, panelpage.build(rs, BOTH), "panel.html"))
    _strip_ready(tab)
    assert tab.evaluate("document.getElementById('pos').textContent").startswith("row 1 of ")
    # D3: the strip's scale is primR, the viewer's is loadItem's radius; they are one rule only if they agree
    # (loadItem's drawing is stubbed for this: its radius is the rule under test, and SwiftShader draws slowly)
    mismatched = "renderThumbs = snap = () => {}; ITEMS.filter(it => { loadItem(it); return radius !== primR(it); })"
    assert tab.evaluate(mismatched + ".map(it => it.id)") == []
    blank = tab.evaluate(
        """[...document.querySelectorAll('#strip .col')].filter(b => b.dataset.item >= 0).filter(b => {
          const cv = b.querySelector('canvas'), d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
          for (let k = 0; k < d.length; k += 4)
            if (d[k] !== (BG >> 16) || d[k + 1] !== ((BG >> 8) & 255) || d[k + 2] !== (BG & 255)) return false;
          return true; }).length"""
    )
    assert blank == 0
    assert tab.settled_errors() == []


_ONE_SCALE = """(() => {
  const cols = ROWS[stripRow].cols.filter(c => c.item >= 0), big = ITEMS[cols[0].item];
  const x3 = v => v * 3;
  big.prims = big.prims.map(p => p.t === "box" ? { ...p, min: p.min.map(x3), max: p.max.map(x3) }
    : { ...p, c: p.c.map(x3), r: p.r * 3, z: p.z.map(x3) });  // one column three times the others' size
  const want = Math.max(...cols.map(c => primR(ITEMS[c.item]))), seen = [], render = stripR.render.bind(stripR);
  stripR.render = (s, c) => { seen.push([radius, xray]); render(s, c); };
  xray = true; applyXray();  // the viewer's x-ray on: the strip still draws through the caster
  drawStrip(stripRow);
  const off = seen.filter(([r, x]) => r !== want || x).length;
  return [cols.length, want > primR(ITEMS[cols[1].item]), seen.length, off];
})()"""


def test_the_panel_strip_draws_a_row_at_one_scale_through_the_caster(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    # Review round 1, Exec 1: each column's own radius passed both strip tests above; sizes compare only at one.
    tab = browser.open(_page(tmp_path, panelpage.build(rs, BOTH), "panel.html"))
    _strip_ready(tab)
    columns, differ, drawn, off_scale = tab.evaluate(_ONE_SCALE)
    assert columns >= 2
    assert differ  # the row's sizes really differ, so one scale is tested, not assumed
    assert (drawn, off_scale) == (columns, 0)  # every column at the row's scale, none in x-ray
    assert tab.settled_errors() == []


def test_the_panel_strip_leaves_the_viewer_as_it_found_it(browser: Any, rs: runsets.RunSet, tmp_path: Path) -> None:
    tab = browser.open(_page(tmp_path, panelpage.build(rs, BOTH), "panel.html"))
    _strip_ready(tab)
    after = tab.evaluate(
        "(() => { xray = true; applyXray(); const back = current; drawStrip(stripRow);"
        " return [xray, current === back, helpers.visible, radius === primR(current)]; })()"
    )
    assert after == [True, True, True, True]
    assert tab.settled_errors() == []


def test_the_panel_names_a_row_with_no_object(browser: Any, rs: runsets.RunSet, tmp_path: Path) -> None:
    gone = dataclasses.replace(
        rs, outcomes=tuple(dataclasses.replace(o, spec=None) if o.key.prompt_id == "f16" else o for o in rs.outcomes)
    )
    tab = browser.open(_page(tmp_path, panelpage.build(gone, BOTH), "panel.html"))
    tab.until("document.getElementById('empty').textContent.length > 0")
    said = tab.evaluate("document.getElementById('empty').textContent")
    assert said.startswith("No pipeline made an object for f16 at seed 0, f16 at seed 1, f16 at seed 2")
    assert tab.settled_errors() == []


# --- the blind judging page (step P, owner 2026-12-29) ---------------------------------------------------------------

_JUDGE_SAVE = _SAVE.replace('getElementById("save")', 'getElementById("jsave")').replace(
    'getElementById("status")', 'getElementById("jstatus")'
)


def test_the_judging_page_saves_judgements_the_decoder_takes_and_resumes_them(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    html, b = judgepage.build(rs, BOTH)
    page = _page(tmp_path, html, "judge.html")
    tab = browser.open(page)
    tab.evaluate("judge('A');")
    tab.evaluate("jnote.value = 'a note \\u2028 across'; jnote.dispatchEvent(new Event('input')); judge('bad');")
    tab.evaluate("document.dispatchEvent(new KeyboardEvent('keydown', {key: 's', bubbles: true}))")
    text, status, name = tab.evaluate(_JUDGE_SAVE)
    judged = tab.evaluate("JROWS.length")  # a row with no object at all is left out
    assert (status, name) == (f"Saved 3; {judged - 3} row(s) still unjudged.", "judgements.jsonl")
    assert "\u2028" not in text
    path = tmp_path / "judgements.jsonl"
    path.write_text(text, encoding="utf-8")
    got = judgepage.read_verdicts(path, b)
    assert got == {b.labels[0]: ("A", None), b.labels[1]: ("bad", "a note \u2028 across"), b.labels[2]: ("same", None)}
    again = browser.open(page)  # the same profile: the browser's storage
    assert again.evaluate("[Object.keys(verdicts).length, jlabel()]") == [3, b.labels[3]]
    assert tab.settled_errors() == again.settled_errors() == []


def test_typing_a_judging_note_fires_none_of_the_pages_keys(browser: Any, rs: runsets.RunSet, tmp_path: Path) -> None:
    tab = browser.open(_page(tmp_path, judgepage.build(rs, BOTH)[0], "judge.html"))
    fired = tab.evaluate(
        """(() => { const before = [xray, units, i]; jnote.focus();
        for (const key of ['x', 'a', 'm', '1', '.'])
          jnote.dispatchEvent(new KeyboardEvent('keydown', {key, bubbles: true}));
        return [before, [xray, units, i], Object.keys(verdicts).length]; })()"""
    )
    assert fired[0] == fired[1]
    assert fired[2] == 0
    assert tab.settled_errors() == []


def test_a_new_row_shows_its_own_note_while_the_note_box_keeps_focus(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    # Review round 1, client S1: Safari and Firefox leave the box focused when a button is clicked, and the box kept
    # the last row's note, saved then under the next row. Here the box keeps focus through the verdict, as there.
    tab = browser.open(_page(tmp_path, judgepage.build(rs, BOTH)[0], "judge.html"))
    got = tab.evaluate(
        """(() => { jnote.focus(); jnote.value = 'row one only'; jnote.dispatchEvent(new Event('input'));
        const first = jlabel(); judge('A');
        return [document.activeElement === jnote, jlabel() !== first, jnote.value, jnotes[jlabel()] ?? null]; })()"""
    )
    assert got[:2] == [True, True]  # still focused, on another row: the case under test is reached
    assert got[2:] == ["", None]
    assert tab.settled_errors() == []


def test_the_panel_strip_scrolls_itself_sideways_to_the_column_shown(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    # Review round 1, client S2: the fixture's two columns never overflow the strip, so its scroll never ran in a
    # test. A strip narrower than one column makes it run, both ways.
    tab = browser.open(_page(tmp_path, panelpage.build(rs, BOTH), "panel.html"))
    _strip_ready(tab)
    got = tab.evaluate(
        """(() => {
        const s = document.getElementById('strip'), cols = ROWS[stripRow].cols.filter(c => c.item >= 0);
        s.style.width = '120px'; window.scrollTo(0, 0);
        const edge = (k, side) => Math.round(s.children[k].getBoundingClientRect()[side]
          - s.getBoundingClientRect()[side]);  // 0: the column's edge is at the strip's
        go(cols[1].item); const right = [s.scrollLeft > 0, edge(1, 'right')];
        go(cols[0].item); const left = [s.scrollLeft, edge(0, 'left')];
        return [cols.length, right, left, scrollY]; })()"""
    )
    assert got[0] == 2
    right, left, window_y = got[1], got[2], got[3]
    assert right == [True, 0]  # scrolled right until the second column's right edge shows
    assert left == [0, 0]  # and back to the first
    assert window_y == 0  # the window itself never moved
    assert tab.settled_errors() == []


_SHORT = {"width": 1280, "height": 720, "deviceScaleFactor": 1, "mobile": False}  # a laptop window: height is short


def _viewer_at_short(browser: Any, page: Path) -> tuple[Any, list[Any]]:
    """The page loaded at the browser's narrow default, where the sidebar falls below the viewer, then at a short
    window, moved two items on (``next`` twice) with each item's strip drawn: where the strip is, the viewer's height
    and the most the window ever scrolled (the strip's highlight scrolled it down to the strip on a narrow load,
    owner 2026-12-29)."""
    tab = browser.open(page)
    _strip_ready(tab)
    loaded = tab.evaluate("[innerWidth < 900, scrollY]")
    assert loaded[0]  # narrow, or the load below doesn't test the fall-below layout
    browser.call("Emulation.setDeviceMetricsOverride", _SHORT, session=tab.session)
    _strip_ready(tab)
    tab.evaluate(f"window.scrollTo(0, 0); window.maxScroll = {loaded[1]};")
    for _ in range(2):
        tab.evaluate("document.getElementById('next').click(); window.maxScroll = Math.max(maxScroll, scrollY);")
        _strip_ready(tab)
        tab.evaluate("window.maxScroll = Math.max(maxScroll, scrollY);")
    got = tab.evaluate(
        "[!!document.getElementById('strip').closest('#judge'), Math.round(mainCanvas.getBoundingClientRect().height),"
        " maxScroll, scrollY]"
    )
    return tab, got


def test_the_judging_page_keeps_the_viewer_tall_and_the_window_still(
    browser: Any, rs: runsets.RunSet, tmp_path: Path
) -> None:
    panel, (p_in_card, p_height, p_scroll, _) = _viewer_at_short(
        browser, _page(tmp_path, panelpage.build(rs, BOTH), "panel.html")
    )
    judge, (j_in_card, j_height, j_scroll, j_now) = _viewer_at_short(
        browser, _page(tmp_path, judgepage.build(rs, BOTH)[0], "judge.html")
    )
    assert (p_in_card, j_in_card) == (False, True)  # the judging page's strip is in the card, beside the viewer
    assert j_height - p_height >= 150  # so its viewer takes the height the strip took (about 190 px at 720)
    assert (p_scroll, j_scroll, j_now) == (0, 0, 0)  # and moving rows never scrolls the window
    assert panel.settled_errors() == judge.settled_errors() == []
