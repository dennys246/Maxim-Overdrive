# NPC-authoring note: review rounds

Round 1 (2026-12-12, at `f6c505c`): six lenses, reports `round1_*.md`. Totals before de-duplication: 8 BLOCKER,
32 SHOULD-FIX, 22 NIT. The Architecture report's header says 5 SHOULD-FIX; it holds six.

The owner re-ruled four points the BLOCKERs reopened (O168): Q1 (lives in Overdrive's world; labels by path), Q2
(a lived-path verdict gates the design, OD-B17), O166's scope (shipped NPCs only) and shipping (homes stay where
lived).

**Author's fold claims** (the delta round's reviewers set each status, O25):
- Exp 64 tests the written path (Executor X-B1, Architecture A-B1, Wire W-B1, Bio-faithful B2, Determinism hand-off):
  §1, NA1, §4 OD-B17, §5 Q2, O168.
- Provenance labels (Wire W-B2, Bio-faithful B1, Executor X-S2, Trust TB-3): §1, §2, NA3, OD-B16, lesson 67.
- Shipped agent home against §5.3 (Trust TB-1, Architecture A-S5, Wire W-S4, Determinism SF-3): NA3, §5.
- Scene speech laundered as lived; no gate for a life (Trust TB-2, TB-4): NA2.
- Exp 64's persona (X-S1, A-S1, W-S2, Bio-faithful S1): §1, §2, O168's correction.
- Scenes in Maxim's world; "accelerated" (W-S3, Bio-faithful S4, S5, S8, Determinism SF-2): NA1, NA3.
- Twin method (Determinism SF-1, NIT-2, NIT-3; Bio-faithful S7): NA5.
- Log and rerun artifacts (Determinism SF-3, SF-4, NIT-1): NA3, NA2.
- Missed Maxim plans; per-agent NAc (Bio-faithful S3, N3): §1, NA4, OD-B14, OD-B15.
- Disposition sensors (Bio-faithful S2): §2. Backstory promise (S6): §2 as a measured bar.
- Persona check unnamed (Trust TB-5): §2 makes it the design's; no backlog row, since nothing ships yet.
- Content safety, privacy, licence (Trust TB-6): NA1's owner paragraph; O158 ordering in NA2.
- Range refusal site (TB-7), adversarial set (TB-8), training-data rule (X-S6): NA4, NA2.
- Crucible caveats (X-S3, Bio-faithful N1): §1. The Exp 36 claim was not checked and is not cited.
- Unmerged citations (X-S4, A-N2, W-S1, X-N7): header and inline PR marks.
- First slice has no row (X-S5, W-S5): roadmap section and §5 Q2 hand it to the third planning session.
- Maxim asks kept only in the plan (A-S6): OD-B14 to OD-B17 in the roadmap and the foundations plan.
- O166 without an owner section (A-S3): not folded; O166 binds shipped NPCs, and Phase 4's design is its owner when it
  opens. O166's title (A-S4, W-N1, X-N4): O168 states the reading; the record is left as ruled.
- §8.1 surface (A-S2): NA1 says the design amends it.
- NA6 restating CC6 (A-N1), "refused" reversed (W-N3, X-N2): NA6 cut to the editor and its one rule.
- O14 mis-cited (X-N3): §5 Q5, O168. O167 restating the table (A-N3, W-N2): left; O168 amends it.
- Agent-step counter (X-N5), `capture` overstated (Bio-faithful N2, X-N6), both prompt paths (Bio-faithful N4),
  full Maxim paths (X-N1), the stale checked-at sha (W-N3): NA3, §1, §2, header.

## Delta round (2026-12-12, on `1ff1b95..170484a`)

Six lenses, reports `delta_*.md`, with round 1's statuses set by the reviewers (O25). Round 1: 51 fixed, 4 deferred
(W-S4, Bio-faithful S8, Trust TB-5, TB-6), 7 open (X-N1, A-S3, A-N3, W-N2, Bio-faithful S4, TB-3, Determinism SF-2).
New: 1 BLOCKER (Bio-faithful D1: a written fact reaches the prompt by recall and credits until GL3.B1's flag), 17
SHOULD-FIX, 16 NIT. The owner ruled Q7 on D1 (O168: no written facts on a shipped NPC yet). Under the stop rule
(`docs/code_review.md`) there is no third round; the fold below is the author's, unreviewed. Edit to a report:
`delta_architecture.md`'s two "lessons 64 to 69/66" ranges were reworded so the lesson-citation lint passes.

**Author's fold claims for the delta, unreviewed:**
- D1, NF-1, NF-2, DA-4, DX-N4 (credit and recall): §2 "No written facts", §1 provenance, O168 Q7, lesson 67.
- D2, D5, D7, DX-S1, W2-S2 (seed-memory `apparatus` stated as Maxim's): §1, §2, NA3, O168, lesson 67, OD-B16.
- DX-S2, DA-2, W2-N3 (OD-B14's target): §1, OD-B14 as a proposal.
- DA-3, W2-N1 (plugin plan Phase 4): §1, NA4, OD-B15 as a new ask.
- D3, D4, D6, DA-5 (OD-B17): §1, §4, OD-B17 as a question to the crucible's Roy-1 Adversarial, after GL4 S1, off the
  ledger, with a trigger; the revisit clause in O168 and §5.
- W2-S1, DA-1, A-S3 (circular scene runner; Phase 4 not bound): Phase 4's cradle writer is the scene runner, and a
  Phase 4 bullet binds its NPCs to O166 and O168.
- W2-S3 (labels have no path into Maxim): NA3, OD-B16.
- NF-3, NF-5 (text written into the world; log redaction; adversarial pass criterion): NA2.
- NF-4 (Q5 trigger): §5, O168.
- D-S1, D-S2, SF-2's rest (before tier A; clocks; tier 3): NA3 "After tier A only" and its determinism bullet; NA5.
- D-N1 (byte check): NA5. S4 (which path): NA1. D8 (narrator writes, thresholds): §2.
- DX-N1, W2-N2 (body path), DX-N2 (B5 range), DX-N3 (opt-in): §1, NA3, NA2. DX-N1 (Roy-2c gloss): §1, NA3.
- A-N3, W-N2 (O167 names the plan's table as the ruling): O167's lead sentence now names O168 and the records.
- DA-6 (O168's title): the title carries the "until".
