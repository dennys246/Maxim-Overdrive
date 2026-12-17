# Stage 1c rulings (O181–O183), round 1, Executor lens

Commit reviewed: d8ee2ca (tree export at `<scratchpad>/rvR_exec`; diff `<scratchpad>/rulings.diff`).

**Baseline:** `pytest specgen1c/tests/` on the export gives 531 passed (269 s). I checked that `specgen1c` resolves to the
export's copy, not the worktree's. Every mutant was applied inside the export and restored afterwards; `cmp` against the
worktree confirms `records.py`, `t2.py`, `round.py`, `texts.py` and the records test match it again.

## Mutants beyond the author's 13

| # | Mutant (`records.py` unless noted) | Result |
|---|---|---|
| M1 | `check_mechanisms`: t3 check loosened to `isinstance(m["t3"], int)` | **survives** (120 passed) |
| M2 | `check_mechanisms`: `else m["view"] is None` → `else not m["view"]` | **survives** (120 passed) |
| M3 | `read_run`: `check_mechanisms_ran` only for the first sample (`if n == 2:`) | **survives** (120 passed) |
| M4 | `t2.look`: `view=t.view` → `view="view-1"` | killed (2 tests red) |

The author's set covers the round view, the `source` line, the goal, the digest and both directions of the T2 check.
The survivors are all in the reader's edge handling.

## BLOCKER

None.

## SHOULD-FIX

**S1. `records.py::read_run`: no test shows the mechanism check runs on every sample (M3 survives).**
Every test of `check_mechanisms_ran` writes a file with one sample. The round-trip test has two samples, but both are
valid. A refactor that checks the mechanisms once per file (the first sample, or inside a `break` path) stays green.
- Failure scenario: a T2-only run (`t3: false`) whose second and later samples carry rounds is read as clean, and the
  scorer scores rounds under a pipeline that names no T3. O181 (3) is exactly what this lets through.
- Fix (verified): add a two-sample test where line 2 is valid and line 3 makes a round under `t3: false`, and match
  `"line 3: a round in a sample whose pipeline has no T3"`. I added it to the export's test file, gave the second sample
  prompt `p2`, and ran it. It passes on d8ee2ca and fails under M3.

**S2. `t2.py::mechanisms` covers only T2 settings, so steps P and T1 have no derived mechanisms (O181 (2)).**
`t2.mechanisms` always returns `t2: True`. The pipelines of step P and step T1 (stage 1b's `loop.run_sample`, with no list
call) have no function that derives their block. Step 5's runner would have to write
`{"t2": false, "t3": false, "view": null}` by hand. That is the "written, not derived" case O181 (2) rules out.
- Failure scenario: the reader catches a wrong `t2`, because the list call's presence is checked both ways. It does not
  catch a wrong `t3: true` plus a view on a pipeline that makes no rounds, because the T3 check runs one way only. That
  run's digest then differs from a correctly labelled twin, and its samples get keys under a pipeline claiming T3.
- Fix (unverified): give the non-T2 path its own derivation, next to the code that runs it, and have step 5's runner
  build every pipeline only through those functions. Deferring this with step 5 as the trigger is acceptable, since no
  runner exists yet (see N3). It should be recorded, though, not left implicit.

## NIT

**N1. `records.py::check_mechanisms`: no test covers t3 given as an int (M1 survives).** Only `t2=1` and `t3="yes"` are
tested.
- Failure scenario: `t3` is checked with `isinstance(…, int)` and accepts `1`. The digest of `{"t3": 1}` differs from
  `{"t3": true}`, so the same mechanism splits into two pipelines.
- Fix (verified): add the case `(_edit_head(["pipeline", "mechanisms", "t3"], 1), "t2 and t3 are flags")`. It passes on
  d8ee2ca and fails under M1.

**N2. `records.py::check_mechanisms`: no test covers a falsy non-null view without T3 (M2 survives).** The only "no T3"
view tested is `"view-1"`, which is truthy.
- Failure scenario: the check becomes `not m["view"]` and accepts `""`, `0` or `false` as "no view". That gives the
  same mechanism under several digests.
