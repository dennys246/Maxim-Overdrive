"""Build the 3D labelling page from items.json (shapes only) and three.js r128, inlined so the page works offline."""

import json
import sys
from pathlib import Path

here = Path(__file__).parent
items = json.loads((here / "items.json").read_text(encoding="utf-8"))


def _inside(a: dict, b: dict, eps: float = 1e-9) -> bool:
    """Whether part a's whole volume lies inside part b's."""
    if a["t"] == "box":
        az, bz = (a["min"][2], a["max"][2]), (b["min"][2], b["max"][2]) if b["t"] == "box" else tuple(b["z"])
    else:
        az, bz = tuple(a["z"]), (b["min"][2], b["max"][2]) if b["t"] == "box" else tuple(b["z"])
    if not (bz[0] - eps <= az[0] and az[1] <= bz[1] + eps):
        return False
    if b["t"] == "box":
        lo, hi = (
            ((a["min"][0], a["min"][1]), (a["max"][0], a["max"][1]))
            if a["t"] == "box"
            else ((a["c"][0] - a["r"], a["c"][1] - a["r"]), (a["c"][0] + a["r"], a["c"][1] + a["r"]))
        )
        return all(b["min"][k] - eps <= lo[k] and hi[k] <= b["max"][k] + eps for k in (0, 1))
    if a["t"] == "box":
        corners = [(x, y) for x in (a["min"][0], a["max"][0]) for y in (a["min"][1], a["max"][1])]
        return all((x - b["c"][0]) ** 2 + (y - b["c"][1]) ** 2 <= (b["r"] + eps) ** 2 for x, y in corners)
    return ((a["c"][0] - b["c"][0]) ** 2 + (a["c"][1] - b["c"][1]) ** 2) ** 0.5 + a["r"] <= b["r"] + eps


for it in items:  # in the game a later part's material wins where parts overlap (imagination.py, §5.1)
    P = it["prims"]
    it["gone"] = [
        [j + 1, next(k + 1 for k in range(len(P) - 1, j, -1) if _inside(P[j], P[k]))]
        for j in range(len(P))
        if any(_inside(P[j], P[k]) for k in range(j + 1, len(P)))
    ]
three = (here / "three.min.js").read_text(encoding="utf-8")
out = Path(sys.argv[1])

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spec Labelling 3D</title>
<style>
:root {
  --bg: #f6f5f2; --panel: #ffffff; --ink: #1d1d1b; --muted: #6b6a66; --line: #dcdad4;
  --yes: #2f7d4f; --partly: #a86b12; --no: #b23a3a; --accent: #2b5fa8; --warn-bg: #fff4dc; --warn-line: #e0b34a;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #17181a; --panel: #222326; --ink: #ecebe7; --muted: #a3a29d; --line: #3a3b3f;
    --yes: #5cbf84; --partly: #e0a446; --no: #ec7a7a; --accent: #7aa7ec; --warn-bg: #3a3020; --warn-line: #b8892c;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink);
  font: 15px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
header { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
  padding: 10px 16px; border-bottom: 1px solid var(--line); background: var(--panel); }
header h1 { font-size: 16px; margin: 0; }
.counts { display: flex; gap: 14px; font-variant-numeric: tabular-nums; color: var(--muted); }
.counts b { color: var(--ink); }
.bar { height: 4px; background: var(--line); }
.bar > div { height: 100%; background: var(--accent); width: 0; }
main { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 16px; padding: 16px; max-width: 1280px;
  margin: 0 auto; }
@media (max-width: 900px) { main { grid-template-columns: minmax(0, 1fr); } }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 16px; }
.meta { display: flex; justify-content: space-between; color: var(--muted); font-variant-numeric: tabular-nums; }
.prompt { font-size: 22px; font-weight: 600; margin: 6px 0 10px; }
.fit { display: none; margin: 0 0 10px; padding: 8px 12px; border-radius: 8px; background: var(--warn-bg);
  border: 1px solid var(--warn-line); font-size: 14px; }
.fit.on { display: block; }
.gone { display: none; margin: 0 0 10px; padding: 8px 12px; border-radius: 8px; font-size: 14px;
  border: 1px solid var(--line); background: color-mix(in srgb, var(--accent) 10%, var(--panel)); }
.gone.on { display: block; }
.viewer { position: relative; border-radius: 8px; border: 1px solid var(--line); overflow: hidden; background: #f4f4f2;
  touch-action: none; }
