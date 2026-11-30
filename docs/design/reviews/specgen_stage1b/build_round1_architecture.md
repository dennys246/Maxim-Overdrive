# Stage 1b build, review round 1: Architecture

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: root cause, layer and owner, one
owner per contract, separation of concerns, and whether the build implements the brief, the plan, O97 and O101 as
written.

## Summary

The layering is sound. Nothing in `src/` or `scripts/` imports the spike (`git grep specgen1b -- src scripts` finds only
the two ruff lines in `prepush.sh`); the diff leaves `spikes/specgen/` untouched; the instrument (`instrument.yaml`,
`feedback.yaml`, the checks) sits outside the pack; step 5's findings are plain strings in `faults.Fault`, none a
`RefusalCode`, none reaching anything an NPC reads; one pure function, `check.check_attempt`, serves both the loop and
the scorer; O101's four rulings are applied as written; every DA and A row of fold 2 holds in the tree.

The problems are in what the freeze and the pack reader hold. The manifest covers every root module, including code
the plan requires to change after the freeze (C2's hosted client is the clear case). `read_pack` enforces less of the
brief's §6 contract than the tests assert, and the tests read only `pack_01.yaml`. `--decide-skip` allows a cut the
plan didn't pre-register. Three readings of `subcell_solids.md` that the document leaves open live only in the README
and docstrings, not in the header block every run carries, and haven't gone to the document's owner.

Counts: 1 BLOCKER, 4 SHOULD-FIX, 3 NIT. `pytest spikes/specgen1b/tests`: 211 passed.

## Findings

### BLOCKER

**A1. `freeze.py::frozen_files` (with `run.py::provenance` and `scorer.py::load`): the freeze covers every module and
data file, not the instrument list plan §7 names, so work the plan schedules after the freeze breaks it.** Plan §7
freezes conversion, the plan check, step 5, the diagnostics, the loop, the scorer and the labelling sets, the
`function` list, the feedback sentences and the seeds. `frozen_files` hashes every root `*.py` and `*.yaml`, so it also
covers `serve.py`, `run.py`, `labelpage.py`, `probe_grammar.py`, `recount_d6.py`; `freeze.write` refuses to overwrite;
every run calls `freeze.check` first; `scorer.load` refuses any run file whose `head["frozen"]` differs from the tree's.
Failure scenario 1: plan §9 leaves C2's provider, model and spend cap to the owner, before the final test (plan §5);
`serve.hosted` refuses "isn't built … once the owner names them". Building that client means editing `serve.py` and
`run.py`'s c2 path after the freeze; `freeze.check` then refuses every run, the final test's B arms and A3 rerun as
well as C2. The only way through is to delete and rewrite `freeze.sha256`, so the final test runs under a different
manifest from the iterations', and the freeze's guarantee is gone. Failure scenario 2: the page's resume is untested
(README); if it fails at k = 2, fixing `labelpage.py` has the same effect, and `scorer.load` then refuses every earlier
iteration's run files. Fix (unverified): the manifest lists plan §7's files by name, leaving out the host side
(`serve.py`, the CLI wiring), the page and the one-off tools; each run still records them through its header's
`spike_tree` hash. Building C2's client before the freeze fixes only scenario 1.

### SHOULD-FIX

**A2. `pack.py::read_pack` (`_check_instructions`, `_check_examples`): the brief's §6 contract is held for pack 1 by
tests, not by the reader for later packs.** The brief requires every arm to say parts "may touch", never overlap; the
three example forms to encode the same four objects; `function` to be the instrument's list (§3). `read_pack` checks the
schema's function enum and the examples' prompts, not the "may touch" sentence, whether r1 and r1_h3 encode r0's
geometry, or the H1 delta's prose list. The tests that check these read the constant `PACK` (`pack_01.yaml`). Verified:
a copy as `pack_02.yaml` with "Primitives may touch or overlap.", `pack: 2` and the prose list starting "one of chair,
leg" was accepted by `read_pack`, and B1's instructions carried both text edits. Failure scenario: pack 2, written after
the freeze with no test run against it, brings back stage 1's invitation to overlap in every arm, or shows a function
list the grammar refuses. Fix (unverified): move the invariants into `read_pack`: each arm's text contains "never
overlap" and not "touch or overlap"; each example's r1 and r1_h3 forms convert (`reply.convert`) to r0's spec; the H1
function list fills a `$functions` slot from `inst.functions`.

**A3. `solids.py` (module docstring), the README's "How the cited laws are read": three readings of `subcell_solids.md`
laws are in no run header and haven't gone to that document's owner.** (1) Curved-side contact: §4.1's "along each face
axis" has no meaning for a cylinder's side; the build reads it as the face length within the tolerance. (2) Overlapping
parts count as joined for §8.4's "contact path". (3) Side contacts count for §8.4's path, though §8.1 builds islands
"from bearing contacts only" (side contacts carry no load). Each decides step 5 verdicts, so C1 (read by rule 1, H1 and
H2) and H2's feedback (the treatment). Each is a law `subcell_solids.md` owns. Delta 1's D4 fix says the header carries
"every value it copies"; `instrument.yaml::subcell_solids` holds the commit, tolerance, quantum and base, not these
readings, frozen only as `solids.py`'s bytes in `spike_tree`. Brief §8 lets M1, S1, C1 be rescored later; H2's Δ can't
be. Failure scenario: S1 reads §8.4's path as bearing contacts only (consistent with §8.1); every handle or rail held only
by a side face becomes `parts_disconnected`; Phase 6 adopts H2 on a Δ whose feedback taught a connectivity rule `place`
won't apply, and no record says stage 1b read it differently. Classification: (1) is a mechanism §4.1's text forces;
(2) and (3) are contract points §8.4 leaves open; none has an owner ruling. Fix (unverified): add the three readings to
`instrument.yaml::subcell_solids`; raise (2) and (3) (and (1) as a note) with `subcell_solids.md`'s owner, for a
ruling before the freeze or as a recorded S1 question; pair with the `src/` cross-check delta 1 named.

**A4. `scorer.py::parse_args` (`--decide-skip`), `labelsets.py::test_items` (`cut_s`): the rule can run on a set of
models the plan didn't pre-register.** Plan §5: the only pre-registered cut is S's C1 labels, decided before any test
label is drawn; then rule 1 and rule 2 run on R alone. `--decide-skip` accepts R too; `require_labels` checks only the
models decided; a `--cut-s` draw writes nothing into the key. Failure scenario: R's labelling runs long, someone runs
`--decide --decide-skip R`, and the rule is decided on S alone, a post-hoc cut the plan forbids, reported as the result.
(A `--cut-s` draw scored without skipping S fails safely in `require_labels`.) Fix (unverified): write `cut_s` into the
test key's header at draw time; the decision reads the skipped model from there, accepts only S; drop the free flag.

**A5. `prompts.py::slice_ids`: the slice draws only from the possible strata, a pre-registration change made in code and
the README, not the plan.** Plan §4 and brief §7: 20 of stage 1's 150 dev prompts, `default_rng(1000 + k)`. The code
first filters to the possible prompts. The reasoning is sound (rule 1 and rule 2 read possible prompts only), but the
plan is the pre-registration: someone recomputing iteration k's slice from the plan's text over all 150 ids gets
different prompts, and the filter changes the population the objective is tuned on. Fix (unverified): state the filter
in plan §4 before the freeze, as the author's text or an owner line.

### NIT

**A6. The same value in two places.** `feedback.yaml`'s `out_of_range.reach` says "300 cm", `instrument.yaml::reach_cm`
holds 300; `arms.py::B_ARMS` and `instrument.yaml::rule.rule1_arms` both list the arms (C1 computed over the first,
decided over the second); `prompts.py::POSSIBLE` copies `labelling.POSSIBLE`; `check.py::_world` restates
`protocol.classify`'s bounds-check lines; `feedback.yaml::place_codes` hard-codes world limits (500 kg, 300 cm, 32
primitives, the materials) that `data/` owns.

