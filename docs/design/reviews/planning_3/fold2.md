# Planning 3, fold 2 (the final fold)

The author's fold of the delta round (tree `b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9`): the ten new SHOULD-FIXes,
A-S7 (left open by the Architecture delta) and the thirteen new NITs, one line each, "id — what changed where — status
(author's)". **Under the README's stop rule no round followed this fold: every status below is the author's, and the
fold is unreviewed.** Each fix was checked against the tree at `91120b1` first; what was run is named. Briefs are
under `docs/plans/next_steps/`; "README" is this folder's. The coordinator's citation rule was applied too: the 5b
design's review is cited as `phase1/bodies-design`, `docs/design/reviews/bodies/README.md`, questions 1–4, with no tree
id (README question 2, the roadmap's 5b row, and `fold1.md`'s E-S9 line, which says so).

## SHOULD-FIX

- **A-S7** — `content_store.md` item 1 and `6_0b_fuel_objects.md` item 4: W2, T9 and the rod axis belong to whichever
  of the store and 6.0b merges second, the first tree holding both `SpecId` and spec v1; if the store merges first it
  builds at v0 and leaves them to 6.0b, saying so in its review README. 6.0b's files gain the store's `SpecId` module
  for that case; the store's exit-test comment reads "W2, T9 if 6.0b merged first"; the README's reconciliation row and
  question 6 say the same. The Architecture delta's corrected fix was taken as written; the tree agrees
  (`checklists.md`'s "Content identity" names 6.0b, and both briefs carry that section as state). — fixed (author's)
- **AD-S1** — README question 3: if the half adapts under (b) with Q1 widened, its contract-first commit waits for the
  design and the half is critical-path again; the recommendation is now (b) with the design leaving §6.3's SEM-slot
  and lane text and §11.1 to the half. `sem_5a_half.md`'s "If the 5b design is still open" paragraph follows the
  ruling either way and tells the session to warn the owner if it must wait. — fixed (author's)
- **AD-S2** — `k2_poses.md` item 1 links `world_model.md` §1.1 (the thin-feature rule's one owner, with its fuel
  exception) and `kinematics.md` §2.2 and applies them to moving parts, never restating them. — fixed (author's)
- **AD-S3** — `chemistry_v1.md` item 1 and files, `6_0b_fuel_objects.md` item 5, README question 1: the scene's
  ambient refusal is landed by the second of chemistry v1 and 6.0b to merge; chemistry v1's files gain `scene.py` and
  every repository scene for that case; 6.0b never declares the cap. The next-steps table is unchanged: it owns order,
  and neither order is forced, so the briefs carry the rule. — fixed (author's)
- **BFD-S1** — `sem_5a_half.md` one job, items 4 and 5, README question 3, `agent_line.md` item 2. Verified first:
  `intent_log.SEM_SLOTS` has eight fields and no law version; `laws` is in `WORLD_KEYS`, and `replay.py:56-59` refuses
  a changed one before line 63 computes `found["sem"]`. Now: law versions are named as the world part's `laws`, never a
  SEM slot, and no SEM `laws` slot may be added; `lanes` is the empty set in a shipped world; `rows`, `vocabulary`,
  `id_maps` and `stimulus_schema_version` are null, filled by `phase1/agents`; each `constants` member gets a named
  source step in one state item in "The SEM stimulus laws" (the half's files now allow two items there); item 5's
  plant is a toy row's bumped `derivation_version` under an unchanged law tuple, proved red by restoring `EMPTY_SEM`;
  the agent line's handed-on list adds the four slots. README question 3 tells the owner the "each law's version" half
  of the evidence was wrong; the reading itself stands. — fixed (author's)
- **ED-S1** — `planning_sweep.md` item 1 and exit test: the allow file must exist and hold no blank line
  (`test -s "$a"; ! grep -qx '' "$a" || exit 1`), and each entry is the kept line's own text. Ran on today's tree from a
  script copy: a missing file, a file with a blank line and a one-entry file each go red; a file holding every hit's
  text goes green. — fixed (author's)
- **ED-S2** — `6_1b_torch_pilot.md` item 3: the replay golden is re-recorded on CI's Linux image (O152 (4), O153 (2))
  with its break named, never on a Mac; its files name `tests/fixtures/replay/`. `sem_5a_half.md`'s trailer says the
  same if the header moved. — fixed (author's)
- **ED-S3** — `6_1b_torch_pilot.md` item 5 spells the markers `TEMPORARY(phase2/6-2)` and corrects `torch_pilot.md`
  §10's row with it (in its files). Ran `lint_markers.TEMP_TARGET` on `phase2/6.2`, `phase2/6-2`, `phase2`: False, True,
  True; `_marker_problems` checks only the phase number and the file's listing, not the step. Recorded against TP2 for
  the owner to confirm (README question 13). — fixed (author's), pending the owner's confirmation
- **PD-S1** — README question 1, (c)'s added cost, and `chemistry_v1.md` item 1: §4.2's 10⁻⁹ s⁻¹ definition and the v0
  loader's `RATE_FLOOR_PER_S` check are replaced under (c) by k(T_cut)·t ≤ ε, weighted per reaction, the existing
  refusal test rewritten, a `CHEMISTRY` rule change carried by v1; left in place the two checks are disjoint for
  `PMMA1`. Under (b) only the constant moves. — fixed (author's)
- **PD-S2** — `6_1_solid.md` item 8: the study runs only against references exact in the continuum limit (thick-slab
  t_ig and the erfc profile with the back face at T₀ in the window; for a finite slab the constant-flux finite-slab
  series), with §6's lumped thin row a model check whose bar is derived from q″L/(3k). `6_0b_fuel_objects.md` item 2:
  the contact study runs against the finite-skin series or a Richardson-extrapolated skin run; the semi-infinite 39·ΔT
  is a model check per dx with a bar derived from the far-boundary error (22–50% of ΔT at 25 mm, the Physics delta's
  run). Not run on any solver here. — fixed (author's)
- **WD-S1** — `imagination_budget.md` items 3 and 4 and files: `protocol.py::place_verdict` named as a caller relying
  on `validate`'s default (verified: `protocol.py:264`; `protocol.FROZEN` pins five other files, not `protocol.py`). Its
  edit waits on README question 14; if refused, `validate` keeps its default and the exit test allows its signature
  line. Stage 1b's files are not widened without that ruling. — fixed (author's), the scope pending question 14

## NIT

- **AD-N1** — `6_1b_torch_pilot.md` files add `CLAUDE.md`'s Layout lines for `exposure.py`, `deposit.py` and
  `world.py`. — fixed (author's)
- **AD-N2 / ED-N2** — `imagination_budget.md` intro: "before 6.0b (which judges spec v1 against this budget), step 7
  and `phase1/agents`", as the next-steps table says. — fixed (author's)
- **BFD-N1** — `sem_5a_half.md` item 3: "item 10's unbound plants". — fixed (author's)
- **ED-N1** — `planning_sweep.md` exit test: grep A joined to the `place` grep, both through the allow file. — fixed
  (author's)
- **ED-N3** — `agent_line.md` files: "a Phase 3 item for BF5 if its probe finds one". — fixed (author's)
- **PD-N1** — `6_1_solid.md` item 9: the run's cap past the latest `t_out` by §9.2's margin. — fixed (author's)
- **PD-N2** — README question 1 (b) and `chemistry_v1.md` item 1: each T_cut derived from r_f must still clear
  T∞,max + δ or the set is refused, so (b) declares the same cap; §6's rows restated under (b) as under (c). — fixed
  (author's)
- **PD-N3** — `chemistry_v1.md` item 1 and files: the validation line (cite a room-temperature stability figure, or a
  Known gap with k(T∞,max)·t), with `docs/known_gaps/`. — fixed (author's)
- **WD-N1** — `sem_5a_half.md` item 2 and files: under (a), the half corrects the merged 5b design's intent-log and
  vocabulary version numbers in place. — fixed (author's)
- **WD-N2** — README question 6: one digest scheme bump, the store's; 6.0b's fuel members add no bytes when empty
  (`fire_solid.md` §5.4). 6.0b item 4's `SpecId` change is named "not a scheme bump". — fixed (author's)
- **WD-N3** — `7_protocol.md` item 3: every earlier version's wire fixtures stay committed, each refused by version.
  — fixed (author's)
- **WD-N4** — `content_store.md` exit test: `git merge-base --is-ancestor origin/main HEAD` before the `SCHEME`
  comparison. — fixed (author's)

## Also corrected

- README question 1: "two orders under 2.5%" now reads "a factor of about 89" (0.025 / 2.81e-4, the Physics delta's
  run).
- README questions 13 and 14 are new; questions 1, 2, 3 and 6 were corrected. A-N1 and A-N6 keep the Architecture
  delta's deferrals and triggers; W-S9's `spikes/specgen1c/` half keeps the Wire delta's.

## Where a reviewer was judged wrong

- None outright. WD-S1's claim that `protocol.py` is part of stage 1b's frozen scoring code is half right:
  `check_frozen` lives there, but `protocol.FROZEN` pins five data and split files, not `protocol.py`. The edit is still
  routed to the owner (question 14), since it widens the budget step's files.

## What was reconciled

Moved from the README for its word budget; read from `git log`, `gh pr view` and the tree at `91120b1`.

| Item | State | Where it goes |
|---|---|---|
| 6a | done: #110, `2109aa1` | its open items: below |
| 6b | done: #112, `0a92ba0` | the budget's home; §5.1's per-record semantics (trigger kept: the next per-record law); the stale `place` names (the sweep) |
| 6.0a | done: #114, `27a36da` | chemistry v1; Physics D2 (question 1); its NITs keep their triggers (6.0b, materials v1, 6.2) |
| Content identity | done: #117, `da21113` | the content store step; A4, W9 (the sweep); T6, W6, D1 (the store); W2, T9, the rod axis (the second of the store and 6.0b); BF4 (agents); BD3 (SEM 5a half); W11 (S1) |
| Lock 1.3.5 | done: #111, `721df8c` | its left items keep their triggers |
| 6c | done: #120, `cf6f01b`; #121, `836fce2` (the golden's apt retries) | carried to checklists "Step 7", "Step 9" and "Step 5a"'s SEM half, as its README says |
| 6a's checkpoint-check item | closed by 6c (O153 (1): a checkpoint carries its run's `Identity`) | — |
| 6a's `region_ids_exhausted` | open | 6.0b (fire's refusal codes) |
| 6a's A6 (split `tick_digest`'s byte scheme) | open: 6c's reader takes the scheme name only, so the trigger didn't fire | step 9, the next caller |
| 6a's W4 (`client/…/FIELDS.md` region note) | open | step 7 |
| The bounds refusal of an imagined object | open, gate red | 6.0b (spec v1 refuses geometry out of range); the lost geometry: S1. The sweep rewrites the gap's `closes_at` |
| 6.0a's W-N5 (`boundaries.md` §8.2's licence table omits two files) | open | the sweep |
| Slice 3 | parked (#113); its open findings wait for the entry re-check after slice 2's verdict | unchanged |
| Running | the 5b design, slice 2, the converter's deletion, stage 1c step 3 (#128), #133, #134, #135 | not this session's |
