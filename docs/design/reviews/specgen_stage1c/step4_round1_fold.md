# Stage 1c step 4, round 1: fold

Round 1 read step 4 before it was committed (the owner was away, so the readers had working-tree exports). There
were three readers: Executor with Trust boundary, Architecture with Wire integrity, and Determinism and replay.
Their reports are `step4_round1_<lens>.md`. They found 0 BLOCKER, 12 SHOULD-FIX and 10 NIT.

**A correction comes first.** Before review I claimed the step was well guarded: 21 of 22 mutants red, and 35 paths
reached. That was overstated. The Executor's 40 mutants left 12 real survivors, and the property test always started
from a perfect object, so it could not see a loss against a kept revision. All 40 were rerun against the fold, with
10 of mine added for the new code (`PYTHONDONTWRITEBYTECODE=1`, each file restored and compared afterwards). This
table first said 43 red and 7 survivors; its own logs give 44 and 6, and one of the 6 was argued wrongly (below,
delta 1). After delta 1's fold, 45 of the 50 are red. The 5 that survive are equivalent:

- `hist_all`, `hist_k`: equivalent. `done` and `unread` end the loop, so every round that writes a history line is
  one `ROUND_OUTCOMES` names, and the line's number is the round's.
- `judge_finish`, `overflow_unmapped`: equivalent. A truncated or empty reply has already failed step 1 before the
  finish value is read again.
- `as_r1p_other_kept_r1p`: equivalent in outcome and code. Read as `r1` or as `r1p`, a reply carrying its own `parts`
  is refused at step 2 as `plan_form`.
- `m2_drop_c` was argued unreachable here, and that was false (delta 1 SF-1): `plan_rest` holds a part up by any one
  of its primitives, so a part's second primitive can hang and the object still pass M1 with `c_floating`. Delta 1's
  fold kills it (`step4_delta1_fold.md`).

The proposed statuses are **the author's**. The reviewer column is copied from delta 1 (`step4_delta1.md`).