**A7. `__init__.py` appends `spikes/specgen` to `sys.path` at import time.** The gate's pytest session includes these
tests, so for the whole session `protocol`, `score`, `geometry`, `generate` resolve to stage 1's modules from any test;
an installed package of one of those names would silently take their place. Scoping the path in a conftest, or
importing stage 1 as a namespace, would be narrower.

**A8. `stage1b_brief.md` §7 contradicts O101 (2).** The brief still lists the feedback sentences as part of the pack,
which O101 overrules; a reader of the brief alone gets the overruled version unless that line cites O101.

## Contract readings

| Reading | Where | Mechanism or contract | Ruled? |
|---|---|---|---|
| O101 (1): the 300 cm refusal in every B arm, B0 included | `reply.convert` | contract | yes; applied |
| O101 (2): feedback sentences a frozen file, not the pack | `feedback.yaml`, `freeze` | contract | yes; applied (brief stale, A8) |
| O101 (3): one `plan_ref` sentence per cause; S2 counts the code | `plan.py`, `feedback.yaml`, `scorer` | contract | yes; applied |
| O101 (4): "floor" by a primitive in the base | `plan.plan_rest` | contract | yes; applied |
| Curved-side contact | `solids._face_patch_above`, `_arc_above` | mechanism forced by §4.1's text | no (A3) |
| Overlap counts as joined for §8.4's path | `solids.judge` | open contract point | no (A3) |
| Side contacts count for §8.4's path | `solids.touches` | open contract point | no (A3) |
| `plan_rest` reads "touches" as joined | `plan.plan_rest` | mechanism | not needed |
| The slice draws from possible strata only | `prompts.slice_ids` | pre-registration | not in the plan (A5) |
| A parse failure fed back and retried, with a new sentence | `loop`, `feedback.yaml` | mechanism (brief §4's loop end) | not needed |
| World outcome: one sentence, no code; `too_small` never fed | `feedback.yaml` | follows brief §4 | not needed |
| Step 4: `agent_text` plus a fixed sentence (A3 sent the code alone) | `feedback.sentence` | brief §4: "its code and sentence" | not needed |
| C2 unbuilt, refuses | `serve.hosted` | plan §9 | yes; but see A1 |

## Fold 2: status of the DA and A rows (set from the tree, O25)

| Id | Status | What the tree shows |
|---|---|---|
| DW1, DA6 (B1's retry after a plan fault) | fixed | `loop.fed` returns the plan fault in every arm, B1 included (`test_each_arm_feeds_back_what_the_brief_says`) |
| DA1, DW4 (two meanings of "part") | fixed | brief §3 defines both index spaces; `rules._with_parts` and the rule-fault sentences name both |
| DW2, DA8 (check order; floor) | fixed | `check.check_attempt` runs read, convert, plan (on converted geometry), bounds check and `place`, then step 5; "floor" is §8.4's base (O101 (4)) |
| DW3, DA2 (`outside_extent`) | fixed | in `world_outcome_codes`; one sentence, no code; the A3 rerun uses stage 1's `generate.run_sample` |
| DW5, A6 (first refusal or every fault) | fixed | steps 1 to 4 return one fault (`plan_ref` before `plan_rest`); `rules.faults` reports every step 5 fault; S2 counts each |
| DW6, DA5 (C0 and C1) | fixed | `Outcome.c0_candidate`, `c1_candidate`; `cell_metrics` and `labelled` report both for every cell, A3 rerun included; `decision` reads C1 |
| DA3 (§11.2, §12; O97 amends O56) | fixed | O97 has `amends: [O56]`; `subcell_solids.md` names stage 1b at fdbe02a, unchanged to 56609d1; pack 1 says "may touch" (later packs: A2) |
| DA4 (the revision step 5 previews) | fixed | `instrument.yaml` names fdbe02a and the copied values; headers carry them; the readings it lacks are A3 |
| DA6 (H2's extra attempts) | fixed | brief §2, §4; the scorer reports `attempts_mean` |
| DA7 (one pack, fair arms) | fixed for pack 1 only | common text with disjoint deltas enforced; `objective` the mean of the four B arms; same objects in all forms tested on pack 1 only (A2) |
| DA9 (what M1 means) | fixed | brief §5; `Checked.m1_pass` is stage 1's M1 |
| DA10 (O97's parenthesis) | fixed | O97 cites §11.3 and §12 |
| DA11 (the base the plan stands on) | fixed | base 56609d1 is #91's merge; `results.md` carries "§6, decided" |

Scratch: `<scratchpad>/review/architecture/try/packs/pack_02.yaml` (the mutated pack). No edits to the worktree.
