# Step P judge, delta 2: Architecture with Client and rendering

Read: `<scratchpad>/fold.patch` (44954db1..636d087c), its message, the tree at 636d087c (`spikes/specgen1c/panelpage.py`,
`judgepage.py`, `chains.py`, the three changed test modules), delta 1's reports and fold table. Stage 1b was not
read. No suite or browser was run.

## Status of delta 1's finding this lens owns

| Finding | Status (reviewer's) | From the tree |
|---|---|---|
| Arch NIT 1, the CSS tail and the strip's join copied by hand in `judgepage` | fixed | `panelpage` now defines `CSS_LAST`, `CSS_TAIL`, `CSS_END = CSS_LAST + CSS_TAIL` and `STRIP_MAIN`. The panel's own `_CSS` ends `+ CSS_END`, and its `substitutions` places the strip with `STRIP_MAIN`; the judging page's entries are `(panelpage.STRIP_MAIN, "")` and `(panelpage.CSS_END, panelpage.CSS_LAST + _CSS + panelpage.CSS_TAIL)`. `judgepage._CSS` no longer ends with `\n:root {`, and `_MAIN_STRIP` and `removesuffix` are gone. The failure delta 1 described (the panel rewrites its tail, `removesuffix` does nothing, the page gets a second `:root` opener) can't happen now: the anchor and its replacement come from the same two constants, so they change together, and a rule added after `.empty` has to go inside `CSS_LAST` or `CSS_TAIL`. Both anchors still pass through `panelpage.render`'s `count != 1` refusal. No test pins the judging page's CSS. Here that's acceptable: the fix makes the drift impossible by construction, so there is no defect left for a test to catch, and the existing judging-page browser tests (`settled_errors() == []`, the strip inside `#judge`, the viewer's height) still exercise the composed page. |

(Arch NIT 2 falls under another lens. For the record, the tree now uses `b"\xff\xfe\n"`, not `chmod(0)`.)

## New findings

### NIT 1: `panelpage.py::CSS_TAIL` and the `"<style>\n:root {"` anchor in `panelpage.py::substitutions` spell stage 1's `:root {` opener twice

The fold names `CSS_TAIL` as an exported constant: "stage 1's next rule opens". The text it stands for really
belongs to stage 1's page, and `panelpage.substitutions` anchors on it separately as the literal `"<style>\n:root {"`,
which `_CSS` (ending `+ CSS_END`) replaces. Failure scenario: someone edits `CSS_TAIL` alone (say to `"\n:root{"`, or
moves a rule after it). The anchor still matches once and nothing refuses, but the panel page loses stage 1's
`:root {` opener. Its variable block becomes stray declarations, so every `var(--...)` fails quietly in both pages,
and the judging page inherits the break. The copy predates this fold (the old `CSS_END` literal held it too). The fold
made it a public constant, though, without tying it to its anchor. Writing the anchor as `"<style>" + CSS_TAIL` gives
the one text one owner. Low severity: both copies sit in one module, eleven lines apart.

No other new defects.

## What I checked and found sound

- **Separation and size.** Moving the anchors into `panelpage` puts each anchor with the page that emits it. Every
  changed function stays under 40 code lines: `panelpage.substitutions` is about 37 by a rough count and unchanged in
  length, and `chains.report` grew three lines. The modules are 202, 284 and 360 lines.
- **`judgepage.decode`'s new branch.** `made[SIDES.index(v)]` reads the picked side's own flag. The rows `read_verdicts`
  admits always have at least one `True`, so the two branches are exclusive and cover every case: an empty side
  picked, the only side picked, a judged pick, `same` or `bad`. The new assertion indexes the `Counter` for
  `"x picked, though it made no object"`. With the branch deleted, that key reads 0 and the row reads "x better, the
  other made no object", so the test goes red, which matches the claimed mutation proof.
- **`chains.Tally.attempts` / `attempts_with`.** `update(set(a.codes))` counts each attempt once per code. `report` and
  the evidence test both read them. The pinned tuples (31 of 88 and 41 of 94; 2 of 15 and 8 of 26) match
  `O293-step-p-drops-pack-5.md` lines 25–26. No test asserts the old `- faults:` text, so the reworded report line
  breaks nothing.
- **Client.** The judging page's markup and JS are unchanged apart from the CSS assembly. The judge rules still come
  after the panel's last rule and before `:root`, the same position as before the fold, so the cascade order is
  unchanged. The strip's removal from under the viewer now uses the panel's own joined markup, and a change to
  `STRIP` moves both pages together.

Statuses: Arch NIT 1 fixed. New findings: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT.
