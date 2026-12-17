# Stage 1c rulings (O181–O183), delta round 1: Executor, Architecture/Wire, Trust/Determinism

Reviewed: the fold-only diff against d8ee2ca (`<scratchpad>/rulings_fold1.diff`) and the folded tree export
(`<scratchpad>/rvR_delta`). No git, no network, no model calls.

## What was run

- `pytest specgen1c/tests/test_specgen1c_{records,t2,round}.py` from the export (`specgen1c` resolves to the
  export's copy): **163 passed** (30 s). I did not rerun the whole 540-test spike suite. The other modules are
  untouched by the fold, except that `Setting.__post_init__` now runs wherever a `Setting` is built. The only
  non-test constructor is `replay.py`'s, and that builds stage 1b's own `Setting`, not `t2.Setting`.
- **Mutants.** Each was applied in the export, run against the records and t2 tests, then restored (`cmp` against a
  backup: identical).

| Mutant | Result |
|---|---|
| A: `pipeline()`'s `check_mechanisms` line deleted | red: 3 (`test_a_writer_refuses_a_block_the_reader_would[0,1,2]`) |
| B: `Setting.__post_init__` condition made `False` | red: 1 (`test_a_setting_with_an_unknown_view_is_refused_before_any_call`) |
| C: Exec M3, `check_mechanisms_ran` only when `n == 2` | red: 1 (`test_every_sample_is_held_to_the_mechanisms_not_only_the_first`) |
| D: Exec M2, `else not m["view"]` | red: 2 (the `""` and `False` view cases) |

So the author's mutation claim holds for the four I sampled.

- **Docs.** `wc -w`: brief 2,496 (cap 2,498, main's count), plan 2,495 (cap 2,500). The generated
  `npcs_and_sem.md` carries the reworded O181. The old overclaim ("a runner can't name mechanisms…") survives only
  in the round 1 reports, which quote it.

## Agreement across the reworded texts

O181 (1)–(3), brief §9, the `records.py` module docstring, the `check_mechanisms_ran` and `t2.mechanisms`
docstrings, and plan step 5 now say the same thing:

- The reader checks two things: a list call exactly under T2, and a round only under T3.
- A T3 sample may make no round, because M1 failed.
- The scorer (step 5) checks that the rounds ran where they should and that they used the header's view.

All of this matches the code:

- `t2.run_sample` runs rounds only when `t.rounds and best.checked.m1_pass`.
- `run_rounds` refuses an M1-failing start.

So the plan's new scorer duty, "a T3 sample whose scored attempt passed M1 with no round", is the exact converse of
the code's condition. When no round runs, the scored attempt is the geometry attempt the condition tested.

O181 (2)'s new sentence ("Stage 1b's loop alone (steps P and T1) gets its own derivation in step 5") matches the
plan's step 5 line.

**The brief's cuts removed no contract.**

- *"With precision 0.58 against `P_q` = 0.8"* was a stage 1b statistic. `P_q` = 0.8 is still defined where §7's
  final test uses it (line 142).
- *"(a missing part, another object, a wrong axis or shape)"* was illustration.
- *"Stage 1b's two open items move to stage 1c's build (O157)"* now lives in plan step 2's "Stage 1b's open items
  (O157 (4))" bullet. Step 2 is built (`host.py` takes its clock as a parameter and cites O157 (4)). These are build
  duties, not contract.

The fold table says plan step 2 records the items "as done". That is slightly loose: step 2 lists them as its
duties, and the code shows them done. This is not a finding.

## BLOCKER

None.

## SHOULD-FIX

None.

## NIT

**D-N1. `tests/test_specgen1c_records.py::test_a_writer_refuses_a_block_the_reader_would`: the match is only
`pipeline\(\)`, and the third case refuses for a reason other than the one it appears to test.**
`{"t2": 1, "t3": False}` lacks `view`, so `exact_keys` refuses it before the flag check runs. The case never reaches
`t2: 1`.
- Failure scenario: someone loosens the writer's call to check only the key set. The third case and the test both
  stay green.
- The test still fails when the writer check is removed (mutant A), so it is not a test that cannot fail.
- Fix (unverified): give the third case `"view": None`, and match each case's reason (for example `pipeline\(\):
  .*t2 and t3 are flags`).

**D-N2. `records.py::pipeline` raises `FileRefused`, the reader's exception, from the writer, while
`t2.Setting.__post_init__` raises `ValueError` for the same view vocabulary.**
- This is harmless today: no runner calls either.
- Failure scenario: step 5's runner catches `FileRefused` as "a bad file on disk" and reports a writer bug as a
  corrupt input.
- Fix (unverified): name it in the call's comment, or raise `ValueError` from `pipeline()` after calling the shared
  check. This could wait for step 5's runner.

**D-N3. `t2.Setting.__post_init__` refuses an unknown view even when `rounds` is false, where the view is never
shown.**
This is stricter than O181 needs ("named by the pipeline only under T3"). It is consistent and harmless, because
every caller passes a real view. I raise it only so that step 5 doesn't read the check as T3-only.

No other new defect was found. Specifically:

- `check_mechanisms` on `dict(mechanisms)` refuses rather than crashes for every mapping the typed signature allows.
- `__post_init__`'s `in VIEWS` is a tuple membership test, so an unhashable value can't crash it.
- The parametrized hash-seed test now passes `view` through `sys.argv[4]`, and both views pass.

## Round 1 findings: reviewer status

| Lens | Id | Reviewer status | Reason (read from the tree) |
|---|---|---|---|
| Arch | S1 | fixed | O181 (2)/(3), the `t2.mechanisms`, `check_mechanisms_ran` and `records.py` docstrings now claim only what the reader checks. Plan step 5 adds the scorer's rebuild with the header's view and refuses a T3 sample whose scored attempt passed M1 with no round. |
| Arch | S2 | deferred | Reason: no runner exists yet. Trigger: step 5's runner (`runset.py`) building its first pipeline. Recorded in plan step 5 ("stage 1b's loop alone (P, T1) by one function") and in O181 (2). |
| Arch | S3 | fixed | Brief §9 states the block (flags `t2`/`t3`; the view T3 shows, null without it) and the call rule. O181 (1) defers to §9. The cuts removed no contract (see above). Brief 2,496 ≤ 2,498. |
| Arch | N1 | fixed | The module docstring reads "a list call exactly under T2, a round only under T3". |
| Arch | N2 | fixed | `Setting.__post_init__` refuses an unknown view. Tested; mutant B goes red. |
| Arch | N3 | rejected | I accept it, with a stronger reason than the author's. The view vocabulary's owner is the renderer, so importing `VERSIONS` from it keeps one source. A leaf module would add a second home for the list's meaning. No correctness or layering rule is broken inside the spike. |
| Arch | N4 | rejected | I accept it. The fold's writer-side `check_mechanisms` in `pipeline()` now holds the same invariant at construction, which was N4's point. The other five pipeline parts are dicts, so a dataclass for one would be consistency work, not a defect fix. |
| Arch | N5 | fixed | `step4_dry_run.md` says the round text predates O183. O183 records `2d75ae76…147d`, the hash of the file as R read it. |
| Arch | N6 | fixed | The cut of step 1's "Reuses from 1b" list is named in the fold table as a word-budget cut. The hand-off must carry it too (the author says it will). |
| Exec | S1 | fixed | `test_every_sample_is_held_to_the_mechanisms_not_only_the_first`; mutant C (M3) goes red. |
| Exec | S2 | deferred | As Arch S2: the trigger is step 5's runner, recorded in the plan and in O181 (2). |
| Exec | N1 | fixed | The `t3: 1` case was added. It is refused by `type(...) is not bool`. |
| Exec | N2 | fixed | The `""` and `False` view cases were added; mutant D (M2) goes red on both. |
| Exec | N3 | fixed | Plan step 5 now says T2's pipelines come from `t2.mechanisms` and the B3 loop's from one function. There is still no shipped caller, but that is the deferral in S2, not this finding. |
| Exec | N4 | fixed | As Arch N2: the test asserts `model.bodies == []`, so no call is spent. |
| Exec | N5 | fixed | As Arch N6. |
| Exec | N6 | deferred | Reason: only the scorer re-derives M1. Trigger: step 5's scorer. Recorded in plan step 5 ("a T3 sample whose scored attempt passed M1 with no round"). |
| Trust | SF | fixed | Writer side: `Setting.__post_init__` and `pipeline()` → `check_mechanisms`. Both are tested and both mutants (A, B) go red. See D-N1 on the third case. |
| Trust | N1 | fixed | The docstring says the schedule check puts the list call first. |
| Trust | N2 | fixed | The two-hash-seed round test is parametrized over `view-1` and `view-1a`, and the probe takes the view via argv. Both pass. |

## Verdict

The fold introduces no blocker or should-fix. Round 1 now stands at 15 fixed, 3 deferred with step 5 triggers, and
2 rejections I accept. The three new nits can fold or be dropped at the author's choice.
