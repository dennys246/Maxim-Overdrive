# Stage 1b build, review round 1: Bio-faithful integration

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: Bio-faithful integration, the
feedback boundary (round 1's SF-1 and its fold; D36 (3); `subcell_solids.md` §9 and §11.3; O58; O97).

## Summary

The boundary holds on the shipped path.
- **Nothing on an NPC's path.** `spikes/specgen1b/` adds nothing to simcore's refusal vocabulary or to the
  never-perceivable list, and nothing on an NPC's path imports it. If `src/` imported it,
  `tests/test_input_allowlist.py` would go red.
- **What it reads from simcore.** Only `RefusalCode` and `agent_text` (to rebuild step 4 as stage 1 does), the
  `scene` types, `digest` and `loaders.read_yaml`.
- **What a message can hold.** Only `feedback.yaml`'s fixed sentences, whole-number indices (`Fault.__post_init__`
  refuses anything else) and, for step 4 only, place's `agent_text`. That text is a code plus a key name the engine
  wrote (the `Refused.field` invariant). Marker strings in model-written keys, materials, kinds and plan fields never
  reached a message.
- **World outcomes.** `outside_extent`, `space_taken` and `name_taken` each get one sentence that names no code.
  `too_small` is never fed back, and the diagnostics are never fed back.
- **Step 4's `agent_text` feed does not cross the boundary.** SF-1's boundary runs from the generator's findings into
  anything an NPC reads. This feed runs the other way, from the engine's closed vocabulary into the generator, which
  O57 rules is never the agent. The brief requires it ("as A3 feeds them").
- **The C2 fence holds today, but by luck.** It rests on a hand-kept name tuple and an incidental `KeyError`. The
  `hosted` flag that is supposed to carry the fence is read by nothing, and no test pins C2's exclusion (BB1).
- **Maxim.** Nothing here needs a Maxim change.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.

## Findings

### SHOULD-FIX

