# Stage 1c brief, delta 1: Architecture and Bio-faithful integration

I set these statuses from the tree at 5a7de34 (`stage1c_brief.md`, 2,350 words; `stage1c_j0.md`, 603 words; O156; `round1_fold.md`). The citations resolve at 1733a20.

## Statuses

| Finding | Status | Evidence |
|---|---|---|
| AR-1 | fixed | §5: the view has four items and none is survival. "Every item reads the spec only. The view never states what the world holds (D36 (3))." §1: "never shows the model this (O156, D36 (3))". See NEW-1 for a residual path through item 4. |
| AR-2 | fixed | §2: "T1's baseline is B3 … the owner's choice over stage 1b's rule 3 (O156)". O156 (2) records it. |
| AR-3 | fixed | §5 item 1: "each part (the list's under T2, else r1's plan parts)". I checked that B3 has r1 plan parts: `instrument.yaml` `rule2_pairs` makes B3 = B2 + H3 ⊃ H1, and `pack_04.yaml` H1 delta gives `parts` with `rests_on`. So item 2's chains and item 4's letters exist under either T2 outcome. |
| AR-4 | fixed in part | §4: the list check "decides no M1 or C1 verdict" and "an attempt with one doesn't pass the loop". §2: "T2 tests the call and its check together". What is left: §3 still says "Stage 1c's new checks decide no M1", while §4's list-call refusals fail M1 (NEW-3). Also, the `on` clause duplicates step 3 (NEW-4). |
| AR-5 | fixed in part | §7: "The stage's exit … precision against `P_q` = 0.8 and calls per C1 candidate against `C_max` = 10, as stage 1b's §8 defined them, plus the latency". §6 reports calls, tokens and wall time per C1 candidate per arm. What is left: the brief never says whether T1–T4 stand under both answers to the hosted-caller question. §10 still says "With it, stage 1c is about cost and C2 is the bar", yet no test measures cost as its question, and T1 isn't made to wait on the answer. |
| AR-6 | fixed | §1: "the roadmap gives it no step or trigger yet (§10)". §10 asks the owner to rule on "whether `subcell_solids.md` step S1 gets a roadmap step, or stage 1c tunes specs the world drops". "Specs hold" is gone. |
| AR-7 | fixed | §7: "A not-yes carries one main reason: missing part, another object, placement, proportions, world type or other. T4's trigger reads the owner's labels only". §2: "the owner's trigger to run a test, not an outcome bar". See NEW-6 for the count it rests on under a judge. |
| AR-8 | fixed | `stage1c_j0.md` §3: κ, "on the population the judge will label: R's C1 candidates", the 0.80 "not used", "agreement per class and per arm". A separate concern about the new bar is under NEW-7. |
| AR-9 | fixed | §9: "A mechanism that ships sits on the generator's side of `imagination.parse` and `judge`, adds no check inside the gate, and reads the world's contact rule (`subcell_solids.md` §5.1, §8.4)". Both sections exist (§5.1 Contact, §8.4 Placement). |
| AR-10 | fixed | §2: "T4's contract is its own document, with its own design review." CLAUDE.md requires Bio-faithful on any architecture design anyway. |
| AR-11 | fixed | `parts-1` is used throughout. grep finds no "manifest" and no `m1` tag in the brief. |
| BF-1 | fixed | Same text as AR-1. O156 (1) records D36 (3) standing over O154's item. |
| BF-2 | fixed | §3 "The fences": cites O57 and "Stage 1b's feedback rule holds (`stage1b_brief.md` §4) … nothing that becomes a `RefusalCode`, `agent_text`". It names the one exception (model-written part names, held to r1's pattern, "inside the generator's loop only. Step 2 strips them before `place`"). §5: the five lines are "built by code from fixed sentences". The round re-serializes "without `name` or `intent`". I checked `feedback.yaml`: `world_outcome` names no code and `never_fed: [too_small]`, and `check.py:46` says `too_small` passes M1. So a round line saying "failed M1" never carries `too_small`. |
| BF-3 | fixed | §3: "Its outputs never become examples, prompts or training data". §10: "A 'yes' amends O58". One citation slip remains (NEW-5). |
| BF-4 | fixed | §6 reports wall time per call and per C1 candidate per arm, and says "T1's thinking lengths go to OD-I12's row" (OD-I12 exists, roadmap :217). The owner deferred the ceiling (O156 (4)), with the hosted-caller answer as its trigger (§10). Lesson 36's measured 520 s per call is still not cited, which costs nothing contractual. |
| BF-5 | fixed in part | The rename is done, and §9 says "A positive T2 is evidence for O57's Phase 6 question". What is left: Maxim's list-then-design sites (`simulation/narrator.py::generate_scene_manifest`, `imagination/designer.py::_apply_archetype_scaffold`) aren't cited. Nor is the gap between the furniture-only `function` list that `parts-1` reuses and Maxim's functional archetype vocabulary. It's a NIT, and the Phase 6 design can pick it up. |

## New findings

**NEW-1, SHOULD-FIX: `stage1c_brief.md::§5` item 4 (the three views), where the view can still show "this thin part vanishes", D36 (3) / O156 (1)**
- **Defect.** Item 4 draws "character grids at 10 cm, one letter per part". The fold added a tie rule ("the lowest part index taking a shared grid cell"), which implies a raster, but the brief never says when a part marks a character cell. The obvious implementation samples each cell's centre against the projected primitives. That is the same cell-centre test O156 (1) just removed from the view, at 10 cm instead of 0.1 m.
- **Failure scenario.** A 4 cm clock hand or a 3 cm chair leg covers no 10 cm cell centre in the top or front view, so R sees a part listed under item 1 as "present" but missing from every drawing. It thickens the part until it draws. That is AR-1's failure scenario again: chunky parts tuned to a representation threshold. It also means "reads the spec only" holds in letter but not in effect.
- The tie rule has a second problem: the lowest index wins a shared cell, not the nearest surface. A top view of a table whose legs are parts 0 to 3 then shows legs drawn over the tabletop, so it is an X-ray, not a view. Depth order is mechanism and can go to the build checklist.
- **Fix (unverified).** State the occupancy rule in `view-1`'s contract. A part marks every character cell its projection overlaps by any positive area, so no part with a primitive is ever absent from a view, and a test plants a 1 cm part and sees it drawn.

**NEW-2, NIT: `O156-stage-1c-round-1-rulings.md` ("Why")**
- **Defect.** "four of the six lenses found the voxel item against D36 (3)". Only three did: AR-1, BF-1 and WI-1. A grep of `round1_trust.md`, `round1_executor.md` and `round1_determinism.md` finds no D36 finding, and the fold table itself writes "TB (none)".
- **Failure scenario.** A later reader weighs the ruling's support on a count the reviews don't bear out.
- **Fix.** Say three, in a fresh amendment if the record is already treated as frozen.

**NEW-3, NIT: `stage1c_brief.md::§3` ("The checks") vs `§4` ("Its refusals")**
- **Defect.** §3 says "Stage 1c's new checks decide no M1 and no C1 verdict". §4 says "A sample whose list never passes makes no geometry call and fails M1, in every denominator."
- The choice in §4 is sound, but §3 now states the opposite. The parts-list refusals (`parts_read`, `parts_ref`, `parts_budget`) are a new M1 failure path that B3 doesn't have.
- **Failure scenario.** T2's report cites §3 to claim M1 is "as stage 1b defined it" across arms, when T2's arm has an extra way to fail.
- **Fix.** Narrow §3 to "the list check and the view decide no M1 or C1 verdict; a list that never passes fails M1 (§4)".

**NEW-4, NIT: `stage1c_brief.md::§4` ("The list check"), one rule with two owners**
- **Defect.** Code inserts the list as r1's plan parts, "each `on` resolved to indices". Step 3's `plan_rest` then checks every `rests_on` contact and refuses at M1 (`stage1b_brief.md` §4: steps 1 to 4 fail M1).
- The list check, after step 5, checks "each `on` holds as step 3's `plan_rest` judges contact" again. Any attempt that reaches it has already passed that rule, so its `on` clause can't fire. It also states a second feedback form ("the part's index and name") for a fault that `feedback.yaml`'s `plan_rest` sentence already reports by index.
- **Failure scenario.** The build implements and tests an unreachable branch, or the two feedback forms drift.
- **Fix.** Make the list check the `count` clause alone, and let step 3 own `on`.

**NEW-5, NIT: `stage1c_brief.md::§3` ("The reference"), a citation**
- **Defect.** "Its outputs never become examples, prompts or training data (O58)." O58 rules local-first and hosted as opt-in. The no-examples rule is O97's ("under O58 it is never the caller candidate, and its outputs never become examples or training data"), and O109 repeats it, citing O97.
- **Fix.** Cite O97, or "O58, O97" as `stage1b_brief.md` :133–134 effectively does.

**NEW-6, NIT: `stage1c_brief.md::§7` ("Labels") with `stage1c_j0.md::§4`, a small count behind T4's trigger**
- **Defect.** If J0 passes, the owner labels only a seeded 20% of a test. T4's trigger "reads the owner's labels only", so the quarter is taken from roughly a fifth of the last test's not-yes items. That could be a dozen or so near the 25% line, and the brief doesn't say which arm's labels count.
- It is the owner's trigger, not a bar, so this is a NIT. But T4 is the most architecturally significant test.
- **Fix.** Name the arm(s), and say the count and its interval are reported beside the trigger.

**NEW-7, SHOULD-FIX (outside my lenses; flagged for the Executor and Determinism readers): `stage1c_j0.md::§3` ("J0 passes")**
- **Defect.** The judge passes only if the one-sided 95% lower bound of its κ against the owner's first labels is at or above the owner's own test–retest κ, taken as a point estimate.
- A judge exactly as consistent with the owner as the owner is with themself would have an expected κ near κ_owner. Its lower bound would then sit below κ_owner by roughly the interval's half-width. So J0 requires the judge to beat the owner's own repeatability by that margin, and it treats κ_owner's 60-item sampling error as zero.
- **Failure scenario.** J0 fails by construction and the owner labels every test. That is the stated fallback, so nothing is unsafe, but it spends the J0 budget and the owner's hour on a bar that almost can't be met. The design never says this was intended. I didn't compute the expected half-width, since I don't have R's C1-candidate count in the validation part.

**On the split into `stage1c_j0.md`.** The split follows a real responsibility. J0 validates a measuring instrument, and the stage consumes only its pass/fail and the audit rule. The stage's own vocabulary stays with the stage: the main-reason list is owned by brief §7, and J0 §1 links to it. Combined, the two files are 2,953 words, so the split also keeps the brief under budget. I don't read it as a budget dodge, because the seam is genuine. Three prose restatements cross the seam, all NIT under B36:
- "A model labels in place of the owner only after J0 passes (O154) … If J0 fails or doesn't run, the owner labels every test" appears in both brief §8 and J0's preamble.
- "T4's trigger reads the owner's labels only" appears in both brief §7 and J0 §4.
- J0's spend cap is an owner decision in both brief §10 and J0 §5.

Fix: keep each in one place, J0 for the first and third and brief §7 for the second, and link from the other.

**O156 consistency.** The brief does not misstate O156 (1), (2) or (4). §7 heads "The rule (O156)" but adds two looks with O'Brien–Fleming bounds and the correlation source, which O156 (3) doesn't rule. They are compatible, but they are the author's, not the owner's. That's a NIT: attribute them.

## What I checked

- **The fold, read whole.** `git diff 1ac54fe 5a7de34` in full: the brief, J0, O156, the two generated indexes and `round1_fold.md`. Both briefs were read whole at 5a7de34. Word counts: 2,350 and 603, both within the plan budget.
- **D36 (3)** read from its record. O57, O58 and O97 also read from their records; that is the source of NEW-5.
- **Stage 1b's fence.** `stage1b_brief.md` §4 (the steps, M1, feedback, the fence, the scored-attempt rule) and §8 (`P_q`, `C_max` at :163).
- **The spike's code.**
  - `spikes/specgen1b/feedback.yaml`: `world_outcome` names no code, and `never_fed: [too_small]`.
  - `check.py:46` and `loop.py:8`: `too_small` passes M1 and is never fed back.
  - `solids.py`: `touches`/`joined` is the one contact rule. So "step 3's `plan_rest`" (§4) and "step 5's contact rule" (§5) are the same rule, not two.
  - `packs/pack_04.yaml`: H1/H2/H3 deltas, r1's `parts`/`rests_on`, and the part-name pattern `^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$`.
  - `instrument.yaml`: arm composition.
  - `labelpage.py`: it builds on stage 1's `build3d.py` page, which is consistent with J0 §1 and O100.
- **Contracts and roadmap.** `subcell_solids.md` headings §5.1, §8.4 and §11.3. Roadmap at 5a7de34: OD-I12 at :217, and S1 has no row (it appears only as K2's trigger at :91), which matches the brief's §1 claim.
- **The voxel count.** `round1_trust.md`, `round1_executor.md` and `round1_determinism.md` grepped for D36, survival and voxel. Only Executor mentions voxel survival, as a figure check, not as a D36 finding. That is the basis for NEW-2.
- **Maxim.** I didn't re-read it this round. BF-5's sites are from my round-1 read at b96c6bc09, and no new Maxim-dependent claim entered the fold.
- **Not done.** I didn't open `_durable/` or any other worktree, and ran no code or model.
