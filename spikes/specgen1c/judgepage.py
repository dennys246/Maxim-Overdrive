"""Step P's blind judging page (owner, 2026-12-29, "let's do b"): the panel's two closed arms side by side, row by row,
with no pipeline named, so the owner's "do its objects look better" (brief §7) is judged without the labels.

- **Blind:** each row's two objects are sides A and B. Which pipeline is A follows the SHA-256 of the row's prompt,
  seed and the pipeline's digest, so it changes from row to row and nothing on the page names it. The items run in
  side order too, so no position gives a pipeline away.
- **The page:** the panel's page (``panelpage.render``) with the strip and a verdict card in the sidebar, so the
  viewer keeps the window's height: A better, B better, same, or both bad, and a note, per row. It keeps them in
  the browser's storage, under this blinding's digest, and saves ``judgements.jsonl``: a header naming the format
  and that digest, then one line per judged row.
- **The decode:** ``--verdicts`` reads that file against the same runs, refused unless its digest is this
  blinding's, and prints each row's verdict as the pipeline it names, and the tally, with a pick of the only side
  that made an object counted apart from a judged win. Nothing here is a label: it feeds the owner's keep or drop of
  the arm, which they record.
- **What blind means here:** blind to a glance, for the owner judging alone. The page holds the blinding's digest and
  the run headers hold the pipelines' digests, so anyone with the runs can work the sides out; the digest names the
  rows and pipelines, not the runs' contents, so keep the runs a judgements file was made from beside it.

Run from ``spikes/``:

    python -m specgen1c.judgepage --runs <the two panel run files> --out <page.html>
    python -m specgen1c.judgepage --runs <the same files> --verdicts <judgements.jsonl>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b.strict import FileRefused, exact_keys, read_jsonl

from specgen1c import closed, labelpage, panelpage, runsets

FORMAT, VERSION = "specgen1c-judgements", 1
SIDES = ("A", "B")
VERDICTS = ("A", "B", "same", "bad")


@dataclass(frozen=True)
class Blinding:
    sides: tuple[tuple[str, str], ...]  # each row's pipeline names, side A first
    labels: tuple[str, ...]  # each row's label, as the page and the saved file name it
    digest: str  # of the rows' labels and sides: a saved file decodes only against the blinding that made it
    made: tuple[tuple[bool, bool], ...]  # whether each row's side A, side B made an object (not in the digest)


def blind_order(
    rs: runsets.RunSet, cols: Sequence[tuple[str, str]], rows: Sequence[Any], page_rows: Sequence[Mapping[str, Any]]
) -> Blinding:
    """Each row's two pipelines in side order, by the SHA-256 of the row's prompt, seed and the pipeline's digest;
    each row's label and objects as the panel's page has them (``panelpage.page_data``, their one owner)."""
    if len(cols) != len(SIDES):
        raise FileRefused(f"the judging page compares two arms; these panel runs are {len(cols)}")
    sides, labels, made = [], [], []
    for (row, seed), page_row in zip(rows, page_rows, strict=True):

        def rank(name: str, row: Mapping[str, Any] = row, seed: int = seed) -> str:
            return hashlib.sha256(f"{row['id']}\0{seed}\0{rs.digests[name]}".encode()).hexdigest()

        a, b = sorted((name for _, name in cols), key=rank)
        sides.append((a, b))
        labels.append(page_row["label"])
        item = {c["name"]: c["item"] for c in page_row["cols"]}
        made.append((item[a] >= 0, item[b] >= 0))
    body = json.dumps([[label, *pair] for label, pair in zip(labels, sides, strict=True)])
    digest = "sha256:" + hashlib.sha256(body.encode()).hexdigest()
    return Blinding(tuple(sides), tuple(labels), digest, tuple(made))


def blind(
    items: Sequence[Mapping[str, Any]], rows: Sequence[Mapping[str, Any]], b: Blinding
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The panel's items and rows with each row's columns in side order, named A and B, and the items in that order."""
    out_items: list[dict[str, Any]] = []
    out_rows: list[dict[str, Any]] = []
    for r, (row, pair) in enumerate(zip(rows, b.sides, strict=True)):
        by_name = {c["name"]: c for c in row["cols"]}
        cols = []
        for side, name in zip(SIDES, pair, strict=True):
            k = by_name[name]["item"]
            if k >= 0:
                item = dict(items[k])
                item["id"] = f"{b.labels[r]}, side {side}"
                k = len(out_items)
                out_items.append(item)
            cols.append({"step": "side", "name": side, "item": k})
        out_rows.append({**row, "cols": cols})
    return out_items, out_rows


