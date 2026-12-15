# Delta round, Architecture lens: the third planning session's fold 1

**Trees:** round 1 read `65502c6811b37c3f0844f3c8daa49abcef87c280`; this round reads the fold's tree
`b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (the worktree's index, checked with `git write-tree`), on `origin/main`
`91120b1`. **Date:** 2026-12-12. **Read:** the delta (`git diff 65502c6 b62f33b -- . ':!…/round1_*'`), `fold1.md`,
the README's order, questions and stop rule, every brief in full where my findings touched it, `torch_pilot.md` §10,
`checklists.md`'s "Content identity" spec v1 item, `rules.md`'s CI line. Statuses are mine, read from the tree (O25).
This is the last round: a new BLOCKER would go to the owner. There is none.

**A correction to my own round 1 first.** A-S7's proposed fix ("the store owns W2, T9 and the rod axis whatever the
order") was wrong, and the fold took it as written. It moves the gap instead of closing it; see A-S7 below.

## Status of round 1's findings

| Id | Status | Evidence (tree `b62f33b`) |
|---|---|---|
| A-B1 | fixed | `6_1b_torch_pilot.md` item 3 retires `HeatSource`, `sources`, `source_exposure`, `Deposit` as one recorded break with the writer rows and `content/items/torch.yaml`; item 5 lists `solid.py`'s markers under Phase 2; files take §10's non-† rows by link plus `deposit.py`, `exposure.py`, `world.py`, `checkpoint.py`, `physics.py`, the design sections and Phase 2's list; `data/world/torch.yaml` is gone; the exit test refuses the four names in `src/` and the four gates in `tests/`. One residual, AD-N1. |
| A-S1 | fixed | Roadmap prose (both tables) now names the next-steps table as the owner of order and triggers and the README as reasoning only; the Phase 1 table's column reads "trigger: the next-steps table"; the README's order table is a reasoning paragraph that links it. I accept the author's position on the briefs' "Start when" lines: `rules.md`'s brief form makes each brief self-contained, and a copy of one's own trigger is tolerable if it matches. It already doesn't in one place (AD-N2), which is the cost of that choice. |
| A-S2 | fixed | Every brief now says "every CI job read as `rules.md` says (six jobs since O169)" and its Ids section defers to `rules.md` until question 9 is ruled, so no brief contradicts the governing file. The dated count is acceptable: "every" governs, the count is a dated fact. Note for the owner: `rules.md`'s "all five jobs" (line 68) is false today regardless of how ids are ruled; tying its correction to question 9 is the author's choice, not a dependency. |
| A-S3 | fixed | `imagination_budget.md` item 2 names `boundaries.md` §12 item 4 (O23) as the owner and corrects §10's "engine defaults" line and §6.3's header list in place to link it; all three are in its files. |
| A-S4 | fixed | `spikes/specgen1c/` is out of the files; item 4 names its three files as stage 1c's open item and keeps `DEFAULT_BUDGET` alive until they move; the exit grep reads `spikes/specgen/` only. |
| A-S5 | fixed | README question 3 states the clash under (b) with Q1 widened and asks which side adapts; `sem_5a_half.md` carries the rule. The question is correct but not complete: AD-S1. |
| A-S6 | fixed | `sem_5a_half.md` "First: the contract, then measure": the contract edit with the owner's rulings is the first commit, read before code, then the measure-and-cut at about 1,500 lines with its source. |
| A-S7 | open | `content_store.md` item 1 takes W2, T9 and the rod axis "whichever of you and 6.0b merges first"; `6_0b_fuel_objects.md` item 4 disclaims them. If the store merges first, spec v1 doesn't exist yet: "a v0 spec's id written `v1:`" (the migrated v1 form's id), the rod axis under spec v1's structural parts and the `role` default can't be tested, and when 6.0b later builds spec v1 its brief says they are the store's, already merged. `checklists.md` still assigns them to "the step that builds spec v1's `Format` (6.0b)". The gap now opens in the store-first order instead of the 6.0b-first one. My round-1 fix caused this. **Fix (unverified):** the step that merges second owns them, since it is the first tree holding both `SpecId` and spec v1: both briefs say so in one sentence, and the README's reconciliation row reads "the second of 6.0b and the store". |
| A-S8 | fixed | `k1_shift.md` has "What depends on the 5b design's open questions" (Q1 sections, Q4 and `pose_um`); its collision list names the protocol, the log and the SEM half; README question 2 names K1 and the store. |
| A-S9 | fixed | K1's files name every repository scene with `spikes/slice2/`, keep `tests/fixtures/formats/` goldens committed and refused; K1 tells the slice 2 session before pushing. |
| A-S10 | fixed | `9_save_v0.md` item 1 serializes "every member `sim_core.md` §9 lists at your base". |
| A-S11 | fixed | README question 2 lists `bodies.md` §14 Q5; 6.1b item 6 records `douse`'s Known gap; step 8's audit asks whether the exit needs `douse` and leaves the pull-forward to the owner. |
| A-N1 | deferred | Author's NIT call: the line keeps (a)'s grep with a comment naming the replacement. Trigger: question 5's ruling; under (b) or (c) the brief's line is rewritten with the ruling, before the step starts. |
| A-N2 | fixed | 6.0b gains "First, measure"; the ~1,500-line threshold cites 5a's PR 4b (O113) in 6.0b and the SEM half; 7 and 8 cite `audit.md`'s 4b measure. |
| A-N3 | fixed | README: the SEM half is on the critical path "only under question 3 (a)". (AD-S1 shows one more case.) |
| A-N4 | fixed | Question 2 reads "Its Q1 (scope: which owner sections 5b edits)". |
| A-N5 | fixed | With A-S9. |
| A-N6 | deferred | Author's NIT call: the README's "whichever merges second adapts" covers the 5b row. Trigger: whichever of this PR and the 5b design merges second. |
| A-N7 | fixed | BF3 left the SEM half; step 7 item 3 closes the player's half on the host recorder's paths, `agent_line.md` item 2 the agent port's. |
| A-N8 | fixed | `k2_poses.md`'s exit test asserts no "until K2" is left in `subcell_solids.md`. |

**Owner questions:** question 3 is correctly framed as a question and names the O113 change as the owner's ruling,
but is incomplete (AD-S1). Question 2 is now complete for my lens (Q1, Q3, Q4, §14 Q5; K1 and the store named).

## New findings in the fold's diff

### SHOULD-FIX

**AD-S1. `docs/plans/next_steps/sem_5a_half.md::First: the contract, then measure` with `::If the 5b design is
still open…`, and `README.md::Question 3`: two folded rules combine to put the half back on the critical path, and
question 3's recommendation says the opposite.** A-S6's fold makes the first commit "the contract edit (items 2 and 3
in `sem_stimuli.md` §5 and `boundaries.md` §6.3)", read before any code. A-S5's fold says that under the 5b design's
Q1 widened the half puts its §6.3 and §11.1 text "after the design merges", and question 3 recommends exactly that
("(b), with the half's §6.3 and §11.1 text after the design merges, because it takes the half off the critical
path").
**Failure scenario:** the owner rules (b) and the 5b design widens Q1. The half's first commit needs §6.3 (the
per-lane header shape, item 2), which waits for the design to merge; code waits for that commit. So the half starts
in effect after the design merges, as under (a), and 5b's code (which waits on the half) waits on it: the half is on
the critical path, the one thing the recommendation was chosen to avoid. The owner rules (b) on a stated benefit
that, in that branch, isn't there.
**Proposed fix (unverified):** question 3 says that under (b) with Q1 widened, "the half adapts" makes the half
critical-path again (its contract-first commit edits §6.3), so the recommendation is "the design leaves §6.3's SEM-slot
and header-lane text and §11.1 to the half"; or the half's contract commit states the header shape at
`sem_stimuli.md` §5 only and links §6.3 once the design merges, if §5 can own that shape. The brief's rule follows
whichever the owner picks.

**AD-S2. `docs/plans/next_steps/k2_poses.md::Scope 1`: the fold tells a new design note to restate a contract
another document owns.** The added text says the composition note "restates that fuel parts are exempt from the
thin-feature rule while a structural part under 0.4 m is an S1 object (`world_model.md` §1.1; `kinematics.md`
§2.2)". `world_model.md` §1.1 is that rule's one owner (CLAUDE.md names it so).
**Failure scenario:** K2's note copies the rule; a later ruling amends §1.1 (S1's thin-part threshold, say), and the
K2 note keeps the old wording, a second statement of one contract that B36's prose check can't see.
**Proposed fix (verified by reading `world_model.md` §1.1's role in CLAUDE.md):** "links `world_model.md` §1.1 for
the thin-feature rule and its fuel exception, and applies it to moving parts", never "restates".

**AD-S3. `docs/plans/next_steps/chemistry_v1.md::Scope 1`, `6_0b_fuel_objects.md::Scope 5`, `README.md::Question 1`:
under ruling (c), the scene's ambient-cap refusal has no owner if 6.0b merges before chemistry v1.** Chemistry v1
declares T∞,max and δ ("held by the loader") and says "the scene's refusal of a warmer ambient lands with 6.0b's scene
bump"; 6.0b item 5 carries "the ambient cap it declares"; chemistry's files have no `scene.py` (question 1: "unless
chemistry v1 takes `scene.py`"). The next-steps table orders chemistry v1 only before 6.1, and 6.0b only after 5b's
code and the budget step: neither is ordered against the other.
**Failure scenario:** 5b's code lands while D2 is still being argued; 6.0b merges with no declared cap to refuse
against (or declares its own, a second owner of T∞,max); chemistry v1 then declares the cap and points at a scene bump
that has already shipped. A scene at 35 °C loads under a T_cut set for 20 °C, and §4.2's quiescence is false again
with no gate. Likelihood is low (chemistry can start now, 6.0b is far off), the consequence is a silent physics
claim.
**Proposed fix (unverified):** the second of chemistry v1 and 6.0b to merge lands the refusal (chemistry v1's files
gain `scene.py` and the scene's version bump for that case), or the next-steps table orders chemistry v1 before
6.0b. One sentence in each brief and the table row.

### NIT

- **AD-N1. `6_1b_torch_pilot.md::Files you may touch`:** item 3 deletes `source_exposure` (`exposure.py`'s subject),
  `Deposit` and the heat sources, but `CLAUDE.md`'s Layout describes `exposure.py`, `deposit.py` and `world.py`
  ("heat sources") and isn't in the files; `torch_pilot.md` §10 omits it too. Every later session reads a stale map.
  Fix: add `CLAUDE.md`'s Layout lines for those modules. Trigger: 6.1b's start.
- **AD-N2. `imagination_budget.md::intro`:** "Finish before step 7 and `phase1/agents`", while the next-steps table
  (the owner) and 6.0b's brief now put the budget before 6.0b too (E-N5's fold). The first copy drift A-S1 predicted,
  made in the same fold. Harmless today (6.0b's brief stops without it), but fix it: "before 6.0b, step 7 and
  `phase1/agents`". Trigger: the fold.

## Counts

Round 1's 20 findings: **17 fixed** (A-B1, A-S1–A-S6, A-S8–A-S11, A-N2–A-N5, A-N7, A-N8), **1 open** (A-S7, caused
by my own round-1 fix), **2 deferred** (A-N1, A-N6, author's NIT calls with triggers), 0 rejected.
New: **0 BLOCKER, 3 SHOULD-FIX** (AD-S1–AD-S3), **2 NIT** (AD-N1, AD-N2).
