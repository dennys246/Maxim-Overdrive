"""Stage 1b's labelling page (checklist W11; brief §7): stage 1's 3D page, the one the owner labelled on and whose
renders were checked against a CPU ray cast (``spikes/specgen/labelling/README.md``), with a declared delta:
- the ten ``failures`` checkboxes beside the label, from the instrument's themes (O97), saved per labelled item;
- its file is ``labels.py``'s versioned format: a header line naming the label set, then
  ``{"id", "label", "failures", "note"?}`` per labelled item; a resume refuses another set's or version's file;
- its browser storage is per label set, so two sets' progress never mixes.

The page is read from stage 1's ``labelling/tools/build3d.py`` (its ``PAGE`` template, as data) and changed by
exact substitutions, each required to match exactly once, so a change to stage 1's page refuses the build instead of
drifting. Run from ``spikes/``:

    python -m specgen1b.labelpage <label set dir> <out.html>     # reads <label set dir>/items.jsonl
"""

from __future__ import annotations

import ast
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from specgen1b import STAGE1, labels
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.strict import FileRefused, exact_keys, read_jsonl

TOOLS = STAGE1 / "labelling" / "tools"
ITEMS_FORMAT = "specgen1b-items"
# What each theme means on the page (brief §1's wording); the keys are the instrument's, checked at build.
THEMES = {
    "structure": "wrong structure or orientation",
    "hollow": "a hollow or opening",
    "proportion": "proportions",
    "missing_part": "a named part missing",
    "floating": "floating or detached",
    "buried": "a part buried in another",
    "shape_choice": "the wrong shape for a part",
    "rotation_or_curve": "rotation or a curve",
    "viewer": "the viewer",
    "beyond_prompt": "beyond the prompt",
}


def _stage1_page() -> str:
    """Stage 1's PAGE template, read from its builder's syntax tree as data: nothing of stage 1's file runs (the
    input allowlist bans exec and compile, boundaries §5.2)."""
    tree = ast.parse((TOOLS / "build3d.py").read_text(encoding="utf-8"))
    return next(
        str(n.value.value)
        for n in tree.body
        if isinstance(n, ast.Assign)
        and getattr(n.targets[0], "id", None) == "PAGE"
        and isinstance(n.value, ast.Constant)
    )


def inside(a: Mapping[str, Any], b: Mapping[str, Any], eps: float = 1e-9) -> bool:
    """Whether part a's whole volume lies inside part b's: stage 1's ``build3d._inside``, ported line for line."""
    az = (a["min"][2], a["max"][2]) if a["t"] == "box" else tuple(a["z"])
    bz = (b["min"][2], b["max"][2]) if b["t"] == "box" else tuple(b["z"])
    if not (bz[0] - eps <= az[0] and az[1] <= bz[1] + eps):
        return False
    if b["t"] == "box":
        if a["t"] == "box":
            lo, hi = (a["min"][0], a["min"][1]), (a["max"][0], a["max"][1])
        else:
            lo, hi = (a["c"][0] - a["r"], a["c"][1] - a["r"]), (a["c"][0] + a["r"], a["c"][1] + a["r"])
        return all(b["min"][k] - eps <= lo[k] and hi[k] <= b["max"][k] + eps for k in (0, 1))
    if a["t"] == "box":
        corners = [(x, y) for x in (a["min"][0], a["max"][0]) for y in (a["min"][1], a["max"][1])]
        return all((x - b["c"][0]) ** 2 + (y - b["c"][1]) ** 2 <= (b["r"] + eps) ** 2 for x, y in corners)
    centres = ((a["c"][0] - b["c"][0]) ** 2 + (a["c"][1] - b["c"][1]) ** 2) ** 0.5
    return bool(centres + a["r"] <= b["r"] + eps)


_NOTE_AREA = (
    '        <textarea id="note" placeholder="e.g. no handle; legs float above the seat; reads as a table,'
    ' not a chair"></textarea>\n      </div>'
)