| Report | Id | Finding | What was done | Author's proposal | Reviewer status |
|---|---|---|---|---|---|
| Exec | F1 | `_judge_t2` rebuilt the reply from three keys, so an extra key, or an `r1p` or `r1` reply, passed M1 | `round._as_r1p`: a `round-1` reply becomes `r1p` with every key except `parts` kept; any other reply goes on whole, and `insert` drops its `parts`, so step 2 refuses it. Three parametrized tests (extra key, `r1p`, `r1`) give `failed_m1`. Red: the rebuild restored (it first survived because the fixtures lacked `intent` and `name`; now fixed) | fixed; the hosted repeated-key case deferred, trigger step 6's hosted path | fixed; hosted repeated key deferred to step 6 (accepted) (delta 1) |
| Exec | F2 | No revision compared with the kept revision | `test_a_revision_is_compared_with_the_kept_revision_not_the_start`: every attempt has a step 5 fault; then SAME is kept, WORSE is not kept, then done. Red: `cmp_start`, `kept_no_standing` | fixed | fixed (delta 1) |
| Exec | F3 | The scored attempt always the last; the start's list faults never counted | `test_the_rounds_start_from_the_scored_attempt_not_the_last`, `test_the_start_s_list_faults_count`. Red: `t2_best_last`, `t2_counts_drop` | fixed | fixed (delta 1) |
| Exec | F4 | M2 wiring untested apart from `a_single` with empty meta | `test_the_prompt_s_row_reaches_the_m2_flags` (`single_ok`; an `expect` of two materials at the start and on a revision); `test_the_m2_flags_are_stage_1_s_degenerate_rule_flag_by_flag`. Red: `m2_no_meta`, `m2_drop_b`, `m2_any`, `t2_meta_drop`, `t2_meta_drop_start`. `m2_drop_c` survived; argued unreachable, falsely (above) | fixed (but `c_floating`) | open (`c_floating`): delta 1 SF-1 (delta 1) |
| Exec | F5 | The property test started from GOOD only, had no improving or flagged reply, and read its oracle from `round.judge` | It draws a start (clean, a step 5 fault, a list fault, steel legs), a prompt row (the stool's, `single_ok`, two materials) and three replies from a menu with SINGLE and TWO_ON_FLOOR added. `_derived` re-derives each standing beside the code under test: `insert`, `check_attempt`, `list_faults` and stage 1's `score.Sample`. 80 examples | fixed | fixed (delta 1) |
| Exec | F6 | History tested with one line | `test_the_history_holds_one_line_per_earlier_round_in_order`: `list_refused`, then `not_kept`, in order. Red: `hist_order`, `hist_drop_listref` | fixed | fixed (delta 1) |
| Exec | F7 | A `done-1` with another key misread | An exact `{"format": "done-1"}` is done; any other `done-1` reply is unread. `test_a_done_reply_with_another_key_is_unread`. Red: `done_loose` | fixed | fixed (delta 1) |
| Exec | F8 | A round record's `diagnostics` read by no test; the overflow mapped unlike the other two calls | The kept-revision test pins every verdict key to the geometry call's (red: `rec_verdict_keys`); the overflow folded with Det N-2 | fixed | fixed (delta 1) |
| Det | S-1 | The meta that decides outcomes was a free parameter, bound to no prompt id | `run_sample(t, *, row, seed)` takes the prompt's stage 1 row: the prompt is `row["text"]`, and the row is the meta, as stage 1b's scorer reads it. Plan step 5's "Deferred here": the scorer refuses a round whose messages, rebuilt from its prompt's row, differ | fixed (binding); deferred (scorer check), trigger step 5's scorer | fixed (binding); scorer check deferred to step 5 (accepted) (delta 1) |
| Det | N-1 | No two-process hash-seed test of a round's text | `test_a_round_s_bodies_are_one_text_under_two_hash_seeds`: a three-round loop's bodies under `PYTHONHASHSEED` 1 and 2 and in process; a spawn site added to `tests/test_isolation.py::ALLOWED_SPAWNS` | fixed | fixed (delta 1) |
| Det | N-2 | An overflow was read with `finish=None`, not mapped to `length` | `run_rounds` maps it as `run_geometry` does. Equivalent mutant (above) | fixed | fixed (equivalent) (delta 1) |
| Arch | SF1 | The pipeline digest names neither T3, T2 nor the view, so T3's sample keys collide with T2's | Not folded: a brief §9 contract question for the owner, to be decided before step 5's runner writes a record | open (owner) | open (owner) (delta 1) |
| Arch | SF2 | `Look.t2` was a free flag; `run_rounds` had no arm guard; the non-T2 path has no caller | `Look.t2` removed: T2 is `now.listed is not None`, per round. `round.check_arm` is the one guard, called by `run_rounds` and `run_sample`. Red: `t2_always`, `rounds_no_arm_check`, `t2_no_arm_check`, `check_arm_h3`, `check_arm_hosted`. The non-T2 caller is still unnamed: the plan has no words left, so it goes to the owner with SF1 | fixed (flag, guard); open (caller), owner | fixed (flag, guard); open (non-T2 caller, owner) (delta 1) |
| Arch | SF3 | `VERDICT_KEYS` had two owners | `t2` imports `round.VERDICT_KEYS` | fixed | fixed (delta 1) |
| Arch | SF4 | `_judge_t2` restated T2's attempt check | `listcheck.check_on_list` (insert, steps 1 to 5, the list check), called by `run_geometry` and `_judge_t2`. Red: `t2_grammar_false`, `counts_none` | fixed | fixed (delta 1) |
| Arch | SF5 | A round shows the list without `source`, which `round-1` requires | Not folded: a text and contract choice (a `texts_05.yaml` line, or plan §3 saying `source` is read from the list call only) | open (owner) | open (owner) (delta 1) |
| Arch | NIT 1 | The goal claims a history in round 1 | Not folded: a `texts_05.yaml` change, decided with SF5 | open (owner) | open (owner) (delta 1) |
| Arch | NIT 2 | `m2_flags` copies `_degenerate`'s construction unpinned | The flag-by-flag test against stage 1's `score` (F4) | fixed | open: the pin reached only `b_one_material` (delta 1 SF-1) (delta 1) |
| Arch | NIT 3 | `Look` duplicates nine fields of `Setting` | Not folded. `Look` exists because `t2` imports `round`. Merging them changes every T2 call site for no behaviour change; revisit when step 6 adds a hosted schema field | deferred, trigger step 6 | deferred to step 6 (accepted) (delta 1) |
| Arch | NIT 4 | The overflow rule implicit in a round | Made explicit at the call site (Det N-2) | fixed | fixed (delta 1) |
| Arch | NIT 5 | Root `anyOf` on the hosted path | Step 6's "T2's and T3's loops on that path" checks it; the O165b dry run is the local wire check | deferred, trigger step 6 | deferred to step 6 (accepted) (delta 1) |
| Arch | NIT 6 | Plan wording "from `Outcome`"; the `t2` docstring silent on rounds; `budget_refusals` counts rounds | Plan step 4 now says the standing comes from stage 1b's check, the list faults and `_degenerate`'s flags. The `t2` docstring has a T3 bullet. `budget_refusals`' docstring says it counts round lists too; splitting by role stays with step 5's per-code count | fixed | fixed (delta 1) |

Still open from the plan's step 4: the O165b dry run (three dev prompts, R, read by hand). It is approved, but it
waits for the owner's return, because it runs from a branch-only bundle on the mini and needs the step committed.
