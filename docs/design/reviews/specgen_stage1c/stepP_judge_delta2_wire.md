# Step P judge, delta 2: Wire integrity

Reader: Wire integrity, on the fold `44954db1..636d087c` (`<scratchpad>/fold.patch`), its message, and the tree at
636d087c (`<scratchpad>/tree`). No suites run. I ran `python3 -I` probes over `runs/panel/` that read only the
recorded per-call fields (`faults`, `verdict`, `step5_ran`) and never import stage 1b.

## Delta-1 findings (Wire): status from the tree

| # | Finding | Status | Evidence |
|---|---|---|---|
| N1 | SHOULD-FIX: no test guarded where `chains.attempt` sets `stop`, or O293's chains figures | **fixed** | `test_the_panel_runs_chains_count_the_overlap_as_o293_records` runs the shipped `chains.tally` (so `chain` → `attempt` runs) on both committed runs and pins (174, 15, 2, 9, 31, 88) and (239, 26, 8, 9, 41, 94). Under `stop = ALL_RAN`, `checked` is true for every step-5 code, so unchecked becomes 0 and seen/cleared go back to 24/11 and 35/17. The test goes red, which fits the commit's mutation claim. An independent probe built from the recorded `faults` with the same rule gives exactly these tuples. The recorded `step5_ran` agrees with "no step 1-4 fault" on all 182 attempts (0 mismatches). The optional `c.step5_ran` cross-check was not added. The pin covers it for the committed data. |
| N2 | SHOULD-FIX: `decode` called a pick of the empty side a forfeit win | **fixed** | `decode` first checks `made[SIDES.index(v)]` and says "<pipeline> picked, though it made no object". The new test row has `made=(False, True)`, sides `(x, y)`, verdict A. Without the branch it would tally "x better, the other made no object", so the key under test is 0 and the test goes red. The committed tally is unchanged, and the evidence test still pins the 7 forfeits to the side with the object. |
| N3 | NIT: O293 cited `chains.py` for attempts it didn't print | **fixed** | `report` now prints "faults, of 88 attempts: parts_overlap 174 (in 31 attempts)". `Tally.attempts`/`attempts_with` are pinned by the evidence test. The printed text itself is untested; see D2-1. |
| N4 | NIT: fixture gave `over_budget` step 5 | **fixed** | `BUDGET = (4, "over_budget")`. The runs record `over_budget` at step 4 in all 19 cases (probe). |

## New findings

### D2-1. NIT: `spikes/specgen1c/chains.py::report`, where the "(in N attempts)" text O293 now cites is asserted by no test

The evidence test pins the counters, and `test_the_tool_reports_each_run_and_refuses_what_it_cant_read` checks only
the heading and "cleared on the next attempt". Failure scenario: someone edits the line to print `t.faults[k]` in the
parentheses, or drops `of {t.attempts} attempts`. Every test stays green, and the tool no longer prints the "31 of 88"
that O293 attributes to it, which is what N3 was about. Fix (unverified): in the tool test, or the evidence test, assert
that `"parts_overlap 174 (in 31 attempts)"` and `"of 88 attempts"` appear in `report(*tally(RUNS[0]))`.

No other new defects. `CSS_LAST + _CSS + CSS_TAIL` builds the same bytes as the old `removesuffix` form: `_CSS` lost
exactly the `"\n:root {"` that `CSS_TAIL` now adds. `STRIP_MAIN` is the same expression as the deleted `_MAIN_STRIP`
and as panelpage's old inline join, so both pages are byte-identical to 44954db1. A missing anchor still fails the
substitution loudly.

## O293 against the committed runs (probe)

- Overlap counts: p4 174 instances, 31 of 88 attempts, 2/15 cleared, 9 unchecked. p5 239, 41 of 94, 8/26, 9. All
  match O293 and the evidence test.
- "Both packs' main fault" by attempts: overlap 31 vs `plan_rest` 29 (p4), 41 vs 25 (p5). It holds, narrowly for p4.
  O293 counts by attempts, so the claim is consistent.
- `too_small` (11 and 17 attempts) shows only in `verdict`, never in `faults`, and every one has `step5_ran` true.
  So it never sets `stop`, consistent with `attempt` reading only `c.fault`.
- Not re-derived: the f44 primitives and heights. `raw` isn't the checked spec, so the check needs stage 1b, and this
  fold doesn't touch that claim. The judging tally was re-derived in delta 1 and is pinned by the evidence test.

## Fold message and fold table against the diff

Every bullet has its code: the pinned tuples, the empty-side branch and test, `attempts`/`attempts_with` in `report`,
`CSS_LAST`/`CSS_TAIL`/`STRIP_MAIN`, the non-UTF-8 bytes in place of `chmod(0)`, and `BUDGET` at step 4. Both
mutation claims fit the tests' shapes (checked above). No home paths or account names appear in the patch. I couldn't
check that the evidence test runs fast enough to stay unmarked: it rechecks 182 attempts through stage 1b, and the
export lacks stage 1b, so its time is unmeasured here.

Statuses: N1 fixed, N2 fixed, N3 fixed, N4 fixed. New: BLOCKER 0, SHOULD-FIX 0, NIT 1.