.viewer canvas { display: block; width: 100%; cursor: grab; }
.viewer canvas:active { cursor: grabbing; }
.hover { position: absolute; left: 8px; bottom: 8px; padding: 3px 8px; border-radius: 6px; font-size: 13px;
  background: rgba(255,255,255,.9); color: #1d1d1b; border: 1px solid #ccc; pointer-events: none; display: none; }
.dims { position: absolute; right: 8px; top: 8px; padding: 3px 8px; border-radius: 6px; font-size: 12.5px;
  background: rgba(255,255,255,.9); color: #1d1d1b; border: 1px solid #ccc; font-variant-numeric: tabular-nums; }
.xr { position: absolute; left: 8px; top: 8px; padding: 3px 8px; border-radius: 6px; font-size: 12.5px;
  background: #1d1d1b; color: #fff; display: none; }
.xr.on { display: block; }
.toolbar { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.toolbar button, .nav button, .tools button, .tools label { font-size: 13.5px; padding: 6px 9px; border-radius: 7px;
  cursor: pointer; border: 1px solid var(--line); background: var(--panel); color: var(--ink); }
.toolbar button.on { border-color: var(--accent); outline: 1px solid var(--accent); }
.thumbs { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin-top: 8px; }
.thumb { border: 1px solid var(--line); border-radius: 6px; overflow: hidden; background: #f4f4f2; cursor: pointer;
  padding: 0; color: inherit; font: inherit; text-align: left; }
.thumb span { display: block; font-size: 11.5px; padding: 2px 6px; background: var(--panel); color: var(--muted); }
.thumb canvas { display: block; width: 100%; height: auto; aspect-ratio: 1; }
.choices { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }
.choices button { font-size: 16px; padding: 12px 8px; border-radius: 8px; border: 2px solid var(--line);
  background: var(--panel); color: var(--ink); cursor: pointer; }
.choices button kbd { opacity: .7; }
.choices button.on[data-l="yes"] { border-color: var(--yes); background: color-mix(in srgb, var(--yes) 18%, var(--panel)); }
.choices button.on[data-l="partly"] { border-color: var(--partly); background: color-mix(in srgb, var(--partly) 18%, var(--panel)); }
.choices button.on[data-l="no"] { border-color: var(--no); background: color-mix(in srgb, var(--no) 18%, var(--panel)); }
.choices button.on::before { content: "✓ "; }
.notes { margin-top: 12px; }
.notes label { display: block; font-size: 13.5px; color: var(--muted); margin-bottom: 4px; }
.notes textarea { width: 100%; min-height: 64px; resize: vertical; padding: 8px; border-radius: 8px;
  border: 1px solid var(--line); background: var(--panel); color: var(--ink); font: inherit; }
.notes textarea:focus { outline: 2px solid var(--accent); outline-offset: 0; }
.nav { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
aside h2 { font-size: 14px; margin: 0 0 6px; }
aside p, aside li { color: var(--muted); font-size: 13.5px; }
aside ul { padding-left: 18px; margin: 6px 0; }
aside .card + .card { margin-top: 12px; }
aside { position: sticky; top: 12px; align-self: start; max-height: calc(100vh - 24px); overflow: auto; }
@media (max-width: 900px) { aside { position: static; max-height: none; } }
.aprompt { font-weight: 600; font-size: 15px; margin-bottom: 2px; }
.trow { display: flex; gap: 8px; flex-wrap: wrap; }
.hright { display: flex; align-items: center; gap: 14px; }
.help { width: 30px; height: 30px; border-radius: 50%; border: 1px solid var(--line); background: var(--panel);
  color: var(--ink); font-weight: 700; font-size: 15px; cursor: pointer; }
.units { height: 30px; padding: 0 12px; border-radius: 15px; border: 1px solid var(--line); background: var(--panel);
  color: var(--ink); font-weight: 600; font-size: 13px; cursor: pointer; }
.help[aria-expanded="true"] { border-color: var(--accent); outline: 2px solid var(--accent); }
.guide { position: fixed; top: 54px; right: 16px; z-index: 20; width: min(760px, calc(100vw - 32px));
  max-height: calc(100vh - 70px); overflow: auto; display: grid; grid-template-columns: 1fr 1fr; gap: 18px;
  padding: 16px 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
  box-shadow: 0 10px 30px rgba(0,0,0,.25); }
.guide[hidden] { display: none; }
@media (max-width: 700px) { .guide { grid-template-columns: 1fr; } }
.guide h2 { font-size: 14px; margin: 0 0 6px; }
.guide h2 + ul { margin-top: 0; }
.guide p, .guide li { color: var(--muted); font-size: 13.5px; }
.guide ul { padding-left: 18px; margin: 6px 0 12px; }
.tools { display: flex; flex-direction: column; gap: 8px; }
.tools input { display: none; }
.status { font-size: 13px; color: var(--muted); min-height: 1.4em; }
.grid { display: flex; flex-wrap: wrap; gap: 3px; margin-top: 8px; }
.grid button { width: 22px; height: 22px; padding: 0; font-size: 10px; border-radius: 4px; cursor: pointer;
  border: 1px solid var(--line); background: var(--panel); color: var(--muted); }
.grid button.yes { background: var(--yes); color: #fff; border-color: var(--yes); }
.grid button.partly { background: var(--partly); color: #fff; border-color: var(--partly); }
.grid button.no { background: var(--no); color: #fff; border-color: var(--no); }
.grid button.cur { outline: 2px solid var(--accent); outline-offset: 1px; }
.grid button.noted { text-decoration: underline; text-decoration-thickness: 2px; font-weight: 700; }
.grid button.noted::after { content: "*"; }
.grid button.fitq { border-style: dashed; border-color: var(--warn-line); }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
kbd { font: 12px ui-monospace, Menlo, monospace; border: 1px solid var(--line); border-radius: 4px; padding: 0 4px; }
</style>
</head>
<body>
<header>
  <h1>Spec labelling, blind (3D)</h1>
  <div class="hright">
    <div class="counts">
      <span>yes <b id="c-yes">0</b></span><span>partly <b id="c-partly">0</b></span>
      <span>no <b id="c-no">0</b></span><span>left <b id="c-left">0</b></span>
    </div>
    <button id="units" class="units" title="Switch units (M)">ft · in</button>
    <button id="help" class="help" aria-expanded="false" aria-controls="guide" title="Guide (?)">?</button>
  </div>
</header>
<div class="guide" id="guide" hidden>
  <div class="gcol">
    <h2>Is this the thing the prompt asked for?</h2>
    <ul>
      <li><b>yes</b>: recognisably the object, with the parts the prompt names. You'd accept it in the game as that object.</li>
      <li><b>partly</b>: right idea, but a named part missing or wrong, proportions badly off, or the wrong material split.</li>
      <li><b>no</b>: not the object, or not recognisable.</li>
    </ul>
    <p>Only <b>yes</b> counts as good. Torn between yes and partly: partly.</p>
    <p>Items marked <b>closest fit</b> (a dashed square in the item grid) break a limit: <b>yes</b> means the closest object that fits.</p>
    <p>Judge shape and parts, not artistry. Colours are the spec's own materials; hover a part for its material and size.</p>
  </div>
  <div class="gcol">
    <h2>Reading the view</h2>
    <ul>
      <li><span class="sw" style="background:#d62728"></span><b>x</b>, <span class="sw" style="background:#2ca02c"></span><b>y</b>,
        <span class="sw" style="background:#1f63c6"></span><b>z</b> arrows start at the origin; <b>z is up</b>. Each axis is
        ruled in <span class="u-name">metres</span> (<kbd>M</kbd> or the units button switches): the labelled ticks give the distance from the origin.</li>
      <li>The fixed views between them show every face but the underside: the front and the first angled view
        miss the +y face, which the angled back view (<kbd>5</kbd>) shows. A handle or a back panel may be only there.</li>
      <li>Floor grid on the object's lowest point: <span id="u-grid">thin lines every 0.1 m, bold every 1 m</span>.</li>
      <li>Drag to turn, shift-drag or right-drag to pan, scroll to zoom. <kbd>1</kbd>–<kbd>5</kbd> snap, <kbd>R</kbd> resets.</li>
      <li><kbd>X</kbd> x-ray shows parts hidden inside others.</li>
      <li>Where parts overlap, the later part's material wins, as in the game. Hover names a part by its number.</li>
      <li>This is the exact shape. In the game it becomes 0.1–0.2 m (4–8 in) cells, so parts thinner than that won't show there; judge the shape here.</li>
    </ul>
    <h2>Saving</h2>
    <ul>
      <li>Notes are saved on each labelled item's line. A note on an item with no label isn't saved: label it too.</li>
      <li>Progress is also kept in this browser as you go. The saved file is what counts.</li>
    </ul>
    <p><kbd>?</kbd> or <kbd>H</kbd> opens and closes this guide; <kbd>Esc</kbd> closes it.</p>
  </div>
</div>
<div class="bar"><div id="bar"></div></div>
<main>
  <section class="card">
    <div class="meta"><span id="pos"></span><span id="rid"></span></div>
    <div class="prompt" id="prompt"></div>
    <div class="fit" id="fit"><b>Closest fit.</b> This prompt breaks a limit. <b>yes</b> means the closest object
      that fits, scaled down only as far as needed.</div>
    <div class="gone" id="gone"></div>
    <div class="viewer" id="viewer">
      <canvas id="main"></canvas>
      <div class="xr" id="xr">x-ray: parts are see-through</div>
      <div class="dims" id="dims"></div>
      <div class="hover" id="hover"></div>
    </div>
    <div class="toolbar">
      <button data-v="front"><kbd>1</kbd> front</button>
      <button data-v="side"><kbd>2</kbd> side</button>
      <button data-v="top"><kbd>3</kbd> top</button>
      <button data-v="angled"><kbd>4</kbd> angled</button>
      <button data-v="back"><kbd>5</kbd> angled, back</button>
      <button id="xray"><kbd>X</kbd> x-ray</button>
    </div>
    <div class="thumbs" id="thumbs">
      <button class="thumb" data-v="front"><span>front, looking +y</span><canvas></canvas></button>
      <button class="thumb" data-v="side"><span>side, looking +x</span><canvas></canvas></button>
      <button class="thumb" data-v="top"><span>top, looking down</span><canvas></canvas></button>
      <button class="thumb" data-v="angled"><span>angled, from −x −y</span><canvas></canvas></button>
      <button class="thumb" data-v="back"><span>angled, from +x +y</span><canvas></canvas></button>
    </div>
  </section>
  <aside>
    <div class="card">
      <div class="aprompt" id="aprompt"></div>
      <div class="choices">
        <button data-l="yes"><kbd>Y</kbd> yes</button>
        <button data-l="partly"><kbd>P</kbd> partly</button>
        <button data-l="no"><kbd>N</kbd> no</button>
      </div>
      <div class="notes">
        <label for="note">Notes: what's wrong, or worth a second look. <kbd>C</kbd> to type, <kbd>Esc</kbd> to leave</label>
        <textarea id="note" placeholder="e.g. no handle; legs float above the seat; reads as a table, not a chair"></textarea>
      </div>
      <div class="nav">
        <button id="prev">← back</button>
        <button id="next">skip →</button>
        <button id="jump">next unlabelled <kbd>J</kbd></button>
        <button id="clear">clear <kbd>U</kbd></button>
      </div>
    </div>
    <div class="card tools">
      <div class="trow">
        <button id="save">Save labels.jsonl</button>
        <label for="load">Load to resume</label>
        <input type="file" id="load" accept=".jsonl,.json,.txt">
      </div>
      <div class="status" id="status"></div>
    </div>
    <div class="card">
      <h2>All items</h2>
      <div class="grid" id="grid"></div>
    </div>
  </aside>
</main>
<script>__THREE__</script>
<script>
"use strict";
const ITEMS = __ITEMS__;
const KEY = "specgen-labels-v2", NOTES_KEY = "specgen-notes-v2";
const LABELS = ["yes", "partly", "no"];
let labels = {}, notes = {}, i = 0, xray = false;

// ---------- 3D ----------
// One scene per item, drawn by WebGL with a depth buffer, so the nearest surface wins at every pixel.
const BG = 0xf4f4f2;
const mainCanvas = document.getElementById("main");
const mainR = new THREE.WebGLRenderer({ canvas: mainCanvas, antialias: true, preserveDrawingBuffer: true });
mainR.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
mainR.setClearColor(BG);
const thumbCanvases = [...document.querySelectorAll(".thumb canvas")];
const thumbR = thumbCanvases.map(c => { const r = new THREE.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); r.setClearColor(BG); r.setSize(220, 220, false); return r; });

const scene = new THREE.Scene();
const hemi = new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 0.75); hemi.position.set(0, 0, 1); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 0.55); scene.add(sun); scene.add(sun.target);
const fill = new THREE.DirectionalLight(0xffffff, 0.2); scene.add(fill); scene.add(fill.target);
let parts = null, helpers = null, meshes = [];
let box = null, centre = new THREE.Vector3(), radius = 1;

const VIEWS = {  // direction from the object's centre towards the camera
  front: new THREE.Vector3(0, -1, 0), side: new THREE.Vector3(-1, 0, 0),
  top: new THREE.Vector3(0, 0, 1), angled: new THREE.Vector3(-1, -1, 1).normalize(),
  back: new THREE.Vector3(1, 1, 1).normalize(),  // the opposite corner: the +x and +y faces no other fixed view shows
};
const cam = new THREE.PerspectiveCamera(35, 4 / 3, 0.001, 1000); cam.up.set(0, 0, 1);
const orbit = { az: 0, el: 0, dist: 1, target: new THREE.Vector3() };

function disposeGroup(g) {
  if (!g) return;
  g.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); } });
  scene.remove(g);
}
function rgbHex(c) { return (c[0] << 16) | (c[1] << 8) | c[2]; }
function partMesh(p, idx) {
  let g, pos, size;
  if (p.t === "box") {
    size = [p.max[0] - p.min[0], p.max[1] - p.min[1], p.max[2] - p.min[2]];
    g = new THREE.BoxGeometry(...size);
    pos = [(p.min[0] + p.max[0]) / 2, (p.min[1] + p.max[1]) / 2, (p.min[2] + p.max[2]) / 2];
  } else {
    const h = p.z[1] - p.z[0];
    g = new THREE.CylinderGeometry(p.r, p.r, h, 40); g.rotateX(Math.PI / 2);  // three's cylinders stand on y; ours on z
    pos = [p.c[0], p.c[1], (p.z[0] + p.z[1]) / 2]; size = [2 * p.r, 2 * p.r, h];
  }
  // Tessellated meshes are drawn only in x-ray mode; the solid view is the ray caster below.
  const m = new THREE.MeshLambertMaterial({ color: rgbHex(p.rgb), polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const mesh = new THREE.Mesh(g, m); mesh.position.set(...pos);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(g, 30), new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.55 }));
  mesh.add(edges);
  mesh.userData = { kind: p.t === "box" ? "box" : "cylinder", mat: p.mat, size };
  return mesh;
}
function textSprite(text, colour, h) {
  const font = "bold 44px -apple-system, Helvetica, sans-serif";
  const m = document.createElement("canvas").getContext("2d"); m.font = font;
  const c = document.createElement("canvas"); c.width = Math.ceil(m.measureText(text).width + 16); c.height = 64;
  const x = c.getContext("2d"); x.font = font; x.textAlign = "center"; x.textBaseline = "middle";
  x.lineWidth = 8; x.strokeStyle = "#ffffff"; x.strokeText(text, c.width / 2, 34); x.fillStyle = colour; x.fillText(text, c.width / 2, 34);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false, transparent: true }));
  s.scale.set(h * c.width / 64, h, 1); s.renderOrder = 10; return s;
}
// A tick spacing that puts three to six labelled ticks along the object's longest side.
// Units are display only: every spec, the drawing and the saved file stay in metres.
const UNITS_KEY = "specgen-units-v1", IN = 0.0254;
let units = "imp";
try { const u = localStorage.getItem(UNITS_KEY); if (u === "m" || u === "imp") units = u; } catch (e) { /* default stands */ }
// A tick spacing (in metres) that puts three to six labelled ticks along the object's longest side.
function niceStep(span) {
  if (units === "m") {
    for (const s of [0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20, 50]) if (span / s <= 6) return s;
    return 100;
  }
  for (const s of [0.25, 0.5, 1, 2, 3, 6, 12, 24, 36, 60, 120, 240, 600]) if (span / (s * IN) <= 6) return s * IN;
  return 1200 * IN;
}
function fmtM(v, step) { const d = step < 0.1 ? 2 : step < 1 ? (step === 0.25 ? 2 : 1) : 0; return v.toFixed(d) + " m"; }
const FR = ["", "⅛", "¼", "⅜", "½", "⅝", "¾", "⅞"];
// A length in metres as feet and inches, to the nearest eighth of an inch.
function fmtImp(v) {
  if (v > 0 && v < IN / 16) return "<⅛ in";
  const e = Math.round(v / IN * 8), ft = Math.floor(e / 96), r = e - ft * 96, whole = Math.floor(r / 8), f = FR[r % 8];
  const inch = r === 0 ? "" : (whole ? String(whole) : "") + f + " in";
  if (!ft) return inch || "0 in";
  return ft + " ft" + (inch ? " " + inch : "");
}
function fmtLen(v, step) { return units === "m" ? (step === undefined ? v.toFixed(2) + " m" : fmtM(v, step)) : fmtImp(v); }
function fmtDims(s) {
  return units === "m" ? `${s.x.toFixed(2)} × ${s.y.toFixed(2)} × ${s.z.toFixed(2)} m` : `${fmtImp(s.x)} × ${fmtImp(s.y)} × ${fmtImp(s.z)}`;
}
function gridLines(zf, lo, hi, step, colour, opacity) {
  const pts = [];
  const x0 = Math.floor(lo.x / step) * step, x1 = Math.ceil(hi.x / step) * step;
  const y0 = Math.floor(lo.y / step) * step, y1 = Math.ceil(hi.y / step) * step;
  for (let x = x0; x <= x1 + 1e-9; x += step) pts.push(x, y0, zf, x, y1, zf);
  for (let y = y0; y <= y1 + 1e-9; y += step) pts.push(x0, y, zf, x1, y, zf);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: colour, transparent: true, opacity }));
}
function buildHelpers() {
  const h = new THREE.Group();
  const ext = new THREE.Vector3(); box.getSize(ext);
  const span = Math.max(ext.x, ext.y, ext.z, 0.05);
  const pad = Math.max(0.1, span * 0.25);
  const lo = new THREE.Vector3(Math.min(box.min.x, 0) - pad, Math.min(box.min.y, 0) - pad, 0);
  const hi = new THREE.Vector3(Math.max(box.max.x, 0) + pad, Math.max(box.max.y, 0) + pad, 0);
  const zf = box.min.z - 1e-4;
  const [minor, major] = units === "m" ? (span > 6 ? [0.5, 1] : [0.1, 1]) : (span > 6 ? [12 * IN, 120 * IN] : [3 * IN, 12 * IN]);
  h.add(gridLines(zf, lo, hi, minor, 0x9a9a9a, 0.35));
  h.add(gridLines(zf, lo, hi, major, 0x555555, 0.8));
  // Each axis is a ruler (in the chosen units) from the origin, long enough to pass the object's far side on that axis.
  const step = niceStep(span), tick = step * 0.22, txt = step * 0.3, head = step * 0.45;
  const far = [box.max.x, box.max.y, box.max.z];
  // where each axis's ticks and labels stand off to: away from the object, outside its footprint
  const out = [new THREE.Vector3(0, -1, 0), new THREE.Vector3(-1, 0, 0), new THREE.Vector3(-1, 1, 0).normalize()];  // z: sideways in the front, side and angled views
  const axes = [["x", 0xd62728, "#d62728", [1, 0, 0]], ["y", 0x2ca02c, "#2ca02c", [0, 1, 0]], ["z", 0x1f63c6, "#1f63c6", [0, 0, 1]]];
  axes.forEach(([name, hex, css, d], k) => {
    const dir = new THREE.Vector3(...d);
    const n = Math.max(1, Math.ceil(far[k] / step - 1e-9));
    const L = n * step + head * 1.2;
    const a = new THREE.ArrowHelper(dir, new THREE.Vector3(0, 0, 0), L, hex, head, head * 0.45);
    a.line.material.depthTest = false; a.cone.material.depthTest = false; a.renderOrder = 9; a.line.renderOrder = 9; a.cone.renderOrder = 9;
    h.add(a);
    const pts = [];
    for (let t = 1; t <= n; t++) {
      const p = dir.clone().multiplyScalar(t * step);
      const q = p.clone().addScaledVector(out[k], tick);
      pts.push(p.x, p.y, p.z, q.x, q.y, q.z);
      const lab = textSprite(fmtLen(t * step, step), css, txt);
      lab.position.copy(p).addScaledVector(out[k], tick + txt * 1.6);
      h.add(lab);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    const ticks = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: hex, depthTest: false }));
    ticks.renderOrder = 9; h.add(ticks);
    const s = textSprite(name === "z" ? "z ↑" : "+" + name, css, txt * 1.4);
    s.position.copy(dir.clone().multiplyScalar(L + txt * 1.2)); h.add(s);
  });
  const o = textSprite("0", "#444444", txt); o.position.set(-txt * 0.9, -txt * 0.9, 0); h.add(o);
  return h;
}

