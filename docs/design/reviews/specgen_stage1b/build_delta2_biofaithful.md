# Stage 1b build, delta round 2: Bio-faithful integration

Reviewed the diff 1de3889..15f2f80 in the worktree. The lens is the feedback boundary and the fence around anything an NPC reads (SF-1, D36 (3), `subcell_solids.md` §2.1, §11.3, O58, O97, O101 to O103).

**Bottom line:** BB3 is fixed: the README row now states step 4's engine-written exception. The boundary holds on the shipped path, and O103 is faithful to `subcell_solids.md` and to simcore's vocabulary. It adds nothing to `RefusalCode`. No BLOCKER and no SHOULD-FIX. There is one new NIT: the fold account's "O103 for the brief's part" isn't borne out. Neither O103 nor the brief states step 4's `code (field)` exception, and the brief still says "no name".

**Process disclosure (against the rules I was given):** my pytest run used `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, but Hypothesis keeps its own example database. The worktree's root `.hypothesis/` was last modified at 15:20:16, which is inside my run's window, so my run probably wrote to it. Another reader's run could also have done it. It is gitignored, `git status` is clean and no tracked file changed. I deleted nothing. Future readers should also pass `-p no:hypothesispytest`, or set `HYPOTHESIS_STORAGE_DIRECTORY` to a scratch directory.

## Status table (set from the tree)

| Id | Status | Reason |
|---|---|---|
| BB3 | fixed | `spikes/specgen1b/README.md`, the `feedback.yaml, feedback.py, faults.py` row, now ends: "except step 4's, which carry `place`'s engine-written `code` or `code (field)` (never model text: `Refused.field` is a name simcore wrote)". This matches `feedback.py::sentence` (`f"{f.agent_text}: {s.place_codes[f.code]}"` at step WORLD for non-world-outcome codes), the module docstring and the `feedback.yaml` header. The code part was already fixed and proven by deletion in delta 1, and the fold doesn't touch it. |
| BB1, BB2, BB4 | fixed (unchanged) | The fold doesn't touch `arms.B_ARMS`, `instrument._check_rule_arms`, the `never_fed` raise or `reply.PLAN_FORM`'s value. `git grep plan_form -- src` finds nothing. |

There are no other open items in this lens.

## The lens's questions

**1. Do generator findings stay out of anything an NPC reads?** Yes. The diff touches no `src/` file. The new code (`runcell.py`, `runset._check_what` / `_check_prompts` / `_one_pack`, `prompts.run_ids`, `records._check_tree_fields`, `scorer.estimable` / `labelled`, `labelpage._prim_ok`, `__init__.check_stage1`) is scoring, provenance and labelling plumbing inside the spike. None of it builds a `RefusalCode`, an `agent_text`, or anything an NPC perceives. `__init__.py` moving to `FROZEN` changes nothing at the boundary.

**2. Do world outcomes stay out of the feedback?** Yes. `feedback.yaml`'s `world_outcome` is one sentence that names no code, for `outside_extent`, `space_taken` and `name_taken`, and `too_small` still raises. The new tests pin the line between the domain check and the world:
- a box minimum of -10,000 cm passes step 2 and reaches `place` as `outside_extent`, which is fed back only as the fixed world sentence;
- -10,001 cm is step 2's `domain`, a spec property checked before `place`.

`out_of_range`/`domain` reads only the spec, which is §11.3's spec-fault class, so it doesn't feed a world outcome back.

**3. Does model text stay out of every message?** Yes. The `domain` sentence fills only `{primitive}`. `plan_form` fills nothing (`SLOTS[("plan_form","form")] == set()`, and `read_sentences` enforces it). Step 4 carries only `agent_text`, which is a code plus at most a field name simcore wrote. The diff doesn't change how messages are built. The step 4 and `plan_form` marker test, `test_step_4_and_plan_form_feedback_never_carries_model_text`, is unchanged and passes. The labelling page now shows the labeller tighter-typed primitives (`_prim_ok`). That is a human labeller, not an NPC.

**4. Is C2 fenced from the rule by the hosted flag (O58, O97)?** Yes, and the fence now has two more pieces:
- `runset._check_what` refuses a `c2` run whose arm isn't in `HOSTED`, and a `b-arms` run whose arm isn't in `B_ARMS`. A C2 file can't be passed off as a B-arm run that the rule reads.
- `scorer.estimable` reports C2's C0 as "the draw covers only C1 candidates" (`cell[1] not in B_ARMS`), as O103 (3) rules.

`_one_pack` now puts C2 on the same pack as the B arms (brief §6: C2 runs B2's pack). That holds C2's inputs equal to B2's, and it gives C2 no path into `decision`, which still iterates only `rule["rule1_arms"]`, fenced at load by `instrument._check_rule_arms`.

**5. Is O103 faithful to `subcell_solids.md` and to simcore's vocabulary, and does it add nothing to `RefusalCode`?**
- **`domain`.** `subcell_solids.md` line 24 says every coordinate and radius must satisfy |v| ≤ `coordinate_limit_um`/10⁶ m, "or the part is refused `out_of_range`". Line 400 proposes 10⁸ µm (100 m), and line 439 lists `out_of_range` for "a coordinate beyond `coordinate_limit_um`". The build matches all three:
  - it reuses the code `out_of_range` with a spike-side cause;
  - the boundary is inclusive, as written: 10,000 cm passes the domain and gets `reach`, and 10,001 cm gets `domain`;
  - simcore's `RefusalCode.OUT_OF_RANGE` (`src/simcore/core/refusals.py:29`) is the code `geometry.py` raises for its own range checks.

  The README now calls 100 m the "proposed" value of the rule §2.1 states, which is accurate. The `domain` sentence ("far outside 0 to 300 cm") is tied to `INST.reach_cm` by a test (WD7). It doesn't restate §2.1's limit as a contract, which is correct, since the limit is only proposed.
- **`plan_form`.** It is a string constant in `reply.py`, documented "never a RefusalCode", and absent from `src/`. It names no part or primitive and reaches no `place` path. That is faithful: §11.3 owns spec faults that `place` refuses, and an r1 plan's form isn't one of them.
- **C0 only where the draw supports it.** This is a scoring rule with no NPC surface. O103 states why no decision reads the missing values: C2 is outside the rule, and drift is read on the A3 rerun.
- **`RefusalCode`.** Nothing was added: `src/` is untouched.

**6. Does the README now state step 4's engine-written exception (BB3)?** Yes; see the table.

## New findings

**NIT BN1: `docs/design/research/specgen_spike/stage1b_brief.md` §4 "Feedback", and the fold account's AD3/AD4/BB3 row.**
- **What the brief says.** The fold changed "never a name, never model text" to "no name, no model text, no world outcome", and cites O101 and O103 for per-cause sentences. Read literally, "no name" contradicts what step 4 sends: `unknown_field (…)` / `code (field)` carries a field name.
- **What the account claims.** The fold account's row says the README carries the exception and "O103 [covers] the brief's part". O103's text says nothing about step 4's `agent_text` or `Refused.field`. Its three points are `domain`, `plan_form` and C0. So the claim overstates the fold for the brief.
- **Why it's only a NIT.** The brief's next bullet ("fed back … as its code and sentence, as A3 feeds them") implies stage 1's `agent_text`. "Name" in the original wording plausibly meant model-chosen names such as part names. The code is right and tested, so nothing an NPC reads is at risk.
- **Failure scenario.** A later session or the S-step cross-check reads the brief as the contract, takes "no name" literally, and strips the field from step 4's messages. That changes the feedback A3 got and breaks the "as A3 feeds them" parity between arms. Or a reader trusts the account and believes O103 settles it.
- **Fix (unverified):** one clause in brief §4 "Feedback" naming step 4's engine-written `code (field)` as the exception, under the brief's word budget (2,496 of 2,500 words, so it needs a matching cut). Or correct the fold account's row to say the brief part is not done. This is the author's choice, and it may need the owner because the brief is the contract.

## Checked, no finding

- `reply.py`'s domain and reach split, through the new tests in `test_specgen1b_checks.py`.
- `feedback.py` / `feedback.yaml`: unchanged apart from the `test_specgen1b_loop.py` step mapping, now `plan_form` at CONVERT, which fixes my delta 1 aside to the Executor reader.
- `runset.py`, `runcell.py` (moved code, no change in behaviour beyond `choose_prompts`' signature), `scorer.py`, `records.py`, `prompts.py`, `labelpage.py`, `pack.py` (the H1 `$functions` check), `freeze.py`, `provenance.py`, `outcomes.py` (`Outcome.run` removed).
- O103's record, the decisions index, the brief and plan hunks, and the checklist's W14 row.

The package tests passed: 321 passed in 833.90 s, run in place from the worktree's `.venv` with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. The run was slow because the machine's load was about 65. See the disclosure above about `.hypothesis/`.

## Maxim

Not needed: nothing in this diff depends on what Maxim has or plans, and no upstream draft changed. For the record, the local clone's `origin/main` is 04461821 (2026-11-30 14:50 -0700). I didn't fetch or read it.

## Counts

0 BLOCKER, 0 SHOULD-FIX, 1 NIT (BN1). Prior items: BB3 fixed; BB1, BB2 and BB4 still fixed. None open, deferred or rejected.

Scratch: none written. My only write was probably the gitignored `.hypothesis/` cache disclosed above.
