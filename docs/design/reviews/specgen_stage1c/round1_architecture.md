# Stage 1c brief design review: Architecture

Scope: `docs/design/research/specgen_spike/stage1c_brief.md` (1,933 words; the only file in `git diff origin/main...HEAD`). I checked it against CLAUDE.md, `docs/architecture.md`, `docs/roadmap.md`, `docs/design/subcell_solids.md`, D36, `stage1b_brief.md`, `src/simcore/core/imagination.py`, and these files on the results branch: O154, lesson 63, `spikes/specgen1b_diag/README.md`, `voxel_survival.json` and `stage1b_results.md`.

Overall: the brief keeps judging specs and leaves the thin-part gap to `subcell_solids.md` S1, so in most places it does not route around the root cause. The exception is §5 item 3. It feeds the cell-centre voxelization outcome back to the generator, which breaks a recorded contract (D36 (3)) and would train the pipeline toward a rule that S1 deletes. Other findings: the brief bases T1 on an arm that stage 1b's rule did not adopt, T3 assumes T2's outcome, and stage 1c has no terminal decision rule.

## Findings

**AR-1 — BLOCKER — `stage1c_brief.md::§5` (item 3, "World survival")**
- **Defect.** The text view tells R which primitives "fill no cell at 0.1 m" and says the part is "thinner than a cell". That is the cell-centre `too_small` outcome. It breaks the contract that stage 1b honoured:
  - `subcell_solids.md` §11.3: "The classes are what a generator may be fed: spec faults … never world outcomes (D36 (3))".
  - §11.3 also says a code "reads the same for a 0.39 m part and a 0.41 m part", never revealing the representation.
  - §11.3 again: "`too_small` is produced by nothing … the cell-centre test disappears with §2.4."
  - `stage1b_brief.md` §4 explicitly kept `too_small` out of feedback.
  - The brief contradicts itself too: §1 says "Stage 1c judges specs, as stage 1b did".
- **Failure scenario.** In T3, R reads "the world can't hold this part yet" and thickens a 4 cm table leg or a clock face to 10 cm or more so it survives the cell-centre rule.
  - The owner judges exact shapes, so labels go down for clumsy proportions, or up because parts became visible. T3's Δ then mixes "does looking help" with "does chasing a temporary voxel rule help". That breaks O154's one question per test.
  - If T3 is adopted, the pipeline carries a habit tuned to a rule S1 removes. After S1, parts between 3 mm and 0.4 m become objects and the 0.1 m cell-centre test no longer exists.
  - It is also the wrong grid. The world's thin-feature bar is two cells of the 0.2 m grid (`world_model.md` §1.1), and S1's threshold is 0.4 m. "0.1 m" is a scoring convention, not the world's rule.
- **Fix (unverified).** Drop item 3. If the view needs a thickness line, report only S1's spec-fault rule (a part under `min_part_thickness_um`, `out_of_range`), which reads the same at any representation. Keep voxel survival a diagnostic that is never fed back, as `voxel_survival.py` already is.

