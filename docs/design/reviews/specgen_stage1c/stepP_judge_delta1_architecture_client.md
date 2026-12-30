# Step P judge, delta 1: Architecture, plus Client and rendering

Read: `<scratchpad>/fold.patch` (520f583d..7a1876e4), `fold-msg.txt`, `merge-index.patch`, and the tree at 44954db1
(`spikes/specgen1c/judgepage.py`, `panelpage.py`, `labelpage.py`, the four changed test modules). Stage 1b was read
only through how stage 1c calls it. No suite or browser was run.

## Status of round 1's Architecture and Client findings

| Finding | Status (reviewer's) | From the tree |
|---|---|---|
| Arch S1, a second JSONL reader and line writer | fixed | `read_verdicts` now reads with `specgen1b.strict.read_jsonl` and checks rows with `exact_keys(..., optional={"note"})`; `_strict_json` and the hand UTF-8 path are gone. The page's `jline` is `labelpage.LINE` with `const line = ` renamed by `_jline`, which refuses unless that text occurs once. The escape is byte-equivalent to the old hand copy (same three characters, same `\u` form). The refusal tests now match stage 1b's reader's messages. The header stays a dict-equality check with no `kind`; that is stricter than `exact_keys` and changing it would orphan the owner's file, so I don't count it against the fold. |
| Arch S2, the row label built twice | fixed | `blind_order` takes `page_row["label"]` from `panelpage.page_data` (zipped `strict=True`), and `build` now calls `page_data` before `blind_order`. `made` comes from the same rows' `item >= 0`, the same test the page's `JROWS` applies. The evidence test pins the digest to the owner's header, so either label source drifting goes red. |
| Arch N1, private anchors copied by hand | fixed (residual, see new NIT 1) | `panelpage.STRIP` and `CSS_END` are exported and used by both pages. |
| Arch N2, "stage 1's page" in a delta's refusal | fixed | `render` says "the page". |
| Arch N3, `row={}` placeholder in `chains.chain` | deferred | Reason holds: the `alone` branch ignores the row and T2/T3 are refused first. Trigger: `rescore`'s `alone` path reading the row. |
| Arch N4, the digest doesn't cover the runs | deferred | Docstring now says to keep the runs beside the file; the evidence test pins today's pair and tally. Trigger: a second judging round (format version 2 carrying the runs' digests). |
| Arch N5, `chains.main` lacks an `OSError` catch | rejected | The run reader refuses an unreadable file itself; `test_the_tool_reports_each_run...` shows a mode-0 file gives exit 2 and "not a readable", no traceback. (See new NIT 2 on that test.) |
| Client S1, the note box keeps the last row's note | fixed | `jshow` refreshes when `r !== jshown`, whatever has focus, and records `jshown`. `test_a_new_row_shows_its_own_note_while_the_note_box_keeps_focus` focuses `jnote`, types, calls `judge('A')` without a click, asserts focus is still on the box and the row changed (so the case is reached), then that the box is empty. Under the old rule the box would still read "row one only": the test can fail. |
| Client S2, the strip's sideways scroll never ran | fixed | `test_the_panel_strip_scrolls_itself_sideways_to_the_column_shown` narrows the strip to 120 px (under one ~170 px column), goes to column 2 then column 1, and asserts `scrollLeft > 0` with the right edges flush, then `scrollLeft == 0` with the left edges flush, and `scrollY == 0`. A flipped sign clamps `scrollLeft` at 0 on the right move (red); deleting the scroll gives `scrollLeft == 0` (red). `.cur`'s border change is applied before the measurement in the same callback, so the flush-edge checks are sound. |
| Client N1, "taller" relative only | fixed | `j_height - p_height >= 150` against a measured ~190 px. A round-number bar, but it now catches anything over ~40 px added above the viewer. |
| Client N2, "two rows on"; vacuous panel half | fixed | Docstring says "two items on". The panel half of the window check is still weak in that test, but the new scroll test now exercises the panel's strip scroll with the window checked. |

## New findings

### NIT 1: `judgepage.py::substitutions` (the `CSS_END` entry) and `_MAIN_STRIP`: the anchors' tails are still copied

`(panelpage.CSS_END, panelpage.CSS_END.removesuffix("\n:root {") + _CSS)` and `_CSS`'s own trailing `\n:root {` both
hand-copy the tail of `CSS_END`. Failure scenario: `panelpage` rewrites the tail (say `:root{`, or adds a rule after
`.empty`). The anchor still matches once, `removesuffix` silently does nothing, and the page gets a second `:root`
opener with the judge rules inside the first. Modern Chrome's CSS nesting would likely still apply them, so this fails
quietly rather than loudly, unlike round 1's literal anchor. Likewise `_MAIN_STRIP` repeats panelpage's
`"".join(f"\n    {h}" for h in STRIP)` formatting; that one fails loudly (count != 1). Exporting the panel's CSS body
and its `:root {` tail apart, and the joined strip markup as one constant, gives each one owner.

### NIT 2: `tests/test_specgen1c_chains.py::test_the_tool_reports_each_run_and_refuses_what_it_cant_read`: the mode-0 check assumes a non-root runner

`locked.chmod(0)` doesn't make a file unreadable to root. In a root container the file reads as `{}`, the tool refuses
it for another reason, and the `"not a readable"` assertion goes red. Not a false pass, but a false red on a root
runner; a `os.geteuid() == 0` precondition or a directory in place of a file (which `read_text` refuses for anyone)
avoids it.

## What I checked and found sound

- `_jline`'s guard: `labelpage.LINE` holds `const line = ` exactly once; the stage 1 page's own `line` and the
  judging page's `jline` can't collide, and a redeclaration would show in `settled_errors()`.
- `read_verdicts`' header check short-circuits before `lines[0]["version"]`, so a non-object header can't raise;
  `type(...) is not int` closes `True` and `1.0`.
- The forfeit split and "neither side" refusal read `b.made`, built from the same page rows the page filters with,
  so the decoder and `JROWS` can't disagree on which rows are judgeable.
- The jshow change keeps same-row re-renders (strip column clicks) from wiping a note being typed: `r` is unchanged
  and the box keeps focus.
- The merge's index patch adds only main's O268–O270 rows; nothing on this branch's decisions changed there.

Statuses: fixed 8 (Arch S1, S2, N1, N2; Client S1, S2, N1, N2), deferred 2 (Arch N3, N4), rejected 1 (Arch N5),
open 0. New findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.
