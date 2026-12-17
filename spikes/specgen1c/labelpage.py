"""Stage 1c's labelling page (plan step 5; brief §7): stage 1's 3D page, as stage 1b's ``labelpage`` reuses it, with
a declared delta for stage 1c's labels (``labels``):

- the choice is **yes** or **not yes with one main reason**: one button for yes and one per reason (missing part,
  another object, placement, proportions, world type, other), so a not-yes can't be saved without its reason;
- its file is ``specgen1c-labels`` v1: a header naming the label set, its draw and the rater (``owner``: the page is
  the owner's; a judge writes its own, brief §8), then ``{"id", "value", "reason", "note"?}`` per labelled item, each
  line written as ``JSON.stringify`` writes it with U+0085, U+2028 and U+2029 escaped, since Python's line reader
  splits on them (review 5b, S1);
- a resume takes only a file this page could have saved, decoded strictly (a byte that isn't UTF-8 is refused, and
  a BOM is kept, so the header no longer matches): its first line this page's header exactly (set, draw and rater),
  every other line a label of this set, written as the save writes a row of its fields, keys in its order (so a key
  twice, ``1.0``, a blank line, another spacing or order is refused; an empty note, which the save leaves out, isn't,
  and ``read_labels`` takes it too); else it refuses the file whole (S2, S3; D1-N1, D2-N2);
- its browser storage is per label set and draw, so a set drawn again starts empty (S5).

Blind to arm (brief §7): the page reads only ``items.jsonl`` (each id's prompt and primitives) and never the key. The
page is stage 1's ``PAGE`` template, read as data by stage 1b's reader, changed by exact substitutions each required
to match once, so a change to stage 1's page refuses the build instead of drifting. Run from ``spikes/``:

    python -m specgen1c.labelpage <label set dir> <out.html>     # reads <label set dir>/items.jsonl
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from specgen1b import labelpage as page_1b
from specgen1b.strict import FileRefused, exact_keys

from specgen1c import closed, labels

REASON_TEXT = {  # what each reason means on the page; the keys are labels.REASONS, checked at build
    "missing_part": "a named part missing",
    "another_object": "another object",
    "placement": "parts placed wrong",
    "proportions": "proportions",
    "world_type": "the wrong type for the world",
    "other": "other",
}
_COUNTS = (
    '      <span>yes <b id="c-yes">0</b></span><span>partly <b id="c-partly">0</b></span>\n'
    '      <span>no <b id="c-no">0</b></span><span>left <b id="c-left">0</b></span>'
)
_GUIDE = (
    "      <li><b>partly</b>: right idea, but a named part missing or wrong, proportions badly off, or the wrong"
    " material split.</li>\n"
    "      <li><b>no</b>: not the object, or not recognisable.</li>\n"
    "    </ul>\n"
    "    <p>Only <b>yes</b> counts as good. Torn between yes and partly: partly.</p>"
)
_BUTTONS = (
    '        <button data-l="yes"><kbd>Y</kbd> yes</button>\n'
    '        <button data-l="partly"><kbd>P</kbd> partly</button>\n'
    '        <button data-l="no"><kbd>N</kbd> no</button>'
)
_TALLY = (
    "  const n = { yes: 0, partly: 0, no: 0 };\n"
    "  for (const v of Object.values(labels)) n[v]++;\n"
    "  const done = n.yes + n.partly + n.no;\n"
    '  for (const l of LABELS) document.getElementById("c-" + l).textContent = n[l];'
)
_SAVE = (
    "  const lines = ITEMS.filter(it => labels[it.id]).map(it => JSON.stringify(\n"
    "    notes[it.id] ? { id: it.id, label: labels[it.id], note: notes[it.id] } : { id: it.id, label:"
    " labels[it.id] }));"
)
_LOAD = """document.getElementById("load").onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  e.target.value = "";
  const ids = new Set(ITEMS.map(it => it.id)), keys = ["id", "value", "reason", "note"];
  let text;
  try { text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(await f.arrayBuffer()); }
  catch (err) { setStatus("Refused: that file isn't UTF-8."); return; }
  const lines = text.split("\\n");
  if (lines[lines.length - 1] === "") lines.pop();
  if (lines[0] !== line(HEADER)) {
    setStatus("Refused: that file isn't this draw's saved labels; its first line must be set "
      + HEADER.label_set + "'s header, its draw and rater this page's.");
    return;
  }
  let rows;
  try { rows = lines.map(l => JSON.parse(l)); }
  catch (err) { setStatus("Refused: that file isn't JSON lines."); return; }
  const seen = new Set();
  for (const [n, r] of rows.entries()) {
    if (n === 0) continue;
    const good = r && typeof r === "object" && !Array.isArray(r) && ["id", "value", "reason"].every(k => k in r)
      && Object.keys(r).every(k => keys.includes(k)) && ids.has(r.id) && !seen.has(r.id)
      && (r.value === "yes" ? r.reason === null : r.value === "not_yes" && REASONS.includes(r.reason))
      && (!("note" in r) || typeof r.note === "string");
    if (!good) {
      setStatus("Refused the whole file: a line isn't a label of this set (" + JSON.stringify(r) + ").");
      return;
    }
    const own = { id: r.id, value: r.value, reason: r.reason };
    if ("note" in r) own.note = r.note;
    if (line(own) !== lines[n]) {
      setStatus("Refused the whole file: line " + (n + 1) + " isn't the line this page writes for it.");
      return;
    }
    seen.add(r.id);
  }
  for (const r of rows.slice(1)) {
    labels[r.id] = r.value === "yes" ? "yes" : r.reason;
    if (typeof r.note === "string" && r.note.trim()) notes[r.id] = r.note;
  }
  store(); nextUnlabelled(); shown = -1; render();
  setStatus(`Loaded ${rows.length - 1} label(s).`);
};"""


def _buttons() -> str:
    reasons = "".join(f'\n        <button data-l="{r}">not yes: {REASON_TEXT[r]}</button>' for r in labels.REASONS)
    return '        <button data-l="yes"><kbd>Y</kbd> yes</button>' + reasons


LINE = (  # JSON.stringify, with the three characters Python's line reader splits on but JSON leaves bare, escaped
    'const line = o => JSON.stringify(o).replace(/[\\u0085\\u2028\\u2029]/g, c => "\\\\u"'
    ' + c.charCodeAt(0).toString(16).padStart(4, "0"));'
)


def substitutions(label_set: str, draw: str) -> list[tuple[str, str]]:
    head = json.dumps(labels.header(labels.LABELS, label_set, draw, rater="owner"))
    store = f"{label_set}-{draw.removeprefix('sha256:')[:16]}"
    return [
        ("<title>Spec Labelling 3D</title>", f"<title>Spec Labelling 3D, stage 1c, {label_set}</title>"),
        ("<h1>Spec labelling, blind (3D)</h1>", f"<h1>Spec labelling, blind (3D): set {label_set}</h1>"),
        (
            _COUNTS,
            '      <span>yes <b id="c-yes">0</b></span><span>not yes <b id="c-not">0</b></span>'
            '<span>left <b id="c-left">0</b></span>',
        ),
        (
            _GUIDE,
            "      <li><b>not yes</b>: anything less. Pick the one main reason it isn't a yes.</li>\n"
            "    </ul>\n"
            "    <p>Only <b>yes</b> counts as good. Torn between yes and not yes: not yes.</p>",
        ),
        (_BUTTONS, _buttons()),
        (
            '.choices button.on[data-l="no"] {',
            '.choices button.on:not([data-l="yes"]) {',
        ),
        (
            'const KEY = "specgen-labels-v2", NOTES_KEY = "specgen-notes-v2";\nconst LABELS = ["yes", "partly", "no"];',
            f'const KEY = "specgen1c-labels-{store}", NOTES_KEY = "specgen1c-notes-{store}";\n'
            f"const REASONS = {json.dumps(list(labels.REASONS))};\n"
            f'const LABELS = ["yes", ...REASONS], HEADER = {head};\n{LINE}',
        ),
        (
            _TALLY,
            '  const done = Object.keys(labels).length, yes = Object.values(labels).filter(v => v === "yes").length;\n'
            '  document.getElementById("c-yes").textContent = yes;\n'
            '  document.getElementById("c-not").textContent = done - yes;',
        ),
        ('    b.className = (v || "")', '    b.className = (v ? (v === "yes" ? "yes" : "no") : "")'),
        (
            '    b.textContent = v ? v[0].toUpperCase() : "·";',
            '    b.textContent = v ? (v === "yes" ? "Y" : "N") : "·";',
        ),
        (
            '  if (k === "y") setLabel("yes"); else if (k === "p") setLabel("partly"); else if (k === "n")'
            ' setLabel("no");',
            '  if (k === "y") setLabel("yes");',
        ),
        (
            _SAVE,
            "  const lines = [line(HEADER), ...ITEMS.filter(it => labels[it.id]).map(it => {\n"
            '    const yes = labels[it.id] === "yes";\n'
            '    const row = { id: it.id, value: yes ? "yes" : "not_yes", reason: yes ? null : labels[it.id] };\n'
            "    if (notes[it.id]) row.note = notes[it.id];\n"
            "    return line(row);\n"
            "  })];",
        ),
        ("  const left = ITEMS.length - lines.length;", "  const left = ITEMS.length - (lines.length - 1);"),
        ("`Saved all ${lines.length}.`", "`Saved all ${lines.length - 1}.`"),
        ("(left ? `Saved ${lines.length};", "(left ? `Saved ${lines.length - 1};"),
        (page_1b._STAGE1_LOAD, _LOAD),  # noqa: SLF001 - stage 1's resume as stage 1b quotes it, frozen there
    ]


def read_items(path: Path) -> tuple[str, str, list[dict[str, Any]]]:
    """A label set's name, draw and page items: this format's header, at least one item, each an id, a prompt and
    the primitives stage 1b's page draws, nothing of the key."""
    head, rows = labels.rows(path, labels.ITEMS)
    if not rows:
        raise FileRefused(f"{path.name} holds no items to label")
    seen: set[str] = set()
    for row in rows:
        exact_keys(row, {"id", "prompt", "prims"}, f"{path.name}: {row.get('id')!r}")
        prims_ok = page_1b._prims_ok(row["prims"])  # noqa: SLF001 - stage 1b's page's shape check, the one it draws
        if not (isinstance(row["id"], str) and isinstance(row["prompt"], str) and prims_ok):
            raise FileRefused(f"{path.name}: {row['id']!r} needs a text id, a prompt and the page's primitives")
        if row["id"] in seen:
            raise FileRefused(f"{path.name}: item {row['id']} appears twice")
        seen.add(row["id"])
    return str(head["label_set"]), str(head["draw"]), rows


