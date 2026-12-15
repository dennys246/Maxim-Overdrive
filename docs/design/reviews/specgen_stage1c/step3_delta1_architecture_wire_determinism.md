# Architecture, Wire and Determinism, delta 1: stage 1c step 3 (80e8e22..7929305)

Reader: the Architecture, Wire integrity and Determinism-and-replay lenses. Export `rv3_d1_awd` at 7929305, no .git.

## What I read and ran

- Read the fold diff in full; round 1's Architecture/Wire and Determinism reports and the fold table; plan steps 2
  to 6; brief §4, §7 (the final test's hosted lane) and §9; O164 and O165d; stage 1b's `loop.ends`, `loop.passes`,
  `loop.fed`, `feedback.message` and the arm table; `t2.py`, `listcall.py`, `chat.py`'s docstring, `records.py`'s
  `TEXT_FILES` and `pipeline`; and the prompts delta 2 N6 deferral.
- Ran with the build venv (`PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`): `pytest spikes/specgen1c/tests`
  (472 passed, 16.3 s); `ruff check spikes/specgen1c` (clean).
- Ran `_probe/rerun.py` in the export: one scripted T2 sample with a `parts_ref` fault, a `parts_budget` fault, a
  passing list, a `plan_rest` fault, a `parts_count` short and a pass (6 calls, scored 5). I took the SHA-256 of every
  body sent, every call record less `wall_s`, and `scored`, under `PYTHONHASHSEED=1` and `2`. Both gave
  `ba13ba87…2cae`.
- Plan words with `wc -w` from git: 2,500 at 80e8e22 and 2,499 at 7929305. The headings are identical.
- Greps: every caller of `run_sample`, `Setting(`, `constrained` and `grammar=` outside the tests; `PACK_4 =`; and
  "pack 4" in the package.

## Answers to the questions asked

**Is removing `constrained` faithful?** Yes, for everything up to step 5. The brief says both calls run "under a
grammar from its schema" (§4), and "R&D runs on local models only" (§7). T2 already refused hosted arms before the
fold, so the only designed value was `True`. The removed flag was also never a correct hosted path: it had no schema
check on this side and no decline handling. Removing it takes away the free, unrecorded value that SF2 and Det SF-1
named, and the wire for the designed setting is byte-identical. Nothing else in the package constructs a `Setting`
or calls `run_sample` or `run_list` (the only callers are tests). `chat.py` keeps stage 1b's loop's own
`constrained`, which is a different value and is correct there.

The one thing a later step needs is the final test's hosted lane, which runs "the same pack and loop on a hosted
model" on stage 1b's hosted path (brief §7). See SF-A below: what is missing is the step that owns it, not the flag.

**Is the rejection of NIT4 right on the code?** Yes.
- `loop.ends` returns true on `loop.passes`, which T2's count check can overrule, so calling it as it stands would end
  an attempt short of a count. My guarded form (`not loop.passes and loop.ends`) would have avoided that. Since the
  fold, though, `_ends` drops `DECLINED` on purpose and its docstring says why. It is no longer a restatement of
  stage 1b's causes. It is a deliberate subset, with the reason cited, which was the alternative my finding offered.
- `feedback_1b.message` raises `ValueError` on an empty fault list (`specgen1b/feedback.py:126-127`). That is exactly
  T2's case when stage 1b's pass holds and only `parts_count` faults remain. It also can't append the list-dependent
  count sentences. So `fed_back` can't call it.

**Is deferring the `formats.yaml` hash to step 5's F1 sound?** Yes.
- Brief §9 puts `parts-1` in each step's frozen instrument, with provenance headers. It keeps the pipeline at "three
  text files", and the step is part of the sample key.
- No batch runs before step 5: step 3's and step 4's exit tests use fake models, and T1's first batch is in step 5.
- The plan's line "the runner hashes what each loader parsed, `formats.yaml` included (F1)" names the deferral once,
  in step 5's "Deferred here", without restating §9.

**Does anything expect T2 to accept another arm?** No.
- The arm table is closed (B0, B1, B2, B3, C2). Only B3 passes the refusal.
- T1's two arms differ only in decoding (thinking on or off), which `Setting.decoding` carries.
- T3 (step 4) takes "the arm's reply form" and uses `insert`, which keeps its `grammar` parameter.
- Step P runs B3 against B3.
- The flag test (`test_each_flag_alone_refuses_an_arm`) varies each condition alone. I checked it by reading, not by
  mutating.

**Determinism.**
- The fold adds no iteration over sets or dicts on the body path.
- The seed now appears only in the stderr warning, never in a record.
- `budget_refusals` reads records only.
- The probe above shows identical bodies and records under two hash seeds.

## Findings

No BLOCKER.

### SHOULD-FIX A: `stage1c_plan.md` step 6, `t2.py::run_sample`: the hosted lane needs T2's loop on the hosted path, and no step says so

Brief §7: the final test runs "the same pack and loop on a hosted model", following O109 and O110. That means the
provider's decoding, the schema checked on this side, and a schema break counted as a call. If T2 is kept, that loop
is `t2.run_sample`.

The fold removes every hook for that path, on the stated ground that "the unconstrained parse was only for hosted
arms, which T2 refuses":
- `grammar=True` is hard-coded on both calls;
- `DECLINED` is dropped from `_ends`;
- `run_sample` refuses `hosted`.

That is right for R&D. But plan step 6's Files line ("the hosted lane on stage 1b's hosted path (O109, O110)") doesn't
say that T2's loop (and T3's rounds) must gain that path. The `t2.py` docstring records why hosted is refused. It
doesn't record that the final test needs it.

