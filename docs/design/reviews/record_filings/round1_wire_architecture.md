# Review: `phase1/record-filings` (Wire integrity, Architecture)

Base `fcbecf7`, uncommitted tree. **No BLOCKER. 3 SHOULD-FIX, 5 NIT.** Blinding is clean.

## What I ran and read

- **Regeneration.** I copied the tree, without `.venv` or `.git`, to `<scratchpad>/review_filings/tree` and made it a throwaway git repo there. In that copy, `scripts/records.py index` printed "16 generated file(s), 326 record(s)" and git showed no diff afterwards. So every regenerated file in the diff equals a fresh run.
- **Lint.** `scripts/lint_standards.py` in the worktree: `PASS (0 finding(s))`. `git status` showed the same 17 entries before and after.
- **M3 recount.** I wrote `<scratchpad>/review_filings/m3_either.py`, which counts, spec by spec, how many specs are refused at either offset, using `score.py`'s own `_voxel_m3` on the current tree. It gave S-A3 683 specs, 126 refused, 191 refusals, and R-A3 1,125 specs, 334 refused, 433 refusals. No committed score output holds the per-spec count, so this was the only way to check it. The run left `spikes/specgen/__pycache__/` behind (ignored by git, timestamped by my run). I deleted it, and the tree is as I found it.
- **Other numbers.** I checked the remaining numbers against `scores/dev_full.json` and `scores/posthoc_boxes.json`:
  - M5: S has 597 accepted, fire on air 0.0335 so 577 lit, and 126 censored at turn 30. R has 884 accepted, fire on air 0.172 so 732 lit, and 183 censored.
  - M3 ratios: 0.897 and 0.756 (S); 0.840 and 0.837 (R).
  - Boxes: 487 = 219 + 165 + 103, 584 of 638 inverted axes, 637 first-attempt replies leading to 131 accepted and 19 `too_small`, and R's 40.
