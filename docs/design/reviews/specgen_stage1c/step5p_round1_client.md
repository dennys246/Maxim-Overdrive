# Client and rendering lens: stage 1c panel page (2b8df1a)

Reader: Client and rendering. Scope: the JavaScript `panelpage.py` puts into stage 1's page (`_STRIP_JS`, the render
hook, `_CSS` and the key removals), run in headless Chrome. Method: the built page
(`scratchpad/panel/panel.html`) with `ITEMS`/`ROWS` swapped for synthetic rows (5 or 13 columns, 12 or 32 parts per
object, radii from 0.1 m to 3 m, one no-object column per row) plus an injected test script that drives the page's own
globals. The harness is `client_work/mkh.py` and `t1.js`–`t4.js` beside this report. Runs used SwiftShader (slow,
but fine for behaviour) and, for timing, the real GPU (`ANGLE Metal Renderer: Apple M2`, headless, 1400x1000).

**Summary: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT.** The core claims hold. Drawing the strip leaves the viewer as it found it,
each row is drawn at one scale, no-object columns are disabled and labelled, and the labelling keys are gone with no
errors. The problems are cost (a multi-second freeze on every row change), rows that disappear, and the strip
ignoring the x-ray and units toggles.

## What I verified holds (reproduced)

- **State after `drawStrip`:** I captured current item id, `radius`, `centre`, the caster's `uCount` and `uEps`, the
  orbit, the dims text and a hash of the main canvas, called `drawStrip(stripRow)`, and captured them again. They
  were identical (t1). `loadItem(back)` restores everything stage 1 keeps. The orbit is reset, but `render()` had
  already reset it with `loadItem(it)`, so the user loses nothing.
- **One scale per row:** I wrapped `stripR.render`. Every strip render in a row had the same `camera.top`, which is
  `rowR * 1.08` for radii 0.1 m to 3 m (t1: one value, 3.1567). Each object is centred on its own box, and the ortho
  near and far planes (2 to 6 rowR around a camera 4 rowR out) contain every object's bounding sphere.
- **64-part caster:** each column calls `loadItem` and so `loadCaster` separately, so the limit applies per object.
  32-part objects drew without error. Spec objects are capped well below 64 (`parts.py::MAX_PARTS = 12`, the engine's
  `max_primitives = 32`).
- **Disabled no-object columns:** the button is `disabled`, its caption ends ": no object (M1 failed)" (text, not
  colour alone), and clicking it does nothing (t1: `i` unchanged).
- **Keyboard:** dispatching `y p n j u c` changes nothing: no labels, no focus move, no exception. The arrow keys walk
  the items in row and column order across rows. The `cur` outline follows. Clicking a strip column goes to that item.
- **Hidden controls:** `#prev`/`#next` stay visible (`.nav` is not hidden). The hidden `#status` only loses
  storage-failure messages, which the panel has no use for. With `LABELS = []`, `restore`, the counts and the grid
  run without error.
- **WebGL contexts:** 7 in total (main, 5 thumbnails, strip). That is under Chrome's 16, and no context was lost.
  `stripR` held 1 geometry and 0 textures after many redraws, so there is no leak.

## SHOULD-FIX

**S1. `panelpage.py::_STRIP_JS` (`drawStrip`): every row change freezes the page for about 0.27 s per column, about
3.5 s at 12 columns, on an M2.** `drawStrip` runs the full `loadItem` 2N+1 times: once per column only to read
`radius`, once per column to draw, and once to restore. Each `loadItem` rebuilds the meshes and the ruler helpers
(canvas-texture sprites) and draws the main view and all 5 thumbnails. Measured on the GPU (t2, t3):

- With 12 objects, one `drawStrip` made 25 main renders, 125 thumbnail renders and only 12 strip renders, and took
  3.2–4.0 s (32 parts or 12 parts per object made no difference).
- 12 `loadItem` calls alone took 1.5–2.2 s. The 12 strip renders themselves took about 40 ms.