def build(rs: runsets.RunSet, c: closed.Closed) -> tuple[str, Blinding]:
    cols = panelpage.columns(rs, c)
    rows = panelpage.panel_rows()
    items, page_rows = panelpage.page_data(rs, cols, rows)
    b = blind_order(rs, cols, rows, page_rows)
    return panelpage.render(*blind(items, page_rows, b), substitutions(b.digest)), b


GUIDE = (
    "    <h2>Blind judging, step P</h2>\n"
    "    <p>Each row is one prompt at one seed, made by two pipelines. Which one is A changes from row to row, and"
    " nothing here names them. The card on the right shows both at one scale; click one to turn it in the viewer.</p>\n"
    "    <p>Judge which object is the better answer to the prompt: every part it names, parts that touch without"
    " overlapping, standing on the floor, sensible proportions, a door or pane filling its frame. Keys: A, B, S"
    " (same), D (both bad), in the card on the right; comma and full stop move a row.</p>"
)
_CARD = """    <div class="card judge" id="judge">
      <h2>Which is the better answer?</h2>
      <div class="jhead"><b id="jrow"></b> <span id="jcount"></span></div>
      __STRIP__
      <div class="jchoices">
        <button data-v="A"><kbd>A</kbd> A is better</button>
        <button data-v="B"><kbd>B</kbd> B is better</button>
        <button data-v="same"><kbd>S</kbd> about the same</button>
        <button data-v="bad"><kbd>D</kbd> both bad</button>
      </div>
      <textarea id="jnote"
        placeholder="why, in a few words: missing part, gap or overlap, floating, proportions"></textarea>
      <div class="nav">
        <button id="jprev">← row <kbd>,</kbd></button><button id="jnext">row → <kbd>.</kbd></button>
        <button id="jopen">next unjudged</button>
      </div>
      <div class="nav"><button id="jsave">Save judgements.jsonl</button></div>
      <div class="status" id="jstatus"></div>
    </div>
""".replace("__STRIP__", "\n      ".join(panelpage.STRIP))
_LINE_AS = ("const line = ", "const jline = ")  # stage 1c's line writer (labelpage.LINE), named apart from stage 1's
_ALL_ITEMS = '    <div class="card">\n      <h2>All items</h2>'
_CSS = """
.judge .jhead { font-size: 13.5px; margin-bottom: 6px; }
.judge .jhead span { color: var(--muted); }
.judge .strip { flex-wrap: wrap; justify-content: center; overflow-x: visible; }
.judge .strip canvas { width: 128px; height: 128px; }
.jchoices { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; }
.jchoices button { font-size: 15px; padding: 10px 6px; border-radius: 8px; border: 2px solid var(--line);
  background: var(--panel); color: var(--ink); cursor: pointer; }
.jchoices button kbd { opacity: .7; }
.jchoices button.on { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 18%, var(--panel)); }
.jchoices button.on::before { content: "✓ "; }
.judge textarea { width: 100%; min-height: 64px; resize: vertical; padding: 8px; border-radius: 8px; margin-top: 10px;
  border: 1px solid var(--line); background: var(--panel); color: var(--ink); font: inherit; box-sizing: border-box; }
.judge textarea:focus { outline: 2px solid var(--accent); outline-offset: 0; }"""
_STORE = '"specgen1c-judge-" + SIDES_DIGEST'