**BB1. `spikes/specgen1b/arms.py::Arm.hosted`, `scorer.py::decision`, `instrument.py::read_instrument`: O58's fence on
C2 lives in a name tuple, not in the flag that declares it, and no test holds it.**
- **Defect.**
  - `Arm.hosted` is set on C2 and read nowhere (`git grep hosted` finds only its definition and C2's row).
  - The module docstring says "Code branches on an arm's flags, never on its name", but the fence branches on names;
    `labelsets.test_items` also branches on the literal `"C2"`.
  - The rule reads its arms from `instrument.yaml`'s `rule1_arms` and `rule2_pairs`, and `read_instrument` doesn't
    refuse a hosted arm or the A3 rerun there.
  - `decision` keeps C2 out only because its `c1` and `m1` dicts are keyed by the hand-written `B_ARMS`. A C2 entry
    raises a `KeyError`, not a refusal that names O58.
- **Failure scenario.** A later edit adds a second hosted arm, widens `B_ARMS`, or reworks `decision` to iterate the
  cells it has, and a hosted arm reaches rule 1. With a perfect C2 cell, the report names C2 as the Phase 6 caller
  candidate, which O58 and O97 forbid, and the suite stays green.
- **Proof.** A pytest plugin (`<scratchpad>/review/biofaithful/mut/c2mut.py`) wrapping `scorer.decision` so that a C2
  cell, when present, enters rule 1: 211 passed. A variant that raises inside the wrapper turns 2 tests red, so the
  mutant was loaded and never exercised. A rule kept by luck, not by a check.
- **Fix (unverified).** Derive `B_ARMS`, the candidate arms, from the arms table with `not a.hosted`. Have
  `read_instrument` refuse, naming O58, any `rule1_arms` or `rule2_pairs` arm that isn't a non-hosted B arm. Add a
  scorer test with a C2 cell at rate 1.0 asserting C2 is absent from `candidates`, `adopted` and the objective.

### NIT

**BB2. `feedback.py::Sentences.is_world_outcome`, `sentence`: a `never_fed` code is worded as a world outcome instead
of being refused.** `is_world_outcome` is true for `too_small`, so `sentence(Fault(WORLD, "too_small", ...))` returns
the world-outcome sentence, and `test_every_code_place_can_raise_has_its_sentence_or_is_a_world_outcome` asserts
exactly that. "Never fed" (D34) is held only upstream: `too_small` passes M1, so `check_attempt` sets no `fault`.
Failure scenario: a change to M1, or a path that builds a `too_small` fault, silently feeds a world-outcome sentence
and retries on a world outcome; nothing goes red. Fix (unverified): make `sentence` raise for a `never_fed` code, and
change the test to assert the raise.

**BB3. `feedback.py` module docstring, `README.md` table row, `feedback.yaml` header: the claim "built only from fixed
sentences and whole-number indices" is false for step 4, and the no-model-text property test covers only steps 3 and
5.** Step 4's message is `f"{f.agent_text}: ..."`, safe only because of the `Refused.field` invariant in
`src/simcore/core/refusals.py`, which nothing here cites. `test_feedback_never_carries_text_the_model_wrote` drives only
`plan_ref`, `parts_overlap` and `plan_rest`; never a step 4 refusal or C2's `plan_form` path. Failure scenario: a later
simcore change puts an input key into `field` (e.g. `unknown_field (qzkey)`), the spike echoes model text, and no test
goes red. It doesn't happen today: `<scratchpad>/review/biofaithful/probe_step4.py`, with the marker `qz` in six cases
(B0: an extra primitive key, an extra top-level key, a bad material, a bad kind; C2: a malformed plan, an extra plan
key), put `qz` in no message. Fix (verified that the current code passes the added cases, by the probe): state the
step 4 exception and its reason in all three places, and add those step 4 and `plan_form` cases to the property test.

**BB4. `reply.py::convert`: a malformed r1 plan is coded `bad_shape`, a `RefusalCode` spelling, for something the
world never judges.** The brief names no code for a malformed plan, which only C2 (unconstrained) can produce; the build
chose `bad_shape` with cause `plan_form`. The model is fed "`bad_shape: ...`", and S2 in `scorer.cell_metrics` counts by
code alone, pooling these with place's step 4 `bad_shape`. This is the name-sharing round 1's SF-1 warned would carry
plan findings into `RefusalCode` once the loop is adopted. Failure scenario: C2's S2 reports `bad_shape: 14` and nobody
can tell plan-form faults from place's; an adoption that maps the loop's codes onto `RefusalCode` by name sends a plan
verdict to an NPC as `bad_shape`. Fix (unverified): a spike-only code such as `plan_form`, or S2 by (step, code).

## Checked list

1. **Findings never become a `RefusalCode`.** Holds. The package builds no `RefusalCode` from a spike code;
   `check._world` builds one only from stage 1's `a3_scorer_refusals` (`outside_extent`), as stage 1 does. `plan_ref`
   and `plan_rest` are spike-only strings; `parts_overlap` and `parts_disconnected` are §11.3's planned spellings, not
   added to the enum. BB4 is the one shared spelling.
2. **Never `agent_text` an NPC reads, never on an NPC's path.** Holds. `git grep specgen` over `src scripts tests`
   finds only the determinism and isolation registries; an import from `src` would fail
   `test_every_layer_imports_only_the_externals_its_allowlist_names`; `Fault.agent_text` only holds step 4's engine
   text.
3. **Never-perceivable list (§9).** Untouched: none of `support`, `role`, `material_id`, `breached`, `integrity`,
   `loose`, `unstable` appears; r1 uses `function`, not `role` (round 1's SF-2 avoided); the diagnostics are
   `components` and `com_over_base`.
4. **Fixed sentences and whole-number indices only.** Holds, apart from step 4's engine text (BB3).
5. **World outcomes kept out (D36 (3), §11.3).** Holds as the brief rules it; `too_small` never fed (but see BB2); an
   unlisted code raises `KeyError` loudly.
6. **Step 4's `agent_text` fed back.** Doesn't cross the boundary: engine to generator, required by brief §4; O57 rules
   the generator is never the agent.
7. **Diagnostics never fed back.** Holds: `loop.fed` returns only `c.fault`, or `c.rule_faults` in H2 arms.
8. **"Adopt" means into the loop.** Holds: `scorer.py`'s docstring says so; no adoption path exists in code.
9. **C2 never a candidate (O58).** Holds by luck (BB1).
10. **C2 outputs never examples or training data (O97).** Held in code: `pack._check_examples` refuses any examples
    but stage 1's four; C2 runs only on the sealed test set (`records.WHATS["c2"] == ("test",)`), after the freeze;
    `serve.hosted` refuses outright today; the spike has no training path.
11. **Maxim.** Searched, nothing found, no pushback warranted. Ref: the local clone's `origin/main` at 6dd741d3,
    committed 46 minutes before the review (2026-11-30 11:15 -0700), not fetched. Searched `spec generator`,
    `specgen`, `physical spec`, `min_cm`, and `src/maxim/imagination/designer.py` for geometry: `ImaginationDesigner`
    still emits no geometry, so O57 stands.

Scratch files: `<scratchpad>/review/biofaithful/mut/c2mut.py`, `mut/c2probe.py`, `probe_step4.py`. No edits to the
worktree; no gate run.