- **Sources read:**
  - `docs/design/reviews/npc_inspector/rulings.md` (NI1–NI9)
  - `docs/plans/body_standard_note.md` §2 (R1–R6) and §5 (BS1–BS6)
  - `docs/design/npc_inspector.md` headings and §8–§10
  - `docs/design/records_layout.md` §4
  - `scripts/lint_records.py::_owner_sections`
  - `spikes/specgen/score.py::m3`
  - `plan.md`'s arms table
  - `git log` for `704dd10` (#82, merged 2026-11-27 19:01, before #84)

## Task checklist

1. **Id mapping is right.** NI1–NI9 map to O82–O90 and BS1–BS6 map to O91–O96, each record citing its row. Every date is 2026-11-27 and every `who` is the owner. Bodies match their rulings, except for the points below.
2. **Front matter parses** (the lint passed). The `owner_section` cells for O82, O83, O85–O88 and O91–O96 match their rulings. O84 and O90 differ (NIT 1). Every named section exists in `npc_inspector.md`: header, §1, §3, §5, §7, §8, §9. The lint checks only that the path exists, not the section (`_owner_sections`). I checked the sections by hand.
3. **Numbers:** all match exactly. **Claims:** see SHOULD-FIX 1.
4. **Blinding: no leak.**
   - Nothing in the diff states or bounds the paired-set M1 or degeneracy counts, the slack analysis, or how many labels would flip §6.
   - The M3 and M5 numbers are full-dev cell figures already published in `results.md`. The paired set (30 prompts × 4 samples) can't be derived from them.
   - The edits to `results.md` touch only the M3/M5 intro and "Owed". The roadmap sentence says only that §6 waits on the labels.
5. **Regeneration and lint pass.** These citations resolve: `reviews/npc_inspector/rulings.md`, `plans/checklists.md`, `docs/plans/body_standard_note.md`, `docs/design/research/specgen_spike/results.md` and `704dd10`.

## SHOULD-FIX

**S1. `docs/lessons/49-…md` (body and title) overstates causes that `results.md` calls open.**

`results.md` Post-hoc item 1 says:
- the faults are "consistent with an encoding confusion, and equally with a capability limit … no arm separates the two";
- the half-of-min rule "is a heuristic, and only that example was read by hand".

The lesson goes further in several places:
- **Corner and size.** The lead says "boxes written in the wrong shape". The evidence says "584 of its 638 inverted axes …, a size written where a corner belongs", stated as fact. The consequence treats corner/size confusion as established and calls both changes "levers that cost no training". They are untested candidates.
- **"barely steers it."** Two problems:
  - Nothing separates steering from resampling: no arm retries without feedback.
  - `results.md` says "the retries, A3, are the largest step for both". S goes from 0.29 under A2 to 0.55 under A3 on code-only feedback. A reader can't square that with "barely steers".
- **"For Maxim's refusals and agent text, the same holds."** The refusal codes and `agent_text` belong to simcore (`src/simcore/core/refusals.py`, plan.md's "A3's feedback"), not Maxim. "The same holds" is an untested generalisation.

**Failure scenario:** a later planning session or a pushback to Maxim cites lesson 49 as evidence that code-only refusals don't steer and that format is the cause. The spike tested neither. Lesson bodies can be amended later, but the amendment trail would show the overclaim was filed.

**Fix (unverified):**
- Reword the lead to "consistent with a format confusion (corner versus size), not yet separated from a capacity limit".
- Make the "quarter" sentence descriptive: 150 of 637 end passing after code-only retries, with no no-feedback control.
- Reconcile the wording with A3 being S's largest step.
- Write "the world's refusals a Maxim agent reads".
- Recast the levers as untested candidates for a new plan. Consider retitling, since a title may change with an `amended` entry.

**S2. O87 binds contracts other documents own, but only the inspector's log lists it.**

O87 says it binds "the world log's speech and the audit record's guest text, whose owners take the change". `npc_inspector.md` §8 places the audit record at `boundaries.md` §6.1. Yet O87 lists only the `npc_inspector` log, with `owner_section` §5 and §8, and has no `also_in`. The rulings file itself says NI2–NI9 "change contracts that other documents own".

O87 also overstates the state of things. §8 says those edits are *proposed* to their owners and "none is made here". "Whose owners take the change" reads as if the owners have already taken it.

**Failure scenario:** someone editing the audit record in `boundaries.md` §6.1 reads the boundaries log, never sees the stranger-save stripping rule, and changes the contract against a live ruling. Decision files never change once merged, so this has to be right now.

**Fix (unverified):**
- Add `also_in` for the owning log(s), boundaries and any other, with `owner_section` cells there. The mechanism exists: `boundaries/O3`, `O31`, `O4`.
- Or reword to "the owners of those contracts take the change at their build step (`npc_inspector.md` §8)".
- Consider also recording O87's relation to O17 (guest speech purged on request).

**S3. Text that says "not yet filed" goes stale the moment this branch merges.**
- `docs/design/reviews/npc_inspector/rulings.md`, "Not yet in the decision logs … this table is the record until then".
- `docs/plans/body_standard_note.md` §5, "each is filed as an `O` decision after step 4 merges".
- `docs/design/npc_inspector.md` §8, the "NI6's handover rule … filed as an `O` decision after step 4" bullet, and §10, which points only to `rulings.md`.

**Failure scenario:** a reader trusts `rulings.md` as the record. The decision logs become a second copy, and the one-owner-per-contract rule is broken.

**Fix (unverified):** replace each stale sentence with a pointer to O82–O90 or O91–O96. The word count stays flat or shrinks, so the budget for existing design documents holds.

## NIT

- **N1. O84 and O90 `owner_section` cells.**
  - O84's cell is "§1, §9". NI3's "What it changes" names "`npc_inspector.md` §1 tags; `plans/checklists.md` at that step". §9 is only where the tests are listed. Either drop §9 or say why it's there.
  - O90's cell is "§7", but NI9's "What it changes" is "none: v3's §7 already holds this". You could defend §7, since that's where the contract lives, but the brief's rule says a ruling naming no change gets `[]`. Pick one rule and apply it to both.
- **N2. O91's title adds "SEM".** It reads "part-level SEM body spec", but BS1 says "part-level body spec". R1 does describe what Maxim senses through SEM, so the meaning is close. The exact wording would be safer in a record that never changes.
- **N3. The two Known-gap additions don't say "dev".** The 683, 1,125, 577 and 732 figures are dev counts. The M3 addition also drops `results.md`'s caveat that the ratio mixes `too_small` refusals with thin volume lost by placed specs. A reader may take 0.76 as pure thin-feature loss. Add "(dev)" and the caveat.
- **N4. `results.md` M3/M5 intro: "Both gaps below carry these numbers since R3".** No gap appears below. The bullets below only name them. Suggest "The two Known gaps named below carry these numbers (`docs/known_gaps/`)".
- **N5. Placement and formatting.**
  - O91–O96 are filed in `npcs_and_sem`, which is reasonable while no design doc owns the body standard. Neither the note nor the brief records who chose that log. Say so in the PR text.
  - Lesson 49's body has one line far over the file's usual wrap, the one ending "…gives `out_of_range` 40 times. *Consequence:* before".

## What is clean

- Regeneration is exact and the lint passes.
- Every number in lesson 49 and the gap additions matches its source exactly, including the M3 per-spec counts, which I recomputed.
- Bodies of O82, O83, O85, O86, O88, O89 and O92–O96 carry their rulings without added or dropped commitments. O83's "#82 (`704dd10`) before step 4" checks against the log.
- No blinding leak.