JUDGE_JS = r"""// Step P's blind judging (specgen1c/judgepage.py): one verdict per row, kept in this browser under
// the blinding's digest and saved as judgements.jsonl, which judgepage.py --verdicts decodes.
// Nothing here names a pipeline.
let verdicts = {}, jnotes = {}, jshown = -1;
const jnote = document.getElementById("jnote");
// A row with no object can't be judged.
const JROWS = ROWS.map((row, r) => r).filter(r => ROWS[r].cols.some(c => c.item >= 0));
const jrow = () => ITEMS[i].row;
const jlabel = () => ROWS[jrow()].label;
function jsay(t) { document.getElementById("jstatus").textContent = t; }
function jstore() {
  try { localStorage.setItem(JUDGE_KEY, JSON.stringify({ verdicts, notes: jnotes })); }
  catch (e) { jsay("Browser storage unavailable: save the file often."); }
}
function jshow() {
  const r = jrow(), label = ROWS[r].label;
  document.getElementById("jrow").textContent = `${label}: ${ROWS[r].prompt}`;
  const done = JROWS.filter(k => verdicts[ROWS[k].label]).length;
  document.getElementById("jcount").textContent = `(${done} of ${JROWS.length} rows judged)`;
  document.querySelectorAll("#judge .jchoices button")
    .forEach(b => b.classList.toggle("on", verdicts[label] === b.dataset.v));
  // A new row always shows its own note: a browser that leaves the box focused on a button's click (Safari,
  // Firefox) would otherwise save one row's note under the next.
  if (r !== jshown || document.activeElement !== jnote) jnote.value = jnotes[label] || "";
  jshown = r;
}
const panelRender = render;
render = function () { panelRender(); jshow(); };
function jgo(r) { go(ROWS[r].cols.find(c => c.item >= 0).item); }
function jstep(d) { const n = JROWS.indexOf(jrow()); jgo(JROWS[(n + d + JROWS.length) % JROWS.length]); }
function jnextOpen() {
  const n = JROWS.indexOf(jrow());
  for (let s = 1; s <= JROWS.length; s++) {
    const r = JROWS[(n + s) % JROWS.length];
    if (!verdicts[ROWS[r].label]) { jgo(r); return true; }
  }
  return false;
}
function judge(v) {
  verdicts[jlabel()] = v; jstore();
  if (!jnextOpen()) { jsay("Every row is judged. Save the file."); render(); }
}
document.querySelectorAll("#judge .jchoices button")
  .forEach(b => b.addEventListener("click", () => judge(b.dataset.v)));
document.getElementById("jprev").onclick = () => jstep(-1);
document.getElementById("jnext").onclick = () => jstep(1);
document.getElementById("jopen").onclick = () => { if (!jnextOpen()) jsay("Nothing left unjudged."); };
jnote.addEventListener("input", () => {
  const l = jlabel();
  if (jnote.value.trim()) jnotes[l] = jnote.value; else delete jnotes[l];
  jstore();
});
// The page's own keys (x-ray, views, units) never fire while typing a note.
jnote.addEventListener("keydown", e => {
  e.stopPropagation();
  if (e.key === "Escape") { jnote.blur(); e.preventDefault(); }
});
document.addEventListener("keydown", e => {
  if (e.metaKey || e.ctrlKey || e.altKey || e.target === noteBox || e.target === jnote) return;
  const k = e.key.toLowerCase();
  if (k === "a") judge("A"); else if (k === "b") judge("B"); else if (k === "s") judge("same");
  else if (k === "d") judge("bad"); else if (k === ",") jstep(-1); else if (k === ".") jstep(1);
  else return;
  e.preventDefault();
});
__LINE__
document.getElementById("jsave").onclick = () => {
  const lines = [jline({ format: FORMAT, version: FORMAT_VERSION, sides: SIDES_DIGEST })];
  for (const r of JROWS) {
    const l = ROWS[r].label;
    if (!verdicts[l]) continue;
    lines.push(jline(jnotes[l] ? { row: l, verdict: verdicts[l], note: jnotes[l] } : { row: l, verdict: verdicts[l] }));
  }
  const blob = new Blob([lines.join("\n") + "\n"], { type: "application/x-ndjson" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "judgements.jsonl"; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  const n = lines.length - 1, left = JROWS.length - n;
  jsay((left ? `Saved ${n}; ${left} row(s) still unjudged.` : `Saved all ${n}.`)
    + (JROWS.some(r => jnotes[ROWS[r].label] && !verdicts[ROWS[r].label])
      ? " Notes on unjudged rows were NOT saved." : ""));
};
function judgeStart() {
  try {
    const s = JSON.parse(localStorage.getItem(JUDGE_KEY) || "{}");
    for (const r of JROWS) {
      const l = ROWS[r].label;
      if (VERDICT_SET.includes(s.verdicts?.[l])) verdicts[l] = s.verdicts[l];
      if (typeof s.notes?.[l] === "string" && s.notes[l].trim()) jnotes[l] = s.notes[l];
    }
  } catch (e) { jsay("Couldn't read this browser's saved progress; starting empty."); }
  if (verdicts[jlabel()]) jnextOpen();
  render();
}
"""


def substitutions(digest: str) -> list[tuple[str, str]]:
    """The judging page's changes to the panel's page: its title, guide, card and script."""
    return [
        ("<title>Stage 1c evolution panel</title>", "<title>Stage 1c blind judging, step P</title>"),
        (
            "<h1>Stage 1c evolution panel (3D): it decides nothing</h1>",
            "<h1>Step P, blind: which object is the better answer?</h1>",
        ),
        (panelpage.GUIDE, GUIDE),
        (panelpage.STRIP_MAIN, ""),  # the strip moves into the card, so the viewer keeps the window's height
        (_ALL_ITEMS, _CARD + _ALL_ITEMS),
        (panelpage.CSS_END, panelpage.CSS_LAST + _CSS + panelpage.CSS_TAIL),
        (
            "restore();\nif (labels[ITEMS[0].id]) nextUnlabelled();\nrender();",
            f"const SIDES_DIGEST = {json.dumps(digest)}, JUDGE_KEY = {_STORE}, FORMAT = {json.dumps(FORMAT)};\n"
            f"const FORMAT_VERSION = {VERSION}, VERDICT_SET = {json.dumps(list(VERDICTS))};\n"
            + JUDGE_JS.replace("__LINE__", _jline())
            + "\nrestore();\nif (labels[ITEMS[0].id]) nextUnlabelled();\nrender();\njudgeStart();",
        ),
    ]