def _boxes(inst: Instrument) -> str:
    return "".join(f'<label class="fb"><input type="checkbox" value="{t}"> {THEMES[t]}</label>' for t in inst.failures)


def substitutions(label_set: str, inst: Instrument) -> list[tuple[str, str]]:
    head = json.dumps(labels.header(labels.LABELS, label_set))
    return [
        ("<title>Spec Labelling 3D</title>", f"<title>Spec Labelling 3D, stage 1b, {label_set}</title>"),
        ("<h1>Spec labelling, blind (3D)</h1>", f"<h1>Spec labelling, blind (3D): set {label_set}</h1>"),
        (
            "kbd { font: 12px",
            ".failures { margin-top: 12px; border: 1px solid var(--line); border-radius: 8px; padding: 6px 10px; }\n"
            ".failures legend { font-size: 13.5px; color: var(--muted); }\n"
            ".failures .fb { display: inline-block; margin: 2px 10px 2px 0; font-size: 13.5px; }\n"
            "kbd { font: 12px",
        ),
        (
            "      <li>Progress is also kept in this browser as you go. The saved file is what counts.</li>",
            "      <li>Progress is also kept in this browser as you go. The saved file is what counts.</li>\n"
            "      <li>Tick any of the failure boxes that apply, whatever the label; they are saved on the item's line"
            " with its label.</li>",
        ),
        (
            _NOTE_AREA,
            _NOTE_AREA + "\n"
            f'      <fieldset class="failures" id="failures"><legend>What\'s wrong (optional)</legend>{_boxes(inst)}'
            "</fieldset>",
        ),
        (
            'const KEY = "specgen-labels-v2", NOTES_KEY = "specgen-notes-v2";',
            f'const KEY = "specgen1b-labels-{label_set}", NOTES_KEY = "specgen1b-notes-{label_set}",'
            f' FAIL_KEY = "specgen1b-failures-{label_set}";\n'
            f"const FAILURES = {json.dumps(list(inst.failures))}, HEADER = {head};\nlet failures = {{}};",
        ),
        (
            "localStorage.setItem(NOTES_KEY, JSON.stringify(notes)); }",
            "localStorage.setItem(NOTES_KEY, JSON.stringify(notes));"
            " localStorage.setItem(FAIL_KEY, JSON.stringify(failures)); }",
        ),
        (
            '      if (typeof pn[it.id] === "string" && pn[it.id].trim()) notes[it.id] = pn[it.id];\n    }',
            '      if (typeof pn[it.id] === "string" && pn[it.id].trim()) notes[it.id] = pn[it.id];\n'
            '      const pf = JSON.parse(localStorage.getItem(FAIL_KEY) || "{}")[it.id];\n'
            "      if (Array.isArray(pf)) failures[it.id] = pf.filter(f => FAILURES.includes(f));\n    }",
        ),
        (
            '  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", labels[it.id] ==='
            " b.dataset.l));",
            '  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", labels[it.id] ==='
            " b.dataset.l));\n"
            '  document.querySelectorAll("#failures input").forEach(c => { c.checked = (failures[it.id] || [])'
            ".includes(c.value); });",
        ),
        (
            'noteBox.addEventListener("keydown",',
            'document.querySelectorAll("#failures input").forEach(c => c.addEventListener("change", () => {\n'
            "  const id = ITEMS[i].id;\n"
            '  failures[id] = [...document.querySelectorAll("#failures input")]'
            ".filter(x => x.checked).map(x => x.value);\n"
            "  if (!failures[id].length) delete failures[id];\n"
            "  store(); render();\n"
            "}));\n"
            'noteBox.addEventListener("keydown",',
        ),
        (
            "  const lines = ITEMS.filter(it => labels[it.id]).map(it => JSON.stringify(\n"
            "    notes[it.id] ? { id: it.id, label: labels[it.id], note: notes[it.id] } : { id: it.id, label:"
            " labels[it.id] }));",
            "  const lines = [JSON.stringify(HEADER), ...ITEMS.filter(it => labels[it.id]).map(it => {\n"
            "    const row = { id: it.id, label: labels[it.id], failures: failures[it.id] || [] };\n"
            "    if (notes[it.id]) row.note = notes[it.id];\n"
            "    return JSON.stringify(row);\n"
            "  })];",
        ),
        ("  const left = ITEMS.length - lines.length;", "  const left = ITEMS.length - (lines.length - 1);"),
        (
            "`Saved all ${lines.length}.`",
            "`Saved all ${lines.length - 1}.`",
        ),
        ("(left ? `Saved ${lines.length};", "(left ? `Saved ${lines.length - 1};"),
        (
            "      const r = JSON.parse(line);\n      if (ids.has(r.id) && LABELS.includes(r.label)) {",
            "      const r = JSON.parse(line);\n"
            '      if (r.kind === "header") {\n'
            "        if (r.format !== HEADER.format || r.version !== HEADER.version"
            " || r.label_set !== HEADER.label_set) {\n"
            "          setStatus(\"Refused: that file is another label set's, or another version's.\"); e.target.value"
            ' = ""; return;\n'
            "        }\n"
            "        continue;\n"
            "      }\n"
            "      const fs = Array.isArray(r.failures) ? r.failures : [];\n"
            "      if (ids.has(r.id) && LABELS.includes(r.label) && fs.every(f => FAILURES.includes(f))) {\n"
            "        if (fs.length) failures[r.id] = fs;",
        ),
    ]


