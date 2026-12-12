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
