"""Stage 1c's evolution panel page (brief §7; plan step 5; O187, O189).

Throwaway spike code, never imported by ``src/``.

The panel shows how the pipeline changes and decides nothing: its 10 prompts at seeds 0 to 2, each pipeline's panel
run side by side in stage order. Nothing on it is counted. Which arms it may show is O189's rule, stated there.

- **Which runs:** complete panel runs, re-derived on this tree (``runsets.load``), each of a closed step (O189).
- **Order:** columns by the step each pipeline enters at (``draws.R_AND_D`` order), then by pipeline name; rows in
  the panel's draw order, prompt by prompt, seed by seed.
- **The page:** stage 1's 3D page (as stage 1b's ``labelpage`` reads it), changed by exact substitutions each
  required to match once. Its solid view is stage 1's per-pixel ray caster, which holds at most 64 parts, and an
  object may have 32, so the viewer draws one column's object at a time, exactly as the labelling page does. Above it
  a strip draws every column of the row from the angled view, side by side, each through the caster (x-ray never
  applies there) at one scale for the row, with no rulers, so sizes compare; a click opens a column in the viewer. A
  sample whose scored object failed M1 has no object and its column says so; a row with no object at all can't be
  shown, so a notice names it. The labelling controls are hidden: the panel decides nothing.

Run from ``spikes/``:

    python -m specgen1c.panelpage --runs <panel run files> --out <page.html>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from specgen1b import labelpage as page_1b
from specgen1b.strict import FileRefused

from specgen1c import closed, draws, labels, runset, runsets
from specgen1c.outcomes import Outcome

STRIP_PX = 220  # each strip view's side, in pixels
_KEYS_OLD = 'const KEY = "specgen-labels-v2", NOTES_KEY = "specgen-notes-v2";\nconst LABELS = ["yes", "partly", "no"];'
_LABEL_KEYS = (
    '  if (k === "y") setLabel("yes"); else if (k === "p") setLabel("partly"); else if (k === "n")'
    ' setLabel("no");\n  else if (k === "arrowleft")'
)
_RENDER_HOOK = '    loadItem(it);\n  }\n  document.querySelectorAll(".choices button")'
_THUMBS = (
    'function renderThumbs() { ["front", "side", "top", "angled", "back"]'
    ".forEach((v, k) => thumbR[k].render(scene, orthoFor(v))); }"
)
_STRIP_JS = f"""
// The panel's strip: every column of the row from the angled view, side by side, each through the ray caster, at
// the row's largest radius so sizes compare (stage 1c's panel page, specgen1c/panelpage.py).
const stripR = new THREE.WebGLRenderer({{ antialias: true, preserveDrawingBuffer: true }});
stripR.setPixelRatio(1); stripR.setClearColor(BG); stripR.setSize({STRIP_PX}, {STRIP_PX}, false);
let stripRow = -1;
function primR(it) {{  // loadItem's radius, from the parts alone: the bounding sphere of their box, at least 0.02 m
  const b = new THREE.Box3();
  for (const p of it.prims) {{
    if (p.t === "box") {{ b.expandByPoint(new THREE.Vector3(...p.min)); b.expandByPoint(new THREE.Vector3(...p.max)); }}
    else {{
      b.expandByPoint(new THREE.Vector3(p.c[0] - p.r, p.c[1] - p.r, p.z[0]));
      b.expandByPoint(new THREE.Vector3(p.c[0] + p.r, p.c[1] + p.r, p.z[1]));
    }}
  }}
  const s = new THREE.Sphere(); b.getBoundingSphere(s); return Math.max(s.radius, 0.02);
}}
function drawStrip(r) {{
  const row = ROWS[r], el = document.getElementById("strip"), back = current, xr = xray;
  const rowR = Math.max(0.02, ...row.cols.filter(c => c.item >= 0).map(c => primR(ITEMS[c.item])));
  xray = false;  // the strip draws through the caster whatever the viewer's x-ray says
  el.innerHTML = "";
  row.cols.forEach((c, n) => {{
    const b = document.createElement("button"), cap = document.createElement("span");
    const cv = document.createElement("canvas");
    b.className = "col"; b.dataset.item = c.item; cv.width = cv.height = {STRIP_PX};
    cap.textContent = `${{n + 1}}. ${{c.step}} ${{c.name}}` + (c.item < 0 ? ": no object (M1 failed)" : "");
    b.append(cap, cv);
    if (c.item >= 0) {{
      loadItem(ITEMS[c.item]); radius = rowR; helpers.visible = false;  // one scale; no rulers at this size
      stripR.render(scene, orthoFor("angled"));
      cv.getContext("2d").drawImage(stripR.domElement, 0, 0);
      b.addEventListener("click", () => go(c.item));
    }} else b.disabled = true;
    el.appendChild(b);
  }});
  xray = xr; loadItem(back);
}}
(() => {{  // a row with no object has no item to go to: name it, so it never vanishes unseen
  const none = ROWS.filter(row => row.cols.every(c => c.item < 0)).map(row => row.label);
  if (none.length) document.getElementById("empty").textContent =
    `No pipeline made an object for ${{none.join(", ")}}: those rows have nothing to show.`;
}})();"""
STRIP = ('<div class="strip" id="strip"></div>', '<div class="empty" id="empty"></div>')  # the strip, its notice
CSS_LAST, CSS_TAIL = ".empty { color: var(--muted); font-size: 13px; }", "\n:root {"  # the panel's last rule, then
CSS_END = CSS_LAST + CSS_TAIL  # stage 1's next rule opens: a page adds its own CSS between the two
STRIP_MAIN = "".join(f"\n    {h}" for h in STRIP)  # the strip as the panel places it, under the viewer
_CSS = (
    """<style>