- Fix (verified): add the case `(_edit_head(["pipeline", "mechanisms"], {"t2": True, "t3": False, "view": ""}), "the view
  is one of")`. It passes on d8ee2ca and fails under M2.

**N3. `t2.py::mechanisms` and `records.py::pipeline` have no caller on the shipped path.** A grep of the non-test code
finds no call to either. The runner is step 5 (`runset.py`), and step 5's plan text doesn't say its pipelines come from
`t2.mechanisms`. `pipeline()` itself takes any mapping for `mechanisms`, so the "derived, not written" guarantee rests
entirely on that future caller.
- Failure scenario: step 5 builds the block inline, and nothing points back to O181 (2).
- Fix (unverified): one clause in step 5's Files bullet, which the word budget may not allow (see N5), or a row with step
  5 as its trigger.

**N4. `t2.py::Setting.view` is not validated when the setting is built.** I ran a probe at
`<scratchpad>/exec_mut/probe_view.py` with `rounds=True` and `view="view-9"`. `t2.mechanisms` returns
`{"t2": true, "t3": true, "view": "view-9"}`, and `run_sample` makes 2 model calls (list and geometry) before `render`
raises `ValueError` at the first round.
- Failure scenario: every sample of a misconfigured T3 run spends its list and geometry calls before failing, and a
  header that names the bad view can be written before the first sample fails.
- Fix (unverified): check `view in view.VERSIONS` once where the setting or the runner's pipeline is built.

**N5. `stage1c_plan.md`: step 1's "Reuses from 1b" bullet is deleted, and the change description doesn't mention it.**
The diff removes the whole bullet: `strict`, `faults.Fault`, `reply.breaks_schema`, `reply.Converted`,
`pack.R1_KEY_ORDER`, `check.check_attempt`, `solids`, `loop.passes`, `instrument`, `protocol.retry_seed`,
`protocol.parse_reply`, `geometry.shape` and `strict_json.decode`. By my count the base plan was 2,487 words, and the
edits without this cut would reach about 2,517, over the 2,500 budget (B24). So the cut looks like a budget trim, which
the rules allow. It is not one of the stated changes, though, and it drops the only record of which 1b modules step 1
built on.
- Fix: name the cut in the commit and hand-off, or move the list somewhere instead of deleting it.

**N6. `records.py::check_mechanisms_ran`: the T3 check runs one way only, so a T3 sample whose geometry passed M1 but
which made no round is accepted.** O181 (3) intends this: the reader can't know M1 without re-deriving it. Only the
scorer (step 5, which re-derives outcomes) can close it.
- Fix (unverified): the scorer refuses a `t3: true` sample whose scored geometry call passes M1 and that has no round.
  Defer with step 5 as the trigger.

## Edge cases checked

- **Bool vs int:** `t2=1` and `t3="yes"` are refused and tested; `t3=1` is refused but untested (N1).
  `check_mechanisms_ran` compares `bool != bool`, which is safe once the flags are checked.
- **View present with `t3` false:** refused and tested, both by an explicit block and by flipping `t3` alone.
- **A T2 sample whose list never passed** (list calls only, `scored` null, under T2+T3): accepted, covered by the
  round-trip test's `no_list` sample.
- **A T3 pipeline with zero rounds:** accepted and tested (`NO_T2_T3`, `GEOMETRY_ONLY`); see N6.
- **An unhashable view:** `VIEWS` is a tuple, so `[] in VIEWS` compares by equality and doesn't crash.
- **Refusal order in `read_run`:** header (with mechanisms, before the digest), then `check_sample` (calls typed and in
  schedule order, which already makes "list first under T2" hold), then the run match, then the mechanisms, then the
  duplicate check. A duplicate that also breaks the mechanisms reports the mechanism refusal; that's harmless.
- **Header step vs mechanisms:** not cross-checked. That is correct: the brief (§7, "each step runs both pipelines")
  allows a T3-step file whose pipeline has `t3: false`.