**Failure scenario:** step 5 ends with T2 kept. Step 6's builder follows its checklist, wires stage 1b's hosted path
into the runner, and `t2.run_sample` refuses every hosted arm. Two outcomes are possible:
- the hosted lane is built in haste at the final test, with no review round planned for it;
- the lane runs a loop that isn't "the same loop", which breaks §7.

This is a deferral with no named trigger, the same class as round 1's SF3.

**Fix (unverified; a plan edit):** add to step 6's Files: "T2's and T3's loops on the hosted path: the reply read as
A0 with the schema checked on this side, a decline ending the attempt (O110), and the pipeline digest naming the
path." The plan is at 2,499 words, so trim elsewhere to make room. Or record a deferral row with step 6's hosted lane
as its trigger.

### NIT B: `stage1c_plan.md` step 3, Files: "). both calls decode…" starts a sentence in lower case

**Fix:** "Both".

### NIT C: `stage1c_plan.md` step 3, Files: still says the refusal "is counted per sample and per step in the record"

The code counts per sample (`listcall.budget_refusals`). The fold moved the per-step count to step 5's "Deferred
here", and `listcall`'s docstring now says "(plan step 5)". Step 3's line keeps the old claim, so the per-step count
is now stated in two places.

**Fix (unverified):** cut "and per step" from step 3, or point step 3 at step 5. This also frees words for SF-A.

### NIT D: `listcall.py::budget_refusals`: "(only a list call has one)" stops being true at step 4

The fold removed the role filter because no non-list call can carry `parts_budget` today. Plan step 4 makes a round's
revised list warned and counted for `parts_budget` (O164, N6). The prompts delta 2 N6 deferral reads "counted by call
role".

**Failure scenario:** once `round.py` records a round with a `parts_budget` fault, `budget_refusals` silently adds it
to the sample's list-call count, and the docstring says that can't happen.

**Trigger:** step 4's `round.py`. Restore the filter (or count by role) with a test whose round record carries the
fault, which becomes writable then.

## Status table

| Id | Reviewer status | Reason |
|---|---|---|
| Arch SF1 | fixed | `run_sample` refuses `hosted or form != R1 or not h3` before any call. The tests cover B0, B1, B2 and C2 with no body sent, and each flag alone on B3. Only B3 in the table passes. |
| Arch SF2 | fixed (flag); deferred (hash), trigger: step 5's runner | No free grammar value is left, and both calls always send their schema. The `formats.yaml` hash belongs to the step's frozen instrument (brief §9), and no batch runs before step 5. Plan step 5 names it once (F1). The hosted-lane consequence of removing the flag is SF-A, a new finding. |
| Arch SF3 | open | The per-step `parts_budget` count now has an owner (step 5). O164's "every list refusal is counted by code too", which round 1's fix named, is in no step: step 5's line counts only `parts_budget`. Fix: "…it counts a step's list refusals by code, `parts_budget` among them (O164)". (The Exec S4 row shares this half.) |
| Arch NIT4 | rejected (agreed) | `feedback_1b.message` raises on the empty fault list of a count-only failure and can't append count sentences. `_ends` now deliberately omits `DECLINED`, with its reason in the docstring. |
| Arch NIT5 | rejected (agreed) | `loop_chat` serves T1 (step 5) and the replay. "The runner" in its docstring is T1's. T2 shares the wire through `request.body` and `host.call`. |
| Arch NIT6 | fixed | The warning names the seed. The tests assert the new text on both `warn` and stderr. |
| Arch NIT7 | fixed | `PACK_4 =` is defined only in `_support1c.py`. |
| Det SF-1 | fixed | As SF2. The probe gives an identical body and record digest under two hash seeds. |
| Det NIT1 | deferred, trigger: step 5's runner | As SF2's hash half. Sound against brief §9. |
| Det NIT2 | fixed | `formats.yaml`'s header and `parts.py`'s `_COPIES` comment say pack 5. No other stale "pack 4" remains in the code. |
| Det NIT3 | rejected (agreed) | `seeds.RETRIES` is `load_instrument().retries`, the same instrument `Setting.inst` holds on every path today. Remark: step 6's new frozen instrument is the moment to hold `t.inst.retries == RETRIES`. |
| Det NIT4 | deferred (agreed), trigger: any step reusing `replay.compare` on stage 1c calls | The replay refuses `specgen1c-run` files, so the hazard is unreachable today. The trigger is named in the fold table. |
| New SF-A | open | The hosted lane needs T2's loop on the hosted path, and no step owns it. |
| New NIT B, C | open | Plan text: the lower-case "both", and the per-step count stated twice. |
| New NIT D | deferred, trigger: step 4's `round.py` | `budget_refusals`' docstring claim expires when rounds can carry `parts_budget`. |

The S-3 line in plan step 2 ("S-3 (done) … (O165d)") drops no contract. O165d owns the measurement, the ruling and
the token cost. Step 2's exit test still points at it.
