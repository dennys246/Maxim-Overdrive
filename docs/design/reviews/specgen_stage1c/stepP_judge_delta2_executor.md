# Step P judge, delta 2: Executor (with Trust boundary for the verdicts reader)

Read: `<scratchpad>/fold.patch` (44954db1..636d087c), `fold-msg.txt`, the delta-1 reports and fold table, and the tree
at 636d087c (`chains.py`, `judgepage.py`, `panelpage.py`, the three changed test modules, O293). No suite was run.
One `python3 -I` probe over `runs/panel/panel-p4-b3.jsonl` and `panel-p5-b3.jsonl`.

## Status of the delta-1 findings I own

| Finding | Status (reviewer's) | From the tree |
|---|---|---|
| Exec S1: nothing guards where `chains.attempt` sets `stop`; O293's numbers unpinned | **fixed** | `test_the_panel_runs_chains_count_the_overlap_as_o293_records` runs `chains.tally` on both committed runs and pins `(faults, seen_before_retry, cleared, unchecked, attempts_with, attempts)` for `parts_overlap`. My probe recomputed it from each call's recorded `faults` under the fold's rule: (174, 15, 2, 9, 31, 88) and (239, 26, 8, 9, 41, 94), which match the pin. Under the mutation `stop = ALL_RAN` the same probe gives (174, 24, 11, 0, 31, 88) and (239, 35, 17, 0, 41, 94). Three of the six values change, so the test goes red. The keys `p4-b3`/`p5-b3` come from `head["provenance"]["pipeline_name"]`, which is what the files hold. The pins also match O293's text: 31 of 88, 41 of 94, 2 of 15, 8 of 26. The optional `step5_ran` cross-check was not added. It was optional, and delta 1 showed it holds on all 182 calls. |
| Exec N1: a pick of the empty side decoded as that pipeline's forfeit win | **fixed** for the pick; **open** for the residual | `decode` now checks `made[SIDES.index(v)]` first and says "`<pipeline>` picked, though it made no object". The new assertion picks A on row 0, where `made=(False, True)` and A is `x`. If the branch is deleted, the label becomes "x better, the other made no object", the Counter lookup returns 0, and the test goes red. My finding's second half, that a "same" (or "bad") on a forfeit row is tallied with the judged rows' "same", was not addressed and not rejected. The fold table doesn't mention it. It moves no committed number, because all 7 forfeit rows in `judgements.jsonl` are picks of the object (delta 1). It needs either a rejection with a reason or its own label. |
| Exec N2: the fixture gives `over_budget` step 5 | **fixed** | `BUDGET = (4, "over_budget")`. `_a` now gives that attempt `stop=4` and klass `plan_fault`, as `attempt` would give a real one. The assertion is unchanged and didn't depend on this. |
| Arch NIT 2: `chmod(0)` isn't unreadable as root | **fixed** | The test writes `b"\xff\xfe\n"`. `records.read_run` reads with stage 1b's `read_jsonl`, the same reader whose "not a readable UTF-8 file" message `test_specgen1c_judge.py` already asserts for these bytes, so the result no longer depends on the user or the OS. A side effect is new NIT 2 below. |

## New findings

**NIT 1 `spikes/specgen1c/chains.py::report`: the new "(in k attempts)" figure, the one O293 cites (Wire N3), has no
assertion.** The evidence test pins `Tally.attempts_with`, but no test reads the report line. Failure scenario: an
edit that prints `t.faults[k]` (fault instances) in place of `t.attempts_with[k]` brings back exactly the confusion
Wire N3 found. Every test stays green, because the only report assertion on a real run is the substring "cleared on
the next attempt". Fix (unverified): in the evidence test, assert `"parts_overlap 174 (in 31 attempts)"` and
`"of 88 attempts"` appear in `chains.report(name, t)`.

**NIT 2 `spikes/specgen1c/tests/test_specgen1c_chains.py::test_the_tool_reports_each_run_and_refuses_what_it_cant_read`:
the rejection of Arch N5 has lost its evidence in this module.** That rejection rested on this test showing that a
file the OS refuses gives exit 2 with no traceback. The test now exercises a decode failure, not an `OSError`.
`chains.main` checks `is_file()` first, so a missing file never reaches the reader either. The `OSError` side is now
shown only by `test_specgen1c_judge.py`'s `missing.jsonl` case, through the shared `read_jsonl`. That covers
`FileNotFoundError`. Whether `read_jsonl` catches `PermissionError` too can't be checked here, because stage 1b is
absent. This is not a wrong result, only a weaker basis. The test name ("can't read") and the comment should say it
now tests undecodable bytes, or the rejection's basis should cite the judge test.

No other defects. The `panelpage`/`judgepage` refactor is byte-identical:
- `CSS_LAST + CSS_TAIL == CSS_END` as before.
- The judging page's `CSS_LAST + _CSS + CSS_TAIL` equals the old `removesuffix` form, now that `_CSS` no longer ends
  in `\n:root {`.
- `STRIP_MAIN` equals the old `_MAIN_STRIP` and the old inline join in `panelpage.substitutions`.

`Tally.attempts` and `attempts_with` count each attempt once (`set(a.codes)`), and the probe agrees.

## What I checked

- The fold diff's code and tests.
- The probe of both panel runs, with and without the `stop = ALL_RAN` mutation.
- Each of my rows against the tree.
- The `_file` helper reusing one path, which is safe because each file is read before the next write.

Not checked: whether `chains`' recheck through stage 1b reproduces the recorded `faults` exactly. The pin equals the
recorded faults, but the test runs the recheck, and stage 1b is absent. The author's run is the only evidence that
the test is green.

Statuses: Exec S1 fixed; Exec N1 fixed (the pick), open (the "same"/"bad" on a forfeit row); Exec N2 fixed; Arch NIT 2
fixed. New findings: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT.
