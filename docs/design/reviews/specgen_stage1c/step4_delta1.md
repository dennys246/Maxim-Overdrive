# Stage 1c step 4, delta round 1 (Executor with Trust boundary, Architecture with Wire integrity, Determinism and replay)

Scope: the fold only, i.e. `diff -ru <scratchpad>/rv4_pristine_spikes <scratchpad>/rv4d/spikes`, plus
`tests/test_isolation.py` and `docs/design/research/specgen_spike/stage1c_plan.md` against the worktree's HEAD
(af9e0bf). Counts: **0 BLOCKER, 1 SHOULD-FIX, 4 NIT.**

**A correction to the fold table comes first.** Its unreachability argument for `m2_drop_c` is false. A part with
two primitives passes `plan_rest` if *any* of its primitives touches what it rests on (`specgen1b/plan.py::plan_rest`),
so a second leg hanging in mid-air passes M1, carries one step 5 fault (`parts_disconnected`), and raises
`c_floating`. I measured it, and the tree already has a test of this case:
`test_specgen1c_view.py::test_a_floating_primitive_inside_a_grounded_part_is_shown`. So the `c_floating` flag trade
can be built through the loop, and the mutant is a real survivor, not an unreachable one (SF-1 below).

## What I ran

All of it ran in `<scratchpad>/rv4d` (read-only) or in my own copy `<scratchpad>/rv4d_mut`, with
`PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider` and the build worktree's `.venv` python. I made no network or model
calls and read nothing sealed.

- `pytest spikes/specgen1c/tests`: 506 passed. `pytest tests/test_isolation.py`: 74 passed.
- `pytest spikes/specgen1c/tests spikes/specgen1b/tests` in my copy with `m2_drop_c` applied: only my probe tests failed,
  plus `test_specgen1b_runs.py::test_this_tree_is_the_frozen_one_...`. That one also fails in the unmutated `rv4d`
  export (it needs the git tree), so the export causes it, not the fold.
- **The survivors, checked one by one:**
  - `m2_drop_c`: a probe `check_attempt` on `SEAT, LEG_A, hbox([20,60,5],[4,4,10],1)` with the stool list gives
    `m1_pass True`, `rule_faults ['parts_disconnected']`, `m2_flags {'c_floating'}` and no list faults. I wrote a loop
    test: four `R1P_WORSE` attempts (one overlap fault), then a `round-1` with the floating leg, then `DONE`, expecting
    `["not_kept", "done"]`. It passes on the fold and goes red with `m2_drop_c` applied. The file was restored and
    compared with `cmp` afterwards.
  - `as_r1p_other_kept_r1p`: for formats `r1`, `r1p`, `foo` and `done-1x`, each with `parts`, the original and the
    mutant give the same `(klass, fault, m1_pass, rule_faults)`: `refused`, step 2 `plan_form/form`. Equivalent,
    confirmed.
  - `judge_finish`: `check_attempt` reads `finish` only through `reply.read`. There, `"length"` was already refused,
    and `"refusal"` matters only with a hosted schema, which `check_arm` refuses. Equivalent, confirmed by reading.
  - `overflow_unmapped`: `calls.from_answer` builds an overflow as `Call("", None, None, True, ...)`, and `read("")`
    is `PARSE_FAILURE`, so the reply is `unread` either way, and an `unread` record carries no `klass`. Equivalent.
    The existing `looped(t2t.overflow())` test holds the outcome.
  - `hist_all`, `hist_k`: `ROUND_OUTCOMES` is the four non-ending outcomes, and `done` and `unread` end the loop.
    Equivalent.
- **My own mutants** (`<scratchpad>/mymut.py`, which restores each file and diffs it against `rv4d` afterwards):
  `done_loose`, `t2_always`, `as_r1p_rebuild`, `row_meta_drop`, and a new one, `t2_msgs_always` (in
  `round_messages`), are all red. `m2_flags` with `a_single` dropped is red (the property test and
  `test_a_revision_that_gains_an_m2_flag_is_not_kept`).
- **The hash-seed test** (`test_a_round_s_bodies_are_one_text_under_two_hash_seeds`):
  - I changed the history join to `sorted(set(history), key=hash)` and the test went red three times out of three.
  - Run standalone, the probe's bodies digest to `07ec…` under PYTHONHASHSEED 1 and `2d93…` under 2 with the mutant,
    and to `07ec…` under both without it. So seeds 1 and 2 really produce different orders on this content, and the
    1-against-2 comparison can fail on its own.