**AR-2 — SHOULD-FIX — `stage1c_brief.md::§2` (T1's baseline)**
- **Defect.** "The baseline for T1 is stage 1b's B3 … which was the best arm." But stage 1b's pre-registered rule decided "R, rule 3, nothing adopted" (`stage1b_results.md`, line 5). H1 and H2 each had intervals reaching zero, and B3 − B0 "has no rule" (results §, item 2).
  - Choosing B3 may be reasonable, but it overrides the frozen rule after the fact. O154 does not record it, and the brief presents it as a carried-forward result.
- **Failure scenario.** A later reader treats H1 to H3 as adopted mechanisms on R. If T1 shows thinking hurts on B3, nobody can tell whether B3's step 5 loop interacts with thinking or whether thinking hurts in general, because the baseline was never decided. "A test that adopts its mechanism makes it part of the next baseline" is already violated at T0.
- **Fix (unverified).** Name this as an owner choice that departs from stage 1b's rule 3, and record it (owner decision list in §10, or a decision record).

**AR-3 — SHOULD-FIX — `stage1c_brief.md::§5` (T3 depends on T2) and §2**
- **Defect.** T3's view item 1 (manifest coverage) and its round inputs ("the manifest") require the T2 manifest. §2 says each test is decided alone and only an adopted mechanism enters the next baseline. Nothing says what T3 is if T2 is not adopted.
- **Failure scenario.** T2 returns a null. T3 must then either:
  - run the manifest call anyway, which puts a non-adopted mechanism into both of T3's arms and changes T3's question; or
  - run without items 1 and 2's part grouping (the contact graph and views are drawn "one letter per part"), a view the brief never specified.

  Either way the build session improvises a contract.
- **Fix (unverified).** State T3's view and round for both T2 outcomes, or make T3 conditional on T2's adoption.

**AR-4 — SHOULD-FIX — `stage1c_brief.md::§4` ("The manifest check") vs §3 ("as stage 1b defined them")**
- **Defect.** The manifest check is "a new step after step 3", fed back "like a plan fault". In stage 1b, steps 1 to 4 refusals fail M1, and plan faults are step 3 (`stage1b_brief.md` §4, "An attempt refused in steps 1 to 4 fails M1"). The brief does not say whether a manifest fault:
  - fails M1;
  - blocks a pass in the loop; or
  - is advisory and only fed back.
- **Failure scenario.**
  - If it fails M1 or blocks a pass, T2's arm has a stricter M1 and buys extra retries that its baseline never gets. Its C1 candidate set differs in definition, not only in quality. The Δ then mixes "listing parts first" with "an extra gate plus more retries", while §3 claims M1 and C1 are "as stage 1b defined them".
  - If it is advisory, the brief should say so.
- **Related gap.** T2 already bundles two mechanisms: the separate manifest call, and the automatic check with its feedback. O154 asks for both, so that is the owner's call. But the brief should say T2 cannot separate them. Plan-first (H1) already wrote a part list for about +0.07 (diag README), so which half matters is the open question.
- **Fix (unverified).** Classify the manifest fault: which verdict it touches, and whether it counts toward a pass. Say that T2 tests call and check together.

**AR-5 — SHOULD-FIX — `stage1c_brief.md::§7` (sizing and the stop) and §2**
- **Defect.** Each test is decided by one paired Δ on C1. Stage 1b's terminal criteria are gone from the brief:
  - precision against `P_q` = 0.8;
  - cost against `C_max` = 10 calls per C1 candidate.

  Nothing says when stage 1c ends with a local caller candidate, or with none. Despite the heading, §7's "the stop" is per-test early stopping only.
- **Failure scenario.**
  - T3 adds up to 3 rounds on top of stage 1b's 3 retries, and T1 triples the token cap. Every test can "pass" its Δ while calls per object and latency climb past what any shipped caller could afford.
  - After T3 (or T4), nobody can say whether R now meets the bar lesson 63 measured C2 against. The open hosted-caller question (§10) cannot be answered either.
  - The brief's own §10 says the stage's purpose changes with that answer ("If yes, stage 1c is about cost"). Yet T1 to T4 measure only local quality, and nothing changes if the owner says yes.
- **Fix (unverified).**
  - Carry stage 1b's precision and cost rule as the stage's exit check, run on each adopted pipeline.
  - Report calls and tokens per C1 candidate per arm.
  - Either make the hosted-caller ruling a precondition of T1's plan, or say the tests stand under both answers.

**AR-6 — SHOULD-FIX — `stage1c_brief.md::§1` ("Specs hold in the world once S1 lands (roadmap)")**
- **Defect.** The brief leans on S1 as the root-cause fix, but the roadmap has no S1 row, owner or trigger. `subcell_solids.md` §1 says only "S1–S6 follow 6.0b", and 6.0b waits on 5b. The roadmap mentions S1 only as K2's trigger and in "until S1 lands".
  - "Specs hold" also overstates. S1 lands representation and store (§13). Statics (S4), acts (S3) and thermal (S2) come later, and §2.3 lists the red gates between them.
- **Failure scenario.** Stage 1c tunes a generator for months against a world that will not hold 55–78% of its primitives, with no scheduled date for the fix. The owner reads "(roadmap)" as meaning a date exists. Under CLAUDE.md's "raise a problem the moment you see it", the gap's schedule is the owner's to set, and the brief hides that it is unset.
- **Fix (unverified).** Say plainly that S1 has no assigned step or trigger on the roadmap, and list "schedule S1, or accept that stage 1c tunes specs the world drops" as an owner decision in §10.

**AR-7 — SHOULD-FIX — `stage1c_brief.md::§2` (T4's trigger)**
- **Defect.** T4 runs "only if placement still accounts for at least a quarter of the misses after T3". The brief does not define the instrument that measures this, and another step depends on that value, so it is contract.
  - Per the diagnostic, theme ticks were set on only 32 of 60 items.
  - The placement count (14 of 48) came from free-text notes coded by one session model with no second coder (diag README).
  - §7 makes notes only "encouraged".
- **Failure scenario.** After T3, the placement share is computed from sparse ticks, or from an ad hoc model coding of notes. Whether T4 runs, the most architecturally significant test, turns on an unvalidated count near the 25% line.
- **Fix (unverified).** Fix the measure now: which themes count as placement, ticks or coded notes, and who codes them.

**AR-8 — SHOULD-FIX — `stage1c_brief.md::§8` (J0's bar)**
- **Defect.** The 0.80 bar is the owner's yes/not-yes stability on the 60 diagnostic items. All 60 were not-yes at test time, so the figure measures only one direction of drift, on a weak-object sample.
  - J0 then compares raw agreement on all 934 items, whose yes rate (509 of 934) differs.
  - Raw agreement depends on base rate, so the bar is not "derived from its source's error" for the population J0 is scored on.
  - A further point the brief does not cover: on R's cells, where yes is about 0.3–0.4, an always-not-yes judge already scores about 0.6–0.7.
- **Failure scenario.** J0 passes on aggregate agreement while getting yes wrong on exactly the R-arm items stage 1c decides on. The judge then labels a test's bulk, and C1 is biased between arms.
- **Fix (unverified).** Report agreement per class (or chance-corrected) and per model/arm. State that the source sample has no originally-yes items.

**AR-9 — NIT — `stage1c_brief.md::§4`, `§5` (what may later ship)**
- **Defect.** The brief calls its code throwaway but never says where a successful mechanism would live. Both new mechanisms re-derive contact through the spike's step 3 `plan_rest` and a 5 cm gap rule:
  - the manifest check;
  - the contact graph in the text view.

  The world's contract for contact is `subcell_solids.md` §5.1/§8.4 (`contact_tolerance_um`, `parts_disconnected`).
- **Failure scenario.** A shipped `ImaginationDesigner` (O57) copies the spike's contact rule. The generator and `imagination` then disagree on what touches, giving a second owner of one rule.
- **Fix (unverified).** Add one line: any shipped version sits on the generator's side of `imagination.parse`/`judge`, adds no check inside the gate, and reads the world's contact contract.

**AR-10 — NIT — `stage1c_brief.md::§2` (T4's contract "written then") and word budget**
- **Defect.** The brief is 1,933 words against a plan's 2,500. T4 (local frames and an assembler) is the piece that touches architecture, and it gets "a later section of this brief". That leaves about 570 words for a section and its folds.
- **Failure scenario.** T4's contract is squeezed to fit, or the budget is quietly exceeded. Its review risks being only a delta on a reviewed brief, without a Bio-faithful pass of its own.
- **Fix (unverified).** Say T4 gets its own design review when written, and possibly its own document.

**AR-11 — NIT — `stage1c_brief.md::§4`**
- **Defect.** The manifest format tag `"m1"` collides with the metric name M1 used throughout.
- **Failure scenario.** Records and run headers saying "m1" become ambiguous.
- **Fix (unverified).** Rename the tag, e.g. `manifest-1`.

## What I checked

**Claims that held:**
- **Voxel-loss figures (§1).** Recomputed from results branch `spikes/specgen1b_diag/voxel_survival.json`. The minimum is S-B2 at 59/163 = 36%; the maximum is C2 at 1776/2281 = 78%. R runs from 545/977 = 55.8% to 689/1054 = 65.4%, and S from 36% to 49%. All match.
- **Diagnostic counts (§1).** Results branch `spikes/specgen1b_diag/README.md`:
  - 35/48 semantic, 21 missing part, 13 another object, 14 placement, 4 world types;
  - placement by arm, B0 6 to B3 1;
  - 32/60 labels kept;
  - 48/60 kept yes/not-yes (= 0.80).
- **Budget (§3).** `src/simcore/core/imagination.py::Budget` gives 500 kg, 3 m and 32 primitives. Matches.
- **O154 order and scope.** The four tests match the record, as do C2 as reference, the judge validated before labelling, assemblies out of scope and the hosted-caller question open. One-question-per-test is the stated aim, and AR-3/AR-4 note where it slips.
- **R's verdict.** `stage1b_results.md`: R rule 3, nothing adopted; S rule 2, H3. The brief's "H3 adopted on S only" is correct. See AR-2 for the baseline.
- **Stage 1b's open items (§9).** They are recorded in the roadmap's Off-the-path row as pending the owner's ruling, so they are not silently deferred. This held.
- **LLM output never writes cells.** Stage 1c, like 1b, scores specs offline. No `src/` change is proposed, and nothing places into a running world.

**Checked against contracts:**
- `subcell_solids.md` §2.2, §2.4, §11.3, §13 and D36 (3) were checked against §5 item 3 and found violated (AR-1).
- `stage1b_brief.md` §4's feedback rule (no `too_small` or world outcome fed back) was confirmed.
- Step 3 plan faults fail M1 in stage 1b, which is the basis for AR-4.
- `docs/architecture.md` "Imagination: specs, not assets" and roadmap Phase 6: the generator sits on the world's side and validated specs are derived deterministically. Nothing in the brief contradicts this beyond AR-9's ownership note.

**Roadmap:**
- `docs/roadmap.md` (results branch) has no S1 row and no trigger. S1 appears only via K2's trigger and "until S1 lands" (AR-6).

**Not checked:**
- I did not read the sealed test set or other worktrees.
- I did not run any code or model.
- I did not check Maxim. No claim in my lens depends on it.
