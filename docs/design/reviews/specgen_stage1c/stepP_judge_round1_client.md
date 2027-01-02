# Step P judge, round 1: Client and rendering

Reader: Client and rendering lens, on the export at `<scratchpad>/tree` (commit 520f583d) and `diff.patch`.
Stage 1's page was read from `spikes/specgen/labelling/label.html` (its title, keys and anchors match the ones the
panel's substitutions replace). I didn't run Chrome or the suites, and nothing under `spikes/specgen1b` was read. The
layout numbers below are worked out by hand from that page's CSS and `sizeMain`, and are marked as estimates.

## Findings

### SHOULD-FIX 1: `spikes/specgen1c/judgepage.py::JUDGE_JS` (`jshow`): the note box can keep the last row's note and save it under the next row

`jshow` refreshes the note box only `if (document.activeElement !== jnote)`. That guard assumes that clicking a button
moves focus off the textarea. Chrome does move focus on a click. Safari and Firefox on macOS don't: a clicked
`<button>` never takes focus there, so `jnote` stays active.

Failure scenario (Safari on the owner's Mac): on row 1, type "door floats" in the note, then click "A is better".
`judge` runs, then `jnextOpen`, `go`, `render` and `jshow`. Row 2 is now shown, but the textarea still holds "door
floats", because `jnote` is still the active element. The owner adds " and gap" for row 2. The `input` handler then
stores `"door floats and gap"` under row 2's label, and the saved `judgements.jsonl` carries row 1's note on row 2.
The same happens with "row →", "next unjudged", a strip column and the All-items grid.

The textarea is never refreshed on `blur` either, so the stale text stays until the next render with focus elsewhere.
None of the Chrome tests can see this: `test_the_judging_page_saves_judgements_...` sets `jnote.value` without
focusing it.

Fix idea (unverified): track which row the note box shows and refresh it whenever that row changes, whatever has
focus.

### SHOULD-FIX 2: `spikes/specgen1c/panelpage.py::substitutions` (`_RENDER_HOOK`): no test exercises the strip's sideways scroll

The new code replaces `scrollIntoView` with a manual `scrollLeft` adjustment. Only the "the window doesn't move" half
is tested. The "the strip scrolls sideways to the current column" half never runs in any test:

- The fixture has two columns (`BOTH`: P `p5-b3`, T1 `aa-t1`). At the test's widths, the panel's strip is two columns
  of about 170 px each in a row at least 700 px wide. Estimate: at 800 px the main column's content is about 734 px,
  and at 1280 px about 858 px. It never overflows, so both `if` branches are dead under test.
- The judging page's strip wraps (`overflow-x: visible`), so the branches are dead there by design.

Failure scenario: the sign is flipped (`s.scrollLeft -= d.left - r.left`), or `s` is taken as the wrong ancestor. With
four or more arms in a narrow window, the highlighted column then stays off-screen, and every test still passes.
"Prove a guard by deleting what it guards" can't be met for this half today. I checked the arithmetic by reading it,
and it is right as written: a column off the left gives a negative delta, a column off the right a positive one.

### NIT 1: `spikes/specgen1c/tests/test_specgen1c_pages_chrome.py::test_the_judging_page_keeps_the_viewer_tall_and_the_window_still`: "tall" is only relative to the panel

`j_height > p_height` passes as long as the judging page's viewer is any amount taller than the panel's. Estimated at
1280×720: judge about 544 px, panel about 337 px, a margin of roughly 200 px. Something else of up to about 200 px
added above the viewer would therefore pass, and the owner's complaint ("it seems to still be stretched") could come
back.

A tighter bar would hold the viewer to `sizeMain`'s window bound, with its bottom about 16 px above the window's
bottom. Unverified.

### NIT 2: `test_specgen1c_pages_chrome.py::_viewer_at_short`: the docstring overstates the test, and the panel half of the scroll check is vacuous

- **One row, not two.** The docstring says the test "moved two rows on with each row's strip drawn". Two `next`
  clicks move two items, and with two columns per row that is one row change (item 0 → 1 → 2). Only one strip
  redraw happens.
- **The panel can't show the old bug.** The docstring places the old bug at "a narrow load". With the old
  `scrollIntoView`, the panel page's strip sits above the viewer, at an estimated 160 to 370 px in an 800×600
  window, so it is already in view and the window would not scroll. The `p_scroll == 0` assertion therefore can't go
  red for the panel. The guard rests entirely on the judging page's narrow load, where the strip lies in the aside
  below the viewer.

The code is shared, so the regression is still caught. The commit's own note ("red only once the test loads narrow
first") matches this. But the comment `# and moving rows never scrolls the window` reads as if both pages are
guarded, and only one is.

## Checked and sound

- **Moving the strip.** `_MAIN_STRIP` deletes the strip and `#empty` from above the viewer, and `_CARD` re-adds them
  with the same ids inside `#judge`. The panel's `drawStrip`, `_strip_ready` and the empty-row notice find them by id,
  so they work unchanged. `render(...extra)` requires each extra anchor to match exactly once, on the panel's page.
- **Viewer sizing.** Stage 1's `sizeMain` sets the height to `min(w·3/4, innerHeight − documentTop − 16)`, at least
  280 px. Taking the strip, about 200 px, out of the main column lowers the viewer's top by that much, which is why the
  judging page's viewer is taller at short windows. A `#gone` notice still sits above the viewer, and `sizeMain`
  re-measures on every load.
- **Wide layout.** Estimated at 340 px: two 128 px columns plus padding come to about 284 px, inside the card's
  306 px content width, so they fit on one line. The sticky aside has a max-height of 100vh − 24 and `overflow: auto`.
  Estimate: at about 650 px or more of inner height, the four verdict buttons are visible without scrolling the
  aside, and "Save" may need an aside scroll at 720 px.
- **CSS collisions.** The panel's `aside .choices` and `aside .notes` hide rules don't touch `.jchoices` or the
  judging textarea. `.judge .strip` overrides the wrap, the scroll and the canvas size (220 px backing, shown at
  128 px).
- **Keys.** a, b, s, d, comma and full stop aren't used by stage 1's handler (y, p, n, arrows, x, r, 1 to 5, m, h, ?).
  The panel removes j, u and c. The judging handler ignores events from `noteBox` and `jnote`, and `jnote`'s
  `stopPropagation` keeps x, m and 1 out of the page's handler. The Chrome test holds this.
- **Wrapping `render`.** `render` is a function declaration, so reassigning it is legal, and every internal caller
  (`go`, `judgeStart`) looks it up by name.
- **Blindness on screen.** Strip captions read "1. side A" (`step: "side"`), item ids are "<row>, side A/B", and
  ITEMS run in side order, so neither the grid's order nor the `#rid` text names a pipeline.
- **The narrow-load precondition.** `assert loaded[0]` makes the test fail loudly if the pinned headless shell's
  default width ever reaches 900 px or more. It does not pass vacuously.
- **Verdict state.** A chosen verdict is shown by a "✓" and a border as well as by colour, and the current strip
  column's border gets wider as well as changing colour.

## Not checked

- Real rendering in Safari or Firefox: there is no browser run here. SHOULD-FIX 1 is reasoned from documented macOS
  focus behaviour.
- Pixel output of the strip at 128 px.

Findings: 0 BLOCKER, 2 SHOULD-FIX, 2 NIT.