.counts, .bar, aside .choices, aside .notes, aside .tools, #jump, #clear { display: none !important; }
.strip { display: flex; gap: 8px; overflow-x: auto; margin: 8px 0; }
.strip .col { display: flex; flex-direction: column; align-items: center; gap: 4px; padding: 4px; flex: none;
  background: var(--panel); border: 1px solid var(--line); border-radius: 6px; font-size: 12px; color: var(--ink); }
.strip .col.cur { border: 2px solid var(--accent); }
.strip .col:disabled { opacity: 0.6; }
.strip canvas { width: 160px; height: 160px; }
"""
    + CSS_END
)


GUIDE = (
    "    <h2>The evolution panel</h2>\n"
    "    <p>Each row is one prompt at one seed. The strip shows every pipeline's object side by side, left to right"
    " by the step each pipeline enters at, in stage order, then by name, all at one scale. Click one to turn"
    " it in the viewer below.</p>\n"
    "    <p>Only steps whose labels have closed are shown (O189). Nothing here is counted or labelled: the panel"
    " shows how the pipeline changes and decides nothing.</p>"
)


def _guide(page: str) -> tuple[str, str]:
    """Stage 1's labelling guide (its first column), replaced by what the panel is."""
    a = page.index("    <h2>Is this the thing the prompt asked for?</h2>")
    b = page.index("</p>", page.index("Judge shape and parts")) + len("</p>")
    return page[a:b], GUIDE


def substitutions(page: str) -> list[tuple[str, str]]:
    saving = page[page.index("    <h2>Saving</h2>") : page.index("</ul>", page.index("    <h2>Saving</h2>")) + 5]
    return [
        ("<title>Spec Labelling 3D</title>", "<title>Stage 1c evolution panel</title>"),
        ("<h1>Spec labelling, blind (3D)</h1>", "<h1>Stage 1c evolution panel (3D): it decides nothing</h1>"),
        ("<style>" + CSS_TAIL, _CSS),  # stage 1's first rule opens: one spelling, CSS_TAIL
        _guide(page),
        (saving, ""),
        (
            '<div class="gone" id="gone"></div>',
            '<div class="gone" id="gone"></div>' + STRIP_MAIN,
        ),
        (
            _KEYS_OLD,
            'const KEY = "specgen1c-panel", NOTES_KEY = "specgen1c-panel-notes";\n'
            "const LABELS = [];\nconst ROWS = __ROWS__;",
        ),
        (_LABEL_KEYS, '  if (k === "arrowleft")'),
        ('  else if (k === "j") document.getElementById("jump").click();\n', ""),
        ('  else if (k === "u") document.getElementById("clear").click();\n', ""),
        ('  else if (k === "c") noteBox.focus();\n', ""),
        (_THUMBS, _THUMBS + _STRIP_JS),
        (
            _RENDER_HOOK,
            "    loadItem(it);\n"
            "    if (stripRow !== it.row) { stripRow = it.row; drawStrip(it.row); }\n"
            '    document.querySelectorAll("#strip .col").forEach(b => {\n'
            '      b.classList.toggle("cur", +b.dataset.item === i);\n'
            "      // Scroll the strip alone, sideways: scrollIntoView scrolls the window too.\n"
            "      if (+b.dataset.item !== i) return;\n"
            "      const s = b.parentElement, d = b.getBoundingClientRect(), r = s.getBoundingClientRect();\n"
            "      if (d.left < r.left) s.scrollLeft += d.left - r.left;\n"
            "      else if (d.right > r.right) s.scrollLeft += d.right - r.right;\n"
            "    });\n"
            '    document.getElementById("pos").textContent = `row ${it.row + 1} of ${ROWS.length}, ${it.id}`;\n'
            '  }\n  document.querySelectorAll(".choices button")',
        ),
    ]


