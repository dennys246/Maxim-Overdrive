# Step P judge, delta 1: Executor

Reader: Executor. Tree `<scratchpad>/tree` at 44954db1; diff `fold.patch` (520f583d..7a1876e4). No suites run.
Probes were `python3 -I` reads of `runs/panel/panel-p4-b3.jsonl`, `panel-p5-b3.jsonl` and `judgements.jsonl`.

## Status of the findings I own

| Finding | Status (reviewer) | Basis |
|---|---|---|
| Exec B1: `chains.py::add` counts a fault cleared when the next attempt never ran its step | **fixed** | `Attempt.faults`/`stop`/`checked` in the tree. I reproduced O293's corrected numbers independently (below). `test_a_retry_that_stops_before_the_faults_step_neither_clears_nor_keeps_it` goes red if `checked` always returns true. But `attempt`'s `stop` has no guard: see new S1 |
| Exec S1: forfeits mixed into the tally; a no-object row accepted | **fixed** | `Blinding.made`, the forfeit suffix in `decode`, and the refusal in `read_verdicts`. Tests: forfeit/refusal plus the evidence test, which pins 7/7/5/4 + 5/2. Both would fail without the split. One residual case: new N1 |
| Exec S2: m23 at seed 1's note names the wrong side | **fixed (recorded)** | O293 now says the note is swapped and the verdict matches. I re-derived that A = p4-b3 (no object) and B = p5-b3 (made one) |
| Exec N1 / Trust N1: `"version": true` accepted | **fixed** | `type(...) is not int`. The parametrised case `version: True` fails without it |
| Exec N2 / Trust N5(a)(b): `assert` used as control flow; empty median | **fixed** | `FileRefused` replaces the assert (unreachable, so untested; acceptable). The flat-median case is tested |
| Exec N2 (`OSError`) / Arch N5 | **rejected**, reason accepted | The run reader refuses an unreadable file, and the `chmod 0` test shows it |
| Exec N3 / Trust N3: raw notes reach the terminal; lone surrogate | **fixed** | `judgepage.shown` handles both. The test asserts the escaped ESC and `\ud800`, so it fails without the escaping |
| Trust N2: the digest doesn't cover the runs' contents | **deferred**: reason (re-digesting orphans the owner's file), trigger (a second judging round, format v2 with run digests) | The docstring now says to keep the runs beside the file |
| Trust N4: the blind is recoverable from the runs | **fixed (documented)** | The docstring's "What blind means here" covers it |
| Trust N5(c): `height` on a failed attempt's spec | **rejected**, reason accepted with a caveat | Worst case is a traceback in an offline tool, not a wrong number. Whether 1b's `Checked.spec` is always complete is still unverified (1b absent) |

## Reproduced from the committed panel runs

I used each call's recorded `faults` (step, code) and the fold's rule: `stop` is the step-1–4 fault's step, else 6. A
code counts only if the next attempt has it or `stop > step`.

- p4-b3: 88 attempts; overlap in 31 attempts (174 faults). Overlap cleared **2/15**, 9 unchecked. The old rule gives 11/24.
- p5-b3: 94 attempts; overlap in 41 (239 faults). Overlap cleared **8/26**, 9 unchecked. The old rule gives 17/35.
- Other codes don't change: plan_rest 11/25 and 9/18, over_budget 3/5 and 5/10.

O293's "31 of 88 and 41 of 94", "2 of 15 and 8 of 26" are correct.

**The counting rule against stage 1b's `Checked`.** On all 182 committed calls, the recorded `step5_ran` equals "no
step-1–4 fault". No call has two step-1–4 faults, every rule fault is step 5, and no step-5 fault co-occurs with a
step-1–4 fault. Step-5 faults can still make the klass `refused` (130 overlap faults) without stopping anything. So
`stop = c.fault.step if c.fault else ALL_RAN` matches 1b's behaviour on this data. Treating a same-step different code
as unchecked (`stop > step`, strict) is right for a check that stops at its first fault.

Blinding: I recomputed the side order from `sha256(prompt_id\0seed\0header pipeline.digest)`. All 7 forfeit rows pick
the side that made an object. Tally: p5 7, p4 7, same 5, bad 4, forfeits p5 5, p4 2. This equals the evidence test.

## New findings

**S1 (SHOULD-FIX) `spikes/specgen1c/chains.py::attempt`: the half of the BLOCKER fix that sets `stop` has no test, and
neither do O293's corrected numbers.**
The unit tests build `Attempt` by hand, and `_a` computes its own `stop`. The real-run tests use fixture runs and check
only `samples`/`made` and the substring "cleared on the next attempt". Mutation: change `attempt` to
`stop = ALL_RAN`. Then `checked` is true for every step-5 code, the old 11/24 and 17/35 count comes back, and every test
stays green. The fold's proof broke `checked`, not this line. Fix (unverified): an evidence test like
`test_specgen1c_judge_evidence.py` that runs `chains.tally` on the two committed panel runs and pins
`parts_overlap` 2/15, unchecked 9 and 8/26, unchecked 9. Optionally also refuse when `c.step5_ran != (c.fault is
None)`, so a stage-1b change that skips step 5 for another reason can't bring back the false clears silently.

**N1 (NIT) `spikes/specgen1c/judgepage.py::decode`: a pick of the side with *no* object is reported as that pipeline's
forfeit win.**
`if v in SIDES and not all(made)` does not ask which side was picked. Failure scenario: on a forfeit row the page still
offers both A and B. The owner presses the side showing "no object (M1 failed)". The decode prints "<that pipeline>
better, the other made no object", although that pipeline made none. A "same" on a forfeit row is tallied as plain
"same". This doesn't happen on the committed file (all 7 picks were of the object). The forfeit test covers only the
correct pick. Fix (unverified): refuse a pick of the empty side in `read_verdicts`, or tally it apart.

**N2 (NIT) `tests/test_specgen1c_chains.py::test_the_object_counted_is_the_scored_attempt_not_the_last`: `(5,
"over_budget")` is the wrong step.**
In the committed runs, over_budget is always step 4 (19 of 19, klass `refused`). `_a` therefore gives that attempt
`stop=ALL_RAN`, which is the opposite of what `attempt` gives a real one. The assertion doesn't depend on it, but a
later test copying this helper would encode a wrong stop.

## What I checked

The fold diff for `chains.py`, `judgepage.py`, `panelpage.py` and the three test files. O293's diff. The fold table
against the tree for every row I own. The probes above. Not checked: the Chrome tests (Client's lens), and the merge
index patch.

One process note, outside my lens. The gate logs I saw in the scratchpad were a fold run with one failing test
(`test_records.py::test_lint_records_runs_alone_on_this_repository`) and a merge run refused as uncommitted. Neither
is a PASS on 44954db1. The hand-off needs one.

Findings: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.