- The flag-by-flag test's inputs, printed: `(SEAT,)` fails M1 under every row, so `m2_flags` is empty on both sides.
- `wc -w stage1c_plan.md`: 2,500, up from 2,494 at HEAD.

## Fold-table statuses (reviewer's)

| Id | Reviewer status | Evidence |
|---|---|---|
| F1 | fixed; the hosted repeated-key case deferred, trigger step 6's hosted path (accepted) | `round.py::_as_r1p` keeps every key; the three parametrized cases give `failed_m1`; `as_r1p_rebuild` is red in my run. The re-serialization drops a repeated key, but `check_arm` refuses hosted arms, so that can't happen now |
| F2 | fixed | `test_a_revision_is_compared_with_the_kept_revision_not_the_start`: comparing with the start would keep WORSE (1 ≤ 1); the harness has `cmp_start` and `kept_no_standing` red |
| F3 | fixed | `t2_best_last` leaves `DONE` unused (assert `model.answers == []`); `test_the_start_s_list_faults_count` holds the counts |
| F4 | **open** (the `c_floating` part) | `m2_drop_c` survives and is reachable (SF-1). The rest of the wiring is red (`m2_no_meta`, `m2_drop_b`, `t2_meta_drop*`, `row_meta_drop`) |
| F5 | fixed (as the finding was put) | Draws starts × rows × replies; `_derived` builds its own standing from `insert`, `check_attempt`, `list_faults` and `score.Sample`, never from `round`. It still draws no floating case (see SF-1) |
| F6 | fixed | `model.bodies[4]` is round 3: `list_refused`, then `not_kept`, in order |
| F7 | fixed | `done_loose` red in my run |
| F8 | fixed | The kept record's `VERDICT_KEYS` equal the geometry call's; `rec_verdict_keys` red in the harness rerun |
| S-1 | fixed (binding); deferred (scorer check), trigger step 5's scorer (accepted) | `run_sample(row=...)`; `row_meta_drop` red in my run; plan step 5's Deferred line added |
| N-1 | fixed | Proved able to fail (above); the spawn site is listed as `given` with an explicit env |
| N-2 | fixed | The mapping is present; equivalent by construction (an overflow's content is always `""`) |
| SF1 | open (owner) | Not folded; a brief §9 contract question |
| SF2 | fixed (flag, guard); open (non-T2 caller, owner) | `Look.t2` is gone; `check_arm` is in `run_rounds` and `run_sample`; `t2_always`, `t2_msgs_always`, `rounds_no_arm_check`, `check_arm_h3` and `check_arm_hosted` red |
| SF3 | fixed | `t2` imports `round.VERDICT_KEYS`; one definition |
| SF4 | fixed | `listcheck.check_on_list` has two callers (`t2.run_geometry`, `round._judge_t2`); `t2_grammar_false` and `counts_none` red |
| SF5 | open (owner) | Not folded |
| NIT 1 | open (owner) | Not folded |
| NIT 2 | **open** | The flag-by-flag test holds `b_one_material` only: its `(SEAT,)` case fails M1, so `a_single` is never raised there, and no case floats (SF-1) |
| NIT 3 | deferred, trigger step 6 (accepted) | No behaviour depends on it |
| NIT 4 | fixed | The comment at the `run_rounds` call site |
| NIT 5 | deferred, trigger step 6 (accepted) | `check_arm` keeps the hosted path out of these loops until then |
| NIT 6 | fixed | Plan step 4's wording matches `round.standing`; `t2`'s docstring has the T3 bullet; `budget_refusals`' docstring updated |

## New findings

### SF-1 (SHOULD-FIX): `c_floating` is reachable, and no test holds the loop to it

`spikes/specgen1c/round.py::m2_flags`, and `spikes/specgen1c/tests/test_specgen1c_round.py::test_the_m2_flags_are_stage_1_s_degenerate_rule_flag_by_flag`,
`::MENU`, `::STARTS`.

**The failure.** Suppose a later edit narrows `m2_flags` or the `score.Sample` call so that `c_floating` is lost. A
start with one overlap fault would then accept a revision that swaps the overlap for a floating leg: the step 5
count stays 1, and the flag never shows up. The loop keeps an object that stage 1's M2 calls degenerate, which is
exactly the "never lowers M2" rule that `rounds.replaces` exists to enforce. The suite stays green: confirmed with
`m2_drop_c` over `spikes/specgen1c/tests` and `spikes/specgen1b/tests`.

**The fold table's claim needs correcting**, and the correction goes first in it. The reason it gives ("a part with no
contact fails M1") holds per *part*, not per *primitive*.

**The proposed fix (verified):**
- Add the loop test I ran: `Model(LIST, *[R1P_WORSE] * (RETRIES + 1), answer(round1(STOOL, SEAT, LEG_A, hbox([20, 60, 5], [4, 4, 10], 1))), DONE)`
  gives `["not_kept", "done"]`. It is green on the fold and red under `m2_drop_c`.
- Unverified: add the floating-leg tuple to the flag-by-flag test, and a single-primitive tuple that passes M1 (for
  example on the `ALONE` list), so that test pins all three flags as its name says. The property test's `MENU` could
  also draw a floating revision.

### NIT-a: the mutant count in the fold table doesn't match its logs

`step4_round1_fold.md`, the correction paragraph. It says "43 of the 50 are red. The 7 that survive", then lists six
names. `<scratchpad>/mut4f_results.txt` has 41 killed and 9 survived; the rerun kills `rec_verdict_keys`,
`as_r1p_rebuild` and `rounds_no_arm_check`. That makes 44 red and 6 survivors, and with SF-1, 5 equivalent and 1 real.
This is a NIT, but in a paragraph that is itself a correction of an overstated count, the numbers should be the logged
ones.

### NIT-b: the spawn-site comment says "only" and omits a variable

`tests/test_isolation.py::ALLOWED_SPAWNS`, the new entry. The comment says "PATH, HOME, PYTHONPATH and PYTHONHASHSEED
only", but the test also sets `PYTHONDONTWRITEBYTECODE`. That variable is harmless and keeps `__pycache__` out of the
tree, but the comment is what a reviewer of a `given` site reads. Fix: name all five variables, or drop "only".

### NIT-c: the property test takes the last attempt, not the scored one

`test_specgen1c_round.py::test_the_loop_never_lowers_m1_or_a_c1_candidate` takes its start from
`sample.calls[1 + len(attempts) - 1]`, the last attempt, not `loop.scored`'s. This holds only because every `STARTS`
entry repeats one reply. If someone adds a mixed start (say `[R1P_WORSE, BAD, BAD, BAD]`), the oracle would compare
against an attempt that failed M1, and `assert _c1(end) or not _c1(start)` would be vacuous for it. Fix: derive the
start from `loop.scored` over the geometry records, or assert that the attempts are identical.

### NIT-d: the plan is at exactly 2,500 words

`stage1c_plan.md`: 2,500 words (`wc -w`), within budget but with no headroom. Any fold of SF1, SF5 or the SF2 caller
question must cut text to land. The edits themselves are accurate: step 4's standing sentence matches
`round.standing`; trimming "over scripted replies" from the exit test loses nothing the test needs; step 5's S-1
deferral is stated.

### Checked, no finding

- **`t2.run_sample`'s `row`.** A row without `text` raises `KeyError` before any request. That is loud, though not a
  named refusal. Rows come from the prompt loaders, which require `text` (`specgen1b/prompts.py::TEST_REQUIRED`).
  `meta` is the whole row, which is how stage 1b's scorer reads it (`scorer.prompt_meta`), so a row whose keys differ
  gets stage 1's own reading of `single_ok` and `expect`. That is honest.
- **`judge`'s done-1 rule.** It is exact; a `done-1` with an extra key is `unread`, and nothing reaches `_judge_t2`
  with `format: done-1`.
- **`t2` per round.** It is computed from the same `now` in `run_rounds` (grammar) and `round_messages`
  (instructions, object), and it stays constant within a loop, because a kept T2 revision always carries its list.
- **`_derived`'s independence.** It restates `_as_r1p`'s one expression instead of calling it, and it shares only the
  stage 1b and 1c building blocks, which the mutants in `check_on_list` and `round` don't touch. It is independent of
  the code under test.