def columns(rs: runsets.RunSet, c: closed.Closed) -> list[tuple[str, str]]:
    """Each run's (step it shows, pipeline name), in stage order; refused unless every one is a closed step's."""
    if rs.kind != runsets.PANEL:
        raise FileRefused(f"the panel page reads panel runs; these are step {rs.kind}'s batches")
    if rs.incomplete:
        raise FileRefused(f"the panel shows complete runs; these stopped short: {dict(rs.incomplete)}")
    cols = sorted(((step, name) for name, step in rs.shows.items()), key=lambda sn: (draws.R_AND_D.index(sn[0]), sn[1]))
    waiting = [f"{name} (step {step})" for step, name in cols if not c.is_closed(step)]
    if waiting:
        raise FileRefused(
            f"{', '.join(waiting)}: the labels of these steps haven't closed; their arms wait (brief §7, O189)"
        )
    for step, name in cols:
        if rs.digests[name] not in c.steps[step].pipelines:
            raise FileRefused(f"{name} (step {step}): the step closed without it, so it never shows (O189)")
    return cols


def page_data(
    rs: runsets.RunSet, cols: Sequence[tuple[str, str]], rows: Sequence[tuple[Mapping[str, Any], int]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The page's items (one per object, row by row, column by column) and its rows (each column's item, or -1)."""
    by: dict[tuple[str, str, int], Outcome] = {(o.name, o.key.prompt_id, o.key.seed): o for o in rs.outcomes}
    items: list[dict[str, Any]] = []
    out_rows: list[dict[str, Any]] = []
    for r, (row, seed) in enumerate(rows):
        row_cols = []
        for step, name in cols:
            o = by[(name, row["id"], seed)]
            k = -1
            if o.spec is not None:
                k, prims = len(items), labels.page_prims(o)
                items.append(
                    {
                        "id": f"{row['id']} s{seed} · {step} {name}",
                        "prompt": row["text"],
                        "prims": prims,
                        "question": None,
                        "gone": page_1b._gone(prims),  # noqa: SLF001 - stage 1's overlap rule
                        "row": r,
                    }
                )
            row_cols.append({"step": step, "name": name, "item": k})
        out_rows.append({"label": f"{row['id']} at seed {seed}", "prompt": row["text"], "cols": row_cols})
    return items, out_rows


def _json(v: object) -> str:
    """JSON for the page's script with every ``<`` escaped, so no text closes the script or opens a comment."""
    return json.dumps(v).replace("<", "\\u003c")


def panel_rows() -> list[tuple[Mapping[str, Any], int]]:
    """The panel's rows, its prompts at its seeds, in draw order."""
    return list(runset.draw(draws.R_AND_D[0], None, panel=True).rows)


def build(rs: runsets.RunSet, c: closed.Closed) -> str:
    cols = columns(rs, c)
    items, rows = page_data(rs, cols, panel_rows())
    return render(items, rows)


def render(
    items: Sequence[Mapping[str, Any]], rows: Sequence[Mapping[str, Any]], extra: Sequence[tuple[str, str]] = ()
) -> str:
    """The page for these items and rows: stage 1's page, the panel's substitutions, then ``extra`` (each made on
    the panel's page and required to match once), then the data filled in."""
    if not items:
        raise FileRefused("no panel sample here has an object to show")
    page = page_1b._stage1_page()  # noqa: SLF001 - stage 1's template, read as data
    try:
        subs = substitutions(page)
    except ValueError as exc:  # str.index: an anchor of the guide or the saving section is gone
        raise FileRefused(f"stage 1's page lacks an anchor the panel replaces: {exc}") from exc
    for old, new in [*subs, *extra]:
        if page.count(old) != 1:
            raise FileRefused(f"the page has {page.count(old)} copies of {old[:60]!r}; the delta needs one")
        page = page.replace(old, new)
    fill = {
        "__THREE__": (page_1b.TOOLS / "three.min.js").read_text(encoding="utf-8"),
        "__ITEMS__": _json(items),
        "__ROWS__": _json(rows),
    }
    for hole in fill:
        if page.count(hole) != 1:
            raise FileRefused(f"the panel page has {page.count(hole)} copies of {hole}; it needs one")
    # one pass, so no filled text (a prompt, say) is read as another hole
    return re.sub("|".join(fill), lambda m: fill[m.group(0)], page)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="build stage 1c's evolution panel page")
    ap.add_argument("--runs", nargs="+", required=True, help="panel run files, each of a closed step")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        paths = [Path(p) for p in args.runs]
        for p in paths:
            if not p.is_file():
                raise FileRefused(f"{p} isn't a run file")
        rs = runsets.load(paths, runsets.dev_meta(), now=runsets.current_tree(), rescore_on_this_tree=False)
        html = build(rs, closed.read_closed())
        Path(args.out).write_text(html, encoding="utf-8")
    except FileRefused as exc:
        print(f"panelpage: refused: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"panelpage: refused: a local file: {exc}", file=sys.stderr)
        return 2
    print(f"panelpage: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
