# Stage 1b build, delta round 1: Bio-faithful integration

Reviewed: the fold 04837f2..1de3889. Lens: Bio-faithful integration, the feedback boundary (SF-1, D36 (3),
`subcell_solids.md` §9 and §11.3, O58, O97, O102).

**Bottom line:** the boundary holds on the shipped path, and three of the four round 1 findings are fixed in the tree.
One is still open: the fold account says the README now states step 4's engine-written exception, and it doesn't; that
claim overstates the fold. 0 BLOCKER, 0 SHOULD-FIX, no new findings. BB3 stays open as a NIT.

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| BB1 | fixed | `arms.B_ARMS` is built from `not a.hosted`, `arms.HOSTED` holds the hosted arms; `instrument._check_rule_arms` refuses any `rule1_arms` or `rule2_pairs` arm outside `B_ARMS`, naming O58 and O97, which keeps out C2 and the A3 rerun (not in `ARMS`). `scorer.decision` iterates `rule["rule1_arms"]`, now fenced at load. `labelsets.test_items` picks C2 by `HOSTED`. Tests: `test_specgen1b_scorer.py` (a perfect C2 cell at 1.0 is never a candidate; C2 in `rule1_arms` or a rule 2 pair is refused, matching "O58"). Proven by deletion: in a scratch copy, `B_ARMS` set to every arm turns `test_the_objective_is_the_mean_c1_candidate_rate_over_the_four_b_arms` red |
| BB2 | fixed | `feedback.sentence` raises `ValueError` for a `never_fed` code at step WORLD; `is_world_outcome` no longer includes `never_fed`; `test_specgen1b_loop.py` asserts the raise |
| BB3 | open (the README part) | Fixed: the `feedback.py` docstring and the `feedback.yaml` header state the step 4 `agent_text` exception and cite the `Refused.field` invariant; `test_step_4_and_plan_form_feedback_never_carries_model_text` drives a step 4 refusal and C2's `plan_form` path with markers (a probe confirmed it reaches `unknown_field`, `unknown_material`, `unknown_kind` and `plan_form`). Proven by deletion: in a scratch copy, appending `str(exc)` to stage 1's `place_verdict` `agent_text` turns that test red. Not fixed: `spikes/specgen1b/README.md` line 16 still reads "messages built only from them and whole-number indices", unchanged by the fold, though the fold account says the README states the exception. Fix: one clause on that row |
| BB4 | fixed | A malformed r1 plan is `reply.PLAN_FORM` = `"plan_form"`, cause `"form"`, not a `RefusalCode` value (`git grep plan_form src` finds nothing), so S2 no longer pools plan-form faults with place's `bad_shape`; pinned by `test_specgen1b_checks.py` |

## The questions asked

- **Generator findings stay out of anything an NPC reads.** Holds. The fold touches no `src/`; `git grep specgen --
  src scripts tests` finds only the prepush ruff line, the determinism and isolation registries, and record fixtures,
  none on an NPC's path; no spike code becomes a `RefusalCode`; `Fault.agent_text` is filled only from place's
  `Verdict.agent_text`, or `agent_text(code)` for stage 1's `outside_world`.
- **World outcomes stay out of the feedback.** Holds: the single `world_outcome` sentence names no code; `too_small`
  now raises instead of being worded (BB2); the new `out_of_range`/`domain` fault is a property of the spec alone,
  checked at step 2 before `place`, not a world outcome.
- **Model text stays out of every message.** Holds: a fixed sentence, whole-number indices, or step 4's
  engine-written `code` / `code (field)` (`simcore/core/refusals.py`: `field` is "a name we wrote ... never input").
  The new `domain` sentence fills only `{primitive}`. The 283 package tests pass in place.
- **C2 fenced from the rule by the hosted flag (O58, O97).** Holds, now by a check (BB1). C2's outputs are labelled
  only at the final test and never examples (`pack._check_examples`); `serve.hosted` still refuses.
- **O102's readings and the never-perceivable list (§9).** Untouched. The three readings in
  `instrument.yaml::subcell_solids.readings` are prose about step 5's verdicts inside the generator's loop; they land in
  run headers, not anything an NPC perceives. The fold's diff doesn't touch step 5's code, so they record behaviour
  that already shipped. Calling §8.1's bearing islands "statics, a later stage" makes no support quantity
  perceivable. O102 defers all three to S1's design and the `src/` cross-check, so it doesn't fix a future NPC-facing
  `parts_disconnected` ahead of that design.
- **The fold's new codes and simcore's vocabulary.** `plan_form` is this loop's own code, not in `RefusalCode`.
  `domain` is a cause reusing `out_of_range`, like `reach` (W5); faithful, since §2.1's coordinate domain is what
  simcore refuses as `OUT_OF_RANGE` (`geometry.py`). Nothing added to the enum.

## New findings

None. Checked in the fold's diff: `arms.py`, `instrument.py` / `instrument.yaml` (the rule fence,
`coordinate_limit_um`, the readings), `reply.py` (`PLAN_FORM`, `_beyond`, `_domain_fault`, the digit-limit catch),
`feedback.py` / `feedback.yaml` (the `domain` and `plan_form` sentences, the `never_fed` raise), `check.py`,
`labelsets.py` (`HOSTED`), `scorer.decision` / `objective` / `require_labels`, O102's record, the README and brief
hunks.

Outside this lens, for the Executor reader: `test_each_sentence_names_exactly_its_indices` (unchanged line) still maps
codes to steps by `("out_of_range", "bad_shape")`; since the rename it tests `plan_form` at step PLAN, a step it never
comes from. Harmless today: `sentence` doesn't branch on CONVERT vs PLAN.

## Maxim

Not needed for this delta. The local clone's `origin/main` ref points at 557b36cb, committed 2026-11-30 12:58 -0700,
14 minutes before this review; not fetched.

Scratch (worktree untouched, no gate run): `<scratchpad>/review/delta/bio/probe.py`, `<scratchpad>/review/delta/bio/m/`.