def build(items_path: Path) -> str:
    if set(REASON_TEXT) != set(labels.REASONS):
        raise FileRefused("the page's reason texts must be the labels' reasons, exactly")
    label_set, draw, items = read_items(items_path)
    closed.check_sets([label_set])  # O189: never a closed step's set it didn't close on
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, read as data
    for old, new in substitutions(label_set, draw):
        if page.count(old) != 1:
            raise FileRefused(f"stage 1's page has {page.count(old)} copies of {old[:60]!r}; the delta needs one")
        page = page.replace(old, new)
    for it in items:  # stage 1's: in the game a later part's material wins where parts overlap
        it["question"] = None
        it["gone"] = page_1b._gone(it["prims"])  # noqa: SLF001 - stage 1b's page's overlap rule, the one it draws
    three = (page_1b.TOOLS / "three.min.js").read_text(encoding="utf-8")
    return page.replace("__THREE__", three).replace("__ITEMS__", json.dumps(items).replace("</", "<\\/"))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print("usage: python -m specgen1c.labelpage <label set dir> <out.html>", file=sys.stderr)
        return 2
    try:
        html = build(Path(args[0]) / "items.jsonl")
    except (FileRefused, FileNotFoundError) as exc:
        print(f"labelpage: refused: {exc}", file=sys.stderr)
        return 2
    Path(args[1]).write_text(html, encoding="utf-8")
    print(f"labelpage: wrote {args[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