def _items(path: Path, inst: Instrument) -> tuple[str, list[dict[str, Any]]]:
    rows = read_jsonl(path)
    if not rows:
        raise FileRefused(f"{path.name} is empty")
    head = rows[0]
    exact_keys(head, {"kind", "format", "version", "label_set"}, f"{path.name}: header")
    if head["format"] != ITEMS_FORMAT or head["version"] != labels.VERSION:
        raise FileRefused(f"{path.name}: not a version {labels.VERSION} {ITEMS_FORMAT} file")
    for row in rows[1:]:
        exact_keys(row, {"id", "prompt", "prims"}, f"{path.name}: {row.get('id')!r}")
    if set(THEMES) != set(inst.failures):
        raise FileRefused("the page's theme texts must be the instrument's failures, exactly")
    return str(head["label_set"]), rows[1:]


def build(items_path: Path, inst: Instrument | None = None) -> str:
    inst = load_instrument() if inst is None else inst
    label_set, items = _items(items_path, inst)
    page = _stage1_page()
    for old, new in substitutions(label_set, inst):
        if page.count(old) != 1:
            raise FileRefused(f"stage 1's page has {page.count(old)} copies of {old[:60]!r}; the delta needs one")
        page = page.replace(old, new)
    for it in items:  # stage 1's: in the game a later part's material wins where parts overlap
        prims = it["prims"]
        it["question"] = None
        it["gone"] = _gone(prims)
    three = (TOOLS / "three.min.js").read_text(encoding="utf-8")
    return page.replace("__THREE__", three).replace("__ITEMS__", json.dumps(items).replace("</", "<\\/"))


def _gone(prims: Sequence[Mapping[str, Any]]) -> list[list[int]]:
    """Each part lying wholly inside a later one, which the game's later-wins rule removes, as stage 1's page has it."""
    return [
        [j + 1, next(k + 1 for k in range(len(prims) - 1, j, -1) if inside(prims[j], prims[k]))]
        for j in range(len(prims))
        if any(inside(prims[j], prims[k]) for k in range(j + 1, len(prims)))
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print("usage: python -m specgen1b.labelpage <label set dir> <out.html>", file=sys.stderr)
        return 2
    html = build(Path(args[0]) / "items.jsonl")
    Path(args[1]).write_text(html, encoding="utf-8")
    print(f"labelpage: wrote {args[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
