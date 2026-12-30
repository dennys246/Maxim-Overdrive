# Step P judge, delta 3: Executor (with Trust boundary, Wire integrity, Architecture)

Read: `<scratchpad>/fold.patch` (636d087c..beeb2a89), `fold-msg.txt`, the tree at beeb2a89 and the delta-2 reports
and fold table. No suite run (the export lacks stage 1b); probes were greps over the committed panel runs.

## Status of delta 2's new findings (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Exec N1 (open half): a "same" or "bad" on a forfeit row tallied with the judged rows | **fixed** | `judgepage.py::decode` now takes `elif not all(made)` for every verdict that isn't a pick of the empty side, and adds ", one side made no object" to "same" and "both bad". `read_verdicts` refuses a row where neither side made an object, so on the shipped path `not all(made)` means exactly one side made one, and the wording is true. `test_specgen1c_judge.py::test_a_pick_of_the_only_side_with_an_object_is_a_forfeit_and_a_row_with_none_is_refused` gives both verdicts on the (False, True) row and asserts the whole tally, `{"<said>, one side made no object": 1, "unjudged": 2}`. Restore the old guard (`v in SIDES and ...`) and the key becomes "same", so the dict comparison fails. Swap the two suffixes and both this test and the earlier "y better, the other made no object" assertion fail. The commit's mutation proof matches what the test can detect. |
| Exec NIT 1 / Wire D2-1: no test reads the "(in N attempts)" line O293 cites | **fixed** | `test_specgen1c_judge_evidence.py::test_the_panel_runs_chains_count_the_overlap_as_o293_records` asserts that `chains.report` prints `"- faults, of 94 attempts: parts_overlap 239 (in 41 attempts)"`. That is O293's "41 of 94" (decisions/npcs_and_sem/O293 line 25). The substring only matches if parts_overlap leads `most_common()`. A probe over `panel-p5-b3.jsonl` confirms it: `"code"` counts parts_overlap 239, plan_rest 25, over_budget 24, too_small 17, parts_disconnected 13, so the test passes on the committed data. Print `v` in place of `attempts_with[k]` and the line reads "(in 239 attempts)", so the test fails, as the commit claims. |
| Exec NIT 2: the garbled-file test's comment no longer said where an OS error is shown refused | **fixed** | The comment in `test_specgen1c_chains.py` now says the test shows undecodable bytes refused, and points to the judge test's missing verdicts file for the OS-error refusal. Checked: both `chains.tally` (via `records.read_run`) and `judgepage.read_verdicts` read through the same `specgen1b.strict.read_jsonl`, and `test_the_tool_writes_the_page_decodes_and_refuses_without_a_traceback` asserts "missing.jsonl: not a readable". The claim behind Arch N5's rejection holds. Caveat: `chains.main` refuses a missing path through its own `is_file()` check before it reads, so an OS error reaches chains' reader only through, say, a permissions failure. The comment cites the shared reader, so it is accurate. |
| Arch NIT: `CSS_TAIL` and the `<style>` anchor both spelled `:root {` | **fixed** | `panelpage.py::substitutions` anchors on `"<style>" + CSS_TAIL`, and `CSS_TAIL == "\n:root {"`, so the anchor is byte-identical to the old `"<style>\n:root {"` and `:root {` now has one spelling in `panelpage.py`. As the fold table says, no test can tell the two apart. Correct for a pure de-duplication. |

## New findings

**NIT 1: `tests/test_specgen1c_judge_evidence.py::test_the_panel_runs_chains_count_the_overlap_as_o293_records` reads `name, t` left over from the loop.**
The new assertion uses the loop's last iteration. It checks pack 5's line only because `RUNS` lists `panel-p5-b3.jsonl` last. Reorder `RUNS` and the assertion goes red against pack 4's tally ("of 88 attempts: parts_overlap 174 (in 31 attempts)"), a confusing failure with no change in behaviour. It fails loudly rather than passing silently, so this is a NIT. A related gap: O293 cites both "31 of 88" and "41 of 94", and only pack 5's line is pinned as text. Pack 4's numbers are pinned through the tuple, and both lines come from one format string, so the coverage gap is cosmetic. Fix: keep each run's report in the loop (`reports[name] = chains.report(name, t)`) and assert both lines by name.

No BLOCKER or SHOULD-FIX. No new trust-boundary surface: `decode` only renames tally keys for rows `read_verdicts` already admitted. No wire change: `panelpage`'s output is byte-identical, and the decode lines feed no other format. `grep "made no object"` across `spikes/specgen1c` and `docs` (reviews excluded) finds no consumer that parses tally keys. No architecture concern.

## What I checked

- `judgepage.py::decode` and `read_verdicts` at beeb2a89. Traced the forfeit-row branches for A, B, same and bad on made = (False, True). (False, False) is unreachable through `read_verdicts`. A direct `decode` call with such a row would print the wrong "one side" text, but only tests call `decode` that way, and none uses that row.
- The evidence test's committed tally, which is unchanged (the 7 forfeit rows are all picks, so no committed number moves, as the commit says).
- `chains.py::report`, `tally` and `main`, and `records.py::read_run`, for the shared reader and the line format.
- O293's text for the cited counts.
- `panelpage.py` lines 95–96 and 134 for the anchor.
- I did not open, list or search `spikes/specgen1b` or any `.worktrees/` path.

Statuses: Exec N1 (open half) fixed; Exec NIT 1 / Wire D2-1 fixed; Exec NIT 2 fixed; Arch NIT (`:root {` anchor) fixed.
New findings: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT.