def _jline() -> str:
    old, new = _LINE_AS
    if labelpage.LINE.count(old) != 1:
        raise FileRefused(
            f"stage 1c's line writer has {labelpage.LINE.count(old)} copies of {old!r}; the page needs one"
        )
    return labelpage.LINE.replace(old, new)


def read_verdicts(path: Path, b: Blinding) -> dict[str, tuple[str, str | None]]:
    """Each judged row's verdict and note, by label; refused unless the file is this blinding's, whole, and judges
    only rows with an object to judge. Read by stage 1b's strict JSON-lines reader."""
    lines = read_jsonl(path)
    head = {"format": FORMAT, "version": VERSION, "sides": b.digest}
    if not lines or lines[0] != head or type(lines[0]["version"]) is not int:  # 1 == True == 1.0 in Python
        raise FileRefused(f"{path.name} isn't the judgements of this page's blinding (its header differs)")
    out: dict[str, tuple[str, str | None]] = {}
    for n, row in enumerate(lines[1:], start=2):
        where = f"{path.name} line {n}"
        exact_keys(row, {"row", "verdict"}, where, optional={"note"})
        if row["row"] not in b.labels or row["row"] in out:
            raise FileRefused(f"{where}: not a row of this panel, or a row twice")
        if not any(b.made[b.labels.index(row["row"])]):
            raise FileRefused(f"{where}: neither side of this row made an object, so the page never judges it")
        if row["verdict"] not in VERDICTS or not isinstance(row.get("note", ""), str):
            raise FileRefused(f"{where}: a verdict is one of {list(VERDICTS)}, a note is text")
        out[row["row"]] = (row["verdict"], row.get("note"))
    return out


_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]")  # a terminal's escapes, and what UTF-8 can't print


def shown(note: str) -> str:
    """A note as the terminal may print it: control characters and lone surrogates escaped."""
    return _CONTROL.sub(lambda m: f"\\u{ord(m.group()):04x}", note)


def decode(verdicts: Mapping[str, tuple[str, str | None]], b: Blinding) -> tuple[list[str], Counter[str]]:
    """Each row's verdict with its sides named, in panel order, and the tally by pipeline."""
    lines: list[str] = []
    tally: Counter[str] = Counter()
    for label, pair, made in zip(b.labels, b.sides, b.made, strict=True):
        if label not in verdicts:
            tally["unjudged"] += 1
            lines.append(f"{label}: unjudged")
            continue
        v, note = verdicts[label]
        said = {"A": f"{pair[0]} better", "B": f"{pair[1]} better", "same": "same", "bad": "both bad"}[v]
        if v in SIDES and not made[SIDES.index(v)]:  # a pick of the side with nothing to judge: said as such
            said = f"{pair[SIDES.index(v)]} picked, though it made no object"
        elif not all(made):  # a forfeit row: kept apart from the rows where both sides made an object
            said += ", the other made no object" if v in SIDES else ", one side made no object"
        tally[said] += 1
        lines.append(f"{label}: {said} (A was {pair[0]})" + (f": {shown(note)}" if note else ""))
    return lines, tally


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="build step P's blind judging page, or decode its saved judgements")
    ap.add_argument("--runs", nargs="+", required=True, help="the two panel run files, each of a closed step")
    act = ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--out", help="write the page here")
    act.add_argument("--verdicts", help="decode this judgements.jsonl")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        paths = [Path(p) for p in args.runs]
        for p in paths:
            if not p.is_file():
                raise FileRefused(f"{p} isn't a run file")
        rs = runsets.load(paths, runsets.dev_meta(), now=runsets.current_tree(), rescore_on_this_tree=False)
        html, b = build(rs, closed.read_closed())
        if args.out:
            Path(args.out).write_text(html, encoding="utf-8")
            print(f"judgepage: wrote {args.out} (blinding {b.digest})")
            return 0
        lines, tally = decode(read_verdicts(Path(args.verdicts), b), b)
    except FileRefused as exc:
        print(f"judgepage: refused: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"judgepage: refused: a local file: {exc}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    print("tally: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