// ---------- the ray caster: the solid view ----------
// One full-screen quad whose fragment shader casts each pixel's ray against every part exactly (boxes and true
// cylinders). The nearest entry wins; on a tie the later part wins, as the game gives it the cells
// (imagination.py, §5.1). The depth buffer can't promise that tie-break (flush faces z-fight), so it isn't asked to.
const MAXP = 64;
const casterMat = new THREE.ShaderMaterial({
  uniforms: {
    uInvVP: { value: new THREE.Matrix4() }, uVP: { value: new THREE.Matrix4() }, uCount: { value: 0 },
    uA: { value: Array.from({ length: MAXP }, () => new THREE.Vector4()) },
    uB: { value: Array.from({ length: MAXP }, () => new THREE.Vector4()) },
    uC: { value: Array.from({ length: MAXP }, () => new THREE.Vector4()) },
    uEps: { value: 1e-6 }, uPixO: { value: 0 }, uPixA: { value: 0 }, uId: { value: 0 },
  },
  vertexShader: `varying vec2 vNdc; void main() { vNdc = position.xy; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
  fragmentShader: `
    uniform mat4 uInvVP; uniform mat4 uVP; uniform int uCount;
    uniform vec4 uA[${MAXP}]; uniform vec4 uB[${MAXP}]; uniform vec4 uC[${MAXP}];
    uniform float uEps; uniform float uPixO; uniform float uPixA; uniform float uId;
    varying vec2 vNdc;
    vec3 safe3(vec3 d) { vec3 s = sign(d) + vec3(equal(d, vec3(0.0))); return s * max(abs(d), vec3(1e-12)); }
    float safe1(float d) { return (d < 0.0 ? -1.0 : 1.0) * max(abs(d), 1e-12); }
    void main() {
      vec4 n4 = uInvVP * vec4(vNdc, -1.0, 1.0); vec4 f4 = uInvVP * vec4(vNdc, 1.0, 1.0);
      vec3 ro = n4.xyz / n4.w; vec3 rd = normalize(f4.xyz / f4.w - ro);
      float best = 1e30; int hit = -1; vec3 bn = vec3(0.0); float edge = 1e30;
      for (int i = 0; i < ${MAXP}; i++) {
        if (i >= uCount) break;
        vec4 a = uA[i]; vec4 b = uB[i]; vec4 c = uC[i];
        float tE; float tX; vec3 n; float ed;
        if (c.w < 0.5) {
          vec3 inv = 1.0 / safe3(rd); vec3 t0 = (a.xyz - ro) * inv; vec3 t1 = (b.xyz - ro) * inv;
          vec3 tn = min(t0, t1); vec3 tf = max(t0, t1);
          tE = max(max(tn.x, tn.y), tn.z); tX = min(min(tf.x, tf.y), tf.z);
          if (tE > tX || tE <= 0.0) continue;
          vec3 p = ro + rd * tE; vec3 lo = p - a.xyz; vec3 hi = b.xyz - p;
          if (tE == tn.x) { n = vec3(-sign(rd.x), 0.0, 0.0); ed = min(min(lo.y, hi.y), min(lo.z, hi.z)); }
          else if (tE == tn.y) { n = vec3(0.0, -sign(rd.y), 0.0); ed = min(min(lo.x, hi.x), min(lo.z, hi.z)); }
          else { n = vec3(0.0, 0.0, -sign(rd.z)); ed = min(min(lo.x, hi.x), min(lo.y, hi.y)); }
        } else {
          vec2 o = ro.xy - a.xy; float A = dot(rd.xy, rd.xy); float B = 2.0 * dot(o, rd.xy); float C = dot(o, o) - a.z * a.z;
          float s0; float s1;
          if (A < 1e-14) { if (C > 0.0) continue; s0 = -1e30; s1 = 1e30; }
          else { float D = B * B - 4.0 * A * C; if (D < 0.0) continue; float q = sqrt(D); s0 = (-B - q) / (2.0 * A); s1 = (-B + q) / (2.0 * A); }
          float iz = 1.0 / safe1(rd.z); float z0 = (b.x - ro.z) * iz; float z1 = (b.y - ro.z) * iz;
          float zn = min(z0, z1); float zf = max(z0, z1);
          tE = max(s0, zn); tX = min(s1, zf);
          if (tE > tX || tE <= 0.0) continue;
          vec3 p = ro + rd * tE;
          if (zn >= s0) { n = vec3(0.0, 0.0, -sign(rd.z)); ed = a.z - length(p.xy - a.xy); }
          else { n = normalize(vec3(p.xy - a.xy, 0.0)); ed = min(p.z - b.x, b.y - p.z); }
        }
        if (tE <= best + uEps) { best = tE; hit = i; bn = n; edge = ed; }
      }
      if (hit < 0) discard;
      vec3 p = ro + rd * best;
      vec4 clip = uVP * vec4(p, 1.0);
      gl_FragDepthEXT = 0.5 * (clip.z / clip.w) + 0.5;
      if (uId > 0.5) { gl_FragColor = vec4(float(hit + 1) / 255.0, 128.0 / 255.0, 0.0, 1.0); return; }
      vec3 base = vec3(0.0);
      for (int i = 0; i < ${MAXP}; i++) { if (i == hit) { base = uC[i].rgb; break; } }
      vec3 sunD = normalize(vec3(-0.5, -1.0, 1.6)); vec3 fillD = normalize(vec3(1.0, 0.6, 0.4));
      float light = mix(0.40, 0.75, 0.5 + 0.5 * bn.z) + 0.55 * max(dot(bn, sunD), 0.0) + 0.2 * max(dot(bn, fillD), 0.0);
      vec3 col = base * light;
      float pix = uPixO + best * uPixA;
      if (edge < 0.9 * pix) col *= 0.35;
      gl_FragColor = vec4(min(col, vec3(1.0)), 1.0);
    }`,
  depthTest: true, depthWrite: true,
});
casterMat.extensions.fragDepth = true;
const caster = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), casterMat);
caster.frustumCulled = false;
const _sz = new THREE.Vector2();
caster.onBeforeRender = (renderer, _scene, camera) => {
  const u = casterMat.uniforms;
  u.uInvVP.value.multiplyMatrices(camera.matrixWorld, camera.projectionMatrixInverse);
  u.uVP.value.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  renderer.getDrawingBufferSize(_sz);
  if (camera.isOrthographicCamera) { u.uPixO.value = (camera.top - camera.bottom) / camera.zoom / _sz.y; u.uPixA.value = 0; }
  else { u.uPixO.value = 0; u.uPixA.value = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / _sz.y; }
};
scene.add(caster);
function loadCaster(prims) {
  if (prims.length > MAXP) throw new Error(`more than ${MAXP} parts`);
  const u = casterMat.uniforms; u.uCount.value = prims.length;
  prims.forEach((p, k) => {
    if (p.t === "box") { u.uA.value[k].set(p.min[0], p.min[1], p.min[2], 0); u.uB.value[k].set(p.max[0], p.max[1], p.max[2], 0); }
    else { u.uA.value[k].set(p.c[0], p.c[1], p.r, 0); u.uB.value[k].set(p.z[0], p.z[1], 0, 0); }
    u.uC.value[k].set(p.rgb[0] / 255, p.rgb[1] / 255, p.rgb[2] / 255, p.t === "box" ? 0 : 1);
  });
  u.uEps.value = 1e-6 * Math.max(radius, 0.01);
}
// The same cast on the CPU, for hover: the part a ray meets first, the later part on a tie.
function castJS(prims, o, d) {
  let best = Infinity, hit = -1;
  const eps = 1e-6 * Math.max(radius, 0.01);
  prims.forEach((p, k) => {
    let tE, tX;
    if (p.t === "box") {
      tE = -Infinity; tX = Infinity;
      for (let a = 0; a < 3; a++) {
        const da = Math.abs(d[a]) < 1e-12 ? 1e-12 : d[a];
        const t0 = (p.min[a] - o[a]) / da, t1 = (p.max[a] - o[a]) / da;
        tE = Math.max(tE, Math.min(t0, t1)); tX = Math.min(tX, Math.max(t0, t1));
      }
    } else {
      const ox = o[0] - p.c[0], oy = o[1] - p.c[1], A = d[0] * d[0] + d[1] * d[1], B = 2 * (ox * d[0] + oy * d[1]), C = ox * ox + oy * oy - p.r * p.r;
      let s0, s1;
      if (A < 1e-14) { if (C > 0) return; s0 = -Infinity; s1 = Infinity; }
      else { const D = B * B - 4 * A * C; if (D < 0) return; const q = Math.sqrt(D); s0 = (-B - q) / (2 * A); s1 = (-B + q) / (2 * A); }
      const dz = Math.abs(d[2]) < 1e-12 ? 1e-12 : d[2], z0 = (p.z[0] - o[2]) / dz, z1 = (p.z[1] - o[2]) / dz;
      tE = Math.max(s0, Math.min(z0, z1)); tX = Math.min(s1, Math.max(z0, z1));
    }
    if (tE > tX || tE <= 0) return;
    if (tE <= best + eps) { best = tE; hit = k; }
  });
  return hit;
}
let current = null;
function loadItem(it) {
  current = it;
  disposeGroup(parts); disposeGroup(helpers);
  parts = new THREE.Group(); meshes = it.prims.map(partMesh); meshes.forEach(m => parts.add(m)); scene.add(parts);
  box = new THREE.Box3();
  for (const p of it.prims) {
    if (p.t === "box") { box.expandByPoint(new THREE.Vector3(...p.min)); box.expandByPoint(new THREE.Vector3(...p.max)); }
    else { box.expandByPoint(new THREE.Vector3(p.c[0] - p.r, p.c[1] - p.r, p.z[0])); box.expandByPoint(new THREE.Vector3(p.c[0] + p.r, p.c[1] + p.r, p.z[1])); }
  }
  box.getCenter(centre);
  const sph = new THREE.Sphere(); box.getBoundingSphere(sph); radius = Math.max(sph.radius, 0.02);
  helpers = buildHelpers(); scene.add(helpers);
  loadCaster(it.prims);
  sun.position.copy(centre).add(new THREE.Vector3(-0.5, -1, 1.6).multiplyScalar(radius * 4)); sun.target.position.copy(centre);
  fill.position.copy(centre).add(new THREE.Vector3(1, 0.6, 0.4).multiplyScalar(radius * 4)); fill.target.position.copy(centre);
  const s = new THREE.Vector3(); box.getSize(s);
  document.getElementById("dims").textContent = `${fmtDims(s)} (x × y × z), ${it.prims.length} part${it.prims.length === 1 ? "" : "s"}`;
  applyXray(); snap("angled"); renderThumbs();
}
function applyXray() {
  for (const m of meshes) { m.material.transparent = true; m.material.opacity = 0.3; m.material.depthWrite = false; m.material.needsUpdate = true; }
  parts.visible = xray; caster.visible = !xray;
  document.getElementById("xr").classList.toggle("on", xray);
  document.getElementById("xray").classList.toggle("on", xray);
}
function placeMain() {
  const ce = Math.cos(orbit.el);
  cam.position.set(orbit.target.x + orbit.dist * ce * Math.cos(orbit.az), orbit.target.y + orbit.dist * ce * Math.sin(orbit.az),
    orbit.target.z + orbit.dist * Math.sin(orbit.el));
  cam.near = Math.max(orbit.dist / 20, 1e-5);  // a near plane far from zero keeps depth precise cam.far = orbit.dist + radius * 20; cam.updateProjectionMatrix();
  cam.lookAt(orbit.target);
}
function snap(v) {
  const d = VIEWS[v];
  orbit.target.copy(centre);
  orbit.el = Math.asin(Math.max(-1, Math.min(1, d.z)));
  if (v === "top") { orbit.el = Math.PI / 2 - 1e-4; orbit.az = -Math.PI / 2; } else orbit.az = Math.atan2(d.y, d.x);
  orbit.dist = radius / Math.sin(THREE.MathUtils.degToRad(cam.fov / 2)) * 1.08;
  document.querySelectorAll(".toolbar button[data-v]").forEach(b => b.classList.toggle("on", b.dataset.v === v));
  drawMain();
}
function sizeMain() {
  const w = mainCanvas.clientWidth || 640;
  const top = mainCanvas.getBoundingClientRect().top + window.scrollY;
  const h = Math.round(Math.max(280, Math.min(w * 3 / 4, window.innerHeight - top - 16)));
  if (mainCanvas.style.height !== h + "px") mainCanvas.style.height = h + "px";
  const pr = mainR.getPixelRatio();
  if (mainCanvas.width !== Math.round(w * pr) || mainCanvas.height !== Math.round(h * pr)) mainR.setSize(w, h, false);
  cam.aspect = w / h;
}
function drawMain() { sizeMain(); placeMain(); mainR.render(scene, cam); }
function orthoFor(v) {
  const d = VIEWS[v], r = radius * 1.08;
  const c = new THREE.OrthographicCamera(-r, r, r, -r, radius * 2, radius * 6);
  c.up.set(...(v === "top" ? [0, 1, 0] : [0, 0, 1]));
  c.position.copy(centre).add(d.clone().multiplyScalar(radius * 4)); c.lookAt(centre); c.updateProjectionMatrix();
  return c;
}
function renderThumbs() { ["front", "side", "top", "angled", "back"].forEach((v, k) => thumbR[k].render(scene, orthoFor(v))); }

// orbit controls: drag turns about the target, shift- or right-drag pans, wheel zooms
let drag = null;
mainCanvas.addEventListener("contextmenu", e => e.preventDefault());
mainCanvas.addEventListener("pointerdown", e => {
  mainCanvas.setPointerCapture(e.pointerId);
  drag = { x: e.clientX, y: e.clientY, pan: e.shiftKey || e.button === 2 };
  document.querySelectorAll(".toolbar button[data-v]").forEach(b => b.classList.remove("on"));
});
mainCanvas.addEventListener("pointermove", e => {
  if (!drag) { hover(e); return; }
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY;
  if (drag.pan) {
    const k = orbit.dist * 0.0018, right = new THREE.Vector3(), up = new THREE.Vector3();
    cam.matrixWorld.extractBasis(right, up, new THREE.Vector3());
    orbit.target.addScaledVector(right, -dx * k).addScaledVector(up, dy * k);
  } else {
    orbit.az -= dx * 0.01;
    orbit.el = Math.max(-Math.PI / 2 + 1e-3, Math.min(Math.PI / 2 - 1e-4, orbit.el + dy * 0.01));
  }
  drawMain();
});
mainCanvas.addEventListener("pointerup", () => { drag = null; });
mainCanvas.addEventListener("pointerleave", () => { document.getElementById("hover").style.display = "none"; });
mainCanvas.addEventListener("wheel", e => {
  e.preventDefault();
  orbit.dist = Math.max(radius * 0.05, Math.min(radius * 30, orbit.dist * Math.exp(e.deltaY * 0.0012)));
  drawMain();
}, { passive: false });
const ray = new THREE.Raycaster();
function hover(e) {
  const r = mainCanvas.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), cam);
  const o = ray.ray.origin, d = ray.ray.direction;
  const j = castJS(current.prims, [o.x, o.y, o.z], [d.x, d.y, d.z]);
  const el = document.getElementById("hover");
  if (j < 0) { el.style.display = "none"; return; }
  const u = meshes[j].userData, k = j + 1;
  el.textContent = `part ${k}: ${u.kind}, ${u.mat}, ${units === "m" ? u.size.map(v => v.toFixed(3)).join(" × ") + " m" : u.size.map(fmtImp).join(" × ")}`;
  el.style.display = "block";
}
window.addEventListener("resize", () => drawMain());
document.querySelectorAll("[data-v]").forEach(b => b.addEventListener("click", () => snap(b.dataset.v)));
document.getElementById("xray").onclick = () => { xray = !xray; applyXray(); drawMain(); renderThumbs(); };

// ---------- labels ----------
function store() {
  try { localStorage.setItem(KEY, JSON.stringify(labels)); localStorage.setItem(NOTES_KEY, JSON.stringify(notes)); }
  catch (e) { setStatus("Browser storage unavailable: save the file often."); }
}
function restore() {
  try {
    const pl = JSON.parse(localStorage.getItem(KEY) || "{}"), pn = JSON.parse(localStorage.getItem(NOTES_KEY) || "{}");
    for (const it of ITEMS) {
      if (LABELS.includes(pl[it.id])) labels[it.id] = pl[it.id];
      if (typeof pn[it.id] === "string" && pn[it.id].trim()) notes[it.id] = pn[it.id];
    }
  } catch (e) { setStatus("Couldn't read this browser's saved progress; starting empty."); }
}
function setStatus(t) { document.getElementById("status").textContent = t; }
const grid = document.getElementById("grid");
ITEMS.forEach((it, k) => {
  const b = document.createElement("button"); b.title = it.id + (it.question ? " (closest fit)" : ""); b.textContent = "·";
  b.addEventListener("click", () => go(k)); grid.appendChild(b);
});
const noteBox = document.getElementById("note");
let shown = -1;
function go(k) { i = k; render(); }
function render() {
  const it = ITEMS[i];
  if (shown !== i) {
    shown = i;
    document.getElementById("pos").textContent = `${i + 1} of ${ITEMS.length}`;
    document.getElementById("rid").textContent = it.id;
    document.getElementById("prompt").textContent = it.prompt;
    document.getElementById("aprompt").textContent = it.prompt;
    document.getElementById("fit").classList.toggle("on", !!it.question);
    const gone = document.getElementById("gone");
    gone.classList.toggle("on", it.gone.length > 0);
    gone.innerHTML = it.gone.length ? "<b>In the game, " + it.gone.map(([a, b]) =>
      `part ${a} (${it.prims[a - 1].mat}) lies wholly inside the later part ${b} (${it.prims[b - 1].mat})`).join("; ")
      + ".</b> A later part's material wins where parts overlap, so " + (it.gone.length === 1 ? "that part doesn't" : "those parts don't")
      + " exist there. <kbd>X</kbd> x-ray shows them." : "";
    noteBox.value = notes[it.id] || "";
    document.getElementById("hover").style.display = "none";
    loadItem(it);
  }
  document.querySelectorAll(".choices button").forEach(b => b.classList.toggle("on", labels[it.id] === b.dataset.l));
  const n = { yes: 0, partly: 0, no: 0 };
  for (const v of Object.values(labels)) n[v]++;
  const done = n.yes + n.partly + n.no;
  for (const l of LABELS) document.getElementById("c-" + l).textContent = n[l];
  document.getElementById("c-left").textContent = ITEMS.length - done;
  document.getElementById("bar").style.width = (100 * done / ITEMS.length) + "%";
  [...grid.children].forEach((b, k) => {
    const id = ITEMS[k].id, v = labels[id];
    b.className = (v || "") + (k === i ? " cur" : "") + (notes[id] ? " noted" : "") + (ITEMS[k].question ? " fitq" : "");
    b.textContent = v ? v[0].toUpperCase() : "·";
  });
}
function nextUnlabelled() {
  for (let s = 1; s <= ITEMS.length; s++) { const k = (i + s) % ITEMS.length; if (!labels[ITEMS[k].id]) { i = k; return true; } }
  return false;
}
function setLabel(l) {
  labels[ITEMS[i].id] = l; store();
  if (!nextUnlabelled()) setStatus("Every item is labelled. Save the file.");
  render();
}
document.querySelectorAll(".choices button").forEach(b => b.addEventListener("click", () => setLabel(b.dataset.l)));
document.getElementById("prev").onclick = () => go((i - 1 + ITEMS.length) % ITEMS.length);
document.getElementById("next").onclick = () => go((i + 1) % ITEMS.length);
document.getElementById("jump").onclick = () => { if (!nextUnlabelled()) setStatus("Nothing left unlabelled."); render(); };
document.getElementById("clear").onclick = () => { delete labels[ITEMS[i].id]; store(); render(); };
noteBox.addEventListener("input", () => {
  const id = ITEMS[i].id, t = noteBox.value;
  if (t.trim()) notes[id] = t; else delete notes[id];
  store(); render();
});
noteBox.addEventListener("keydown", e => { if (e.key === "Escape") { noteBox.blur(); e.preventDefault(); } });
const unitsBtn = document.getElementById("units");
function showUnits() {
  unitsBtn.textContent = units === "m" ? "metres" : "ft · in";
  unitsBtn.title = "Units: " + (units === "m" ? "metres" : "feet and inches") + ". Click or press M to switch.";
  document.querySelectorAll(".u-name").forEach(e => { e.textContent = units === "m" ? "metres" : "feet and inches"; });
  document.getElementById("u-grid").textContent = units === "m"
    ? "thin lines every 0.1 m, bold every 1 m (every 0.5 m and 1 m on objects over 6 m)"
    : "thin lines every 3 in, bold every foot (every foot and 10 ft on objects over 6 m)";
}
function setUnits(u) {
  units = u;
  try { localStorage.setItem(UNITS_KEY, u); } catch (e) { setStatus("Browser storage unavailable: the units choice won't be remembered."); }
  showUnits(); disposeGroup(helpers); helpers = buildHelpers(); scene.add(helpers);
  const s = new THREE.Vector3(); box.getSize(s);
  document.getElementById("dims").textContent = `${fmtDims(s)} (x × y × z), ${current.prims.length} part${current.prims.length === 1 ? "" : "s"}`;
  document.getElementById("hover").style.display = "none";
  drawMain(); renderThumbs();
}
unitsBtn.addEventListener("click", () => setUnits(units === "m" ? "imp" : "m"));
showUnits();
const guide = document.getElementById("guide"), helpBtn = document.getElementById("help");
function showGuide(on) { guide.hidden = !on; helpBtn.setAttribute("aria-expanded", String(on)); }
helpBtn.addEventListener("click", e => { e.stopPropagation(); showGuide(guide.hidden); });
document.addEventListener("click", e => { if (!guide.hidden && !guide.contains(e.target)) showGuide(false); });
document.addEventListener("keydown", e => {
  if (e.metaKey || e.ctrlKey || e.altKey || e.target === noteBox) return;
  if (e.key === "?" || e.key.toLowerCase() === "h") { showGuide(guide.hidden); e.preventDefault(); return; }
  if (e.key === "Escape" && !guide.hidden) { showGuide(false); e.preventDefault(); return; }
  const k = e.key.toLowerCase();
  if (k === "y") setLabel("yes"); else if (k === "p") setLabel("partly"); else if (k === "n") setLabel("no");
  else if (k === "arrowleft") document.getElementById("prev").click();
  else if (k === "arrowright") document.getElementById("next").click();
  else if (k === "j") document.getElementById("jump").click();
  else if (k === "u") document.getElementById("clear").click();
  else if (k === "c") noteBox.focus();
  else if (k === "x") document.getElementById("xray").click();
  else if (k === "r" || k === "4") snap("angled");
  else if (k === "1") snap("front"); else if (k === "2") snap("side"); else if (k === "3") snap("top");
  else if (k === "5") snap("back");
  else if (k === "m") setUnits(units === "m" ? "imp" : "m");
  else return;
  e.preventDefault();
});
document.getElementById("save").onclick = () => {
  const lines = ITEMS.filter(it => labels[it.id]).map(it => JSON.stringify(
    notes[it.id] ? { id: it.id, label: labels[it.id], note: notes[it.id] } : { id: it.id, label: labels[it.id] }));
  const orphans = ITEMS.filter(it => notes[it.id] && !labels[it.id]).length;
  const blob = new Blob([lines.join("\n") + (lines.length ? "\n" : "")], { type: "application/x-ndjson" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "labels.jsonl"; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  const left = ITEMS.length - lines.length;
  setStatus((left ? `Saved ${lines.length}; ${left} still unlabelled.` : `Saved all ${lines.length}.`)
    + (orphans ? ` ${orphans} note(s) on unlabelled items were NOT saved: label those items.` : ""));
};
document.getElementById("load").onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  const ids = new Set(ITEMS.map(it => it.id));
  let ok = 0, bad = 0;
  for (const line of (await f.text()).split("\n")) {
    if (!line.trim()) continue;
    try {
      const r = JSON.parse(line);
      if (ids.has(r.id) && LABELS.includes(r.label)) {
        labels[r.id] = r.label; ok++;
        if (typeof r.note === "string" && r.note.trim()) notes[r.id] = r.note;
      } else bad++;
    } catch (err) { bad++; }
  }
  store(); nextUnlabelled(); shown = -1; render();
  setStatus(`Loaded ${ok} label(s)` + (bad ? `; ${bad} line(s) refused (unknown id or label).` : "."));
  e.target.value = "";
};
restore();
if (labels[ITEMS[0].id]) nextUnlabelled();
render();
</script>
</body>
</html>
"""

html = PAGE.replace("__THREE__", three).replace("__ITEMS__", json.dumps(items).replace("</", "<\\/"))
out.write_text(html, encoding="utf-8")
print(out, len(items), out.stat().st_size)