Failure scenario: with B3 plus each step's arms and kept pipelines, the panel reaches 10–15 columns. Every ArrowRight
that crosses into a new row (30 rows) locks the tab for 3–4 s, and longer on a weaker GPU. Stage 1's labelling page
pays one `loadItem` per move; the panel pays 2N+1.

- **Verified** (t4): the first pass can go. A row's radius computed straight from `prims` (the same box and sphere
  rule as `loadItem`) equals the pass's `rowR` exactly, which roughly halves the cost.
- **Unverified:** the draw pass could load only what the strip needs (caster, centre, helpers) and skip `drawMain` and
  `renderThumbs` until the final `loadItem(back)`.

**S2. `panelpage.py::page_data` with the page's navigation: a row where no pipeline has an object can never be shown,
and nothing says so.** Items exist only for columns with a spec. A row whose every column is -1 has no item, so no
`go(k)`, arrow key or grid button ever reaches it, and its strip, with its "no object" captions, is never drawn.
Reproduced in the author's own fixture page: `ROWS[21..23]` (one prompt at seeds 0–2) are `[-1, -1]`. The page
says "1 of 54" (items), never shows those three rows, and gives no sign that they are missing. The brief (§7) says
the panel shows its 10 prompts at seeds 0–2 prompt by prompt. "Every pipeline failed M1 on this prompt" is exactly
the change over time the panel exists to show. It vanishes silently, and later it would reappear without warning
once one arm succeeds.

**S3. `panelpage.py::_STRIP_JS` / `_RENDER_HOOK`: the strip records whichever x-ray and units state was set when its
row was entered, then ignores both toggles.** `loadItem` calls `applyXray`, which sets `caster.visible = !xray`. If
x-ray is on when the user enters a row, every strip column is drawn as translucent tessellated meshes, not through
the ray caster. That contradicts the module docstring ("each through the same caster") and draws coincident faces
with z-fighting, which the caster exists to avoid. The x-ray button and `setUnits` redraw the main view and the
thumbnails, but not the strip, so it stays in the old mode or units until the row changes. Reproduced (t1): with
x-ray on, 0 of 4 strip renders had the caster visible, and after switching units the strip canvas was byte-identical.

Failure scenario: the owner compares row 3 (entered with x-ray on) against row 4 (entered with it off), and the two
strips draw the same objects differently. **Unverified fix:** draw the strip with the caster forced on and redraw it
on the x-ray and units toggles, or leave it out of x-ray and say so in the guide.

## NIT

- **N1. `_STRIP_JS`: the strip draws each object's own ruler helpers** (axes, ticks, text sprites sized to that
  object's span), at 160 px. In the author's screenshot (`shot.png`), the rulers in the strip are unreadable specks
  and the z axis is drawn over the object (`depthTest: false`). At one row scale, a small object's labels shrink
  further. They add clutter without adding a readable scale.
- **N2. `_RENDER_HOOK`: no `scrollIntoView` for the current column.** With 10–15 columns the strip scrolls
  sideways (`overflow-x: auto`), and arrow-key navigation can move the `cur` outline off screen.
- **N3. `substitutions`: labelling wording is left on screen.** The button still reads "skip →". The guide's view
  section ends "judge the shape here". The `#gone` note and the "Closest fit" block assume a rater.
- **N4. `#pos` counts items ("1 of 54"), not rows or columns,** and the "All items" grid is a flat list of 54 dots
  with no grouping by row. Neither tells you which prompt or seed row you are on, apart from the id text.

## Notes outside the lens (for the other readers)

- The author's `checks.log` contains "Found 2 errors in 2 files (checked 54 source files)" between the two passing
  pytest runs. It looks like a mypy run with errors. I did not chase it.
- The page's script still runs in no gate (S6, open owner question). The static tests (`"drawStrip(it.row)" in page`
  and similar) would not catch S1 or S3, or a thrown error inside `drawStrip`. Nothing I found is a script error.
  Every finding above is behaviour.
