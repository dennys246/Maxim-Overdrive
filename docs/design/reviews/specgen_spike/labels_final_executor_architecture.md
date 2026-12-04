# Labels final round: Executor and Architecture (2026-11-29)

Verbatim, except scratch and home paths redacted to `<scratchpad>` and `<home>`. Reviewed: `e83ae11..f0cd427`. Its status table sets the delta round's fold statuses (O25).

---

## Labels final round: Executor and Architecture, phase6/specgen-labels at f0cd427

I found no BLOCKER. There are three SHOULD-FIX findings. Two delta findings come out open, not fixed: Delta N5 (the split put lines over 120 back in) and Delta S1's failure scenario, because errata E8 and E17 were never pointed at O99.

**What I ran**
- `-k m9` from `spikes/specgen/`: 2 passed. The full `test_spike.py`: 75 passed.
- `scripts/lint_standards.py`: PASS, 0 findings (24 rules enforced by a check, 27 by review).
- Mutation proof, on a `git archive` copy in `<scratchpad>`. I put back `index.get(k)` without the refusal, and `test_m9_per_good_spec_pays_for_unlabelled_failures_and_leaves_m8_out` went red at line 783, the `pytest.raises`. Just deleting the `raise` also goes red, because `index[k]` then raises `KeyError`.
- A line-set diff of `10e5f36:results.md` against the core plus all `stage1/*.md`.
  - Every old line that no longer appears is either a path rewritten one level deeper or one of 13 non-path edits: lines 4, 34, 44–45, 47–48, 183, 223, 260–261, 264, 266–267. The author says 12; the difference doesn't matter.
  - The only real changes in meaning are "One" becoming "Two code changes to scoring" (which is accurate) and the dropped "Owed", replaced by pointers to O97.
- A resolver over every backticked path in the core and sub-files, read relative to each file. All `../` and `../../../../../` paths resolve. The only paths it couldn't find are bare file names and repo-rooted paths, which the old file used the same way.
- The headline table against `dev_labelled.json`, `dev_full.json` and `heldout_full.json`: M1, M2, M3, M4, M5, M6, M7, M8, M8 closest fit, §6 and M9 all match after rounding.

## Status table (O25, set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Delta S1: E8's basis without a ruling | **fixed** (the ruling); its failure scenario is still **open** (S2) | O99 and `stage1/diversity_closest_fit_cost.md` record the owner's ruling and give the literal figures (27,165 / 74.4 s; 11,177 / 249.9 s). The `good_on_labelling_sets` docstring cites O99. `spikes/specgen/errata.md` is unchanged: see S2. |
| AW S4: lesson 50's title | **fixed** | The title and the lead say "judged only partly, or not" / "not judged fully". The slug keeps the old wording, which is right because a slug is an id. |
| AW N1: out-of-tree paths | **fixed** | `results_fold.md:42–43` adds the note that the reviews were committed and that `_durable` is outside the repository. |
| Delta N1: "a few" | **fixed** | "fewer than 10, discarded" appears in the README, in `stage1/method.md:33` and in O98. |
| Delta N2: licence paragraph order | **fixed** | The third-party paragraph is now last in `ASSETS_LICENSE.md` and says neither this file nor `LICENSE` covers third-party code. |
| Delta N3: `null` and n = 1 | **fixed** | `diversity_closest_fit_cost.md` says "each on one good spec (n = 1)" and "R has no trend cells (`null`)". |
| Delta N4: a missing sample counted silently | **fixed** | `ScoreRefused` is raised on any missing drawn key. I verified red under mutation (above). Values are unchanged when nothing is missing (`index[k]` equals `index.get(k)`), and the delta round recorded no missing keys. |
| Delta N5: unwrapped lines | **open** (regressed in f0cd427) | 10e5f36 rewrapped the lines, but the split's edits are over 120 again: `results.md:4` (125) and `results.md:55` (132). |

`is_good`'s `Sample | None` and its `s is not None` check are now dead code on this path, because the refusal comes first. That is a NIT and needs no action.

## Findings

### SHOULD-FIX

**S1. Three records cite `results.md` for numbers that now live only in sub-files.**
- Where:
  - `docs/known_gaps/fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a.md:19` cites M5's "126 of 577 … 183 of 732". Those numbers are now only in `stage1/world_side.md`.
  - `docs/known_gaps/whether-an-imagined-object-fits-in-the-world-can-depend-on.md:18` cites M3's 126/683 and 334/1,125 refusals and the 0.76 half-cell ratio. Those are only in `stage1/world_side.md`; the core headline has only 0.90 and 0.84.
  - `docs/lessons/49-…:12` cites 219/165/103, 584 of 638 and 150 of 637. Those are only in `stage1/posthoc.md`; the core gives only "487".
- The brief's check ("citations that name sections still resolve") passes, because these three name no section. But their evidence has moved out of the cited file, and `world_side.md:8–10` itself says "the two Known gaps named below carry these numbers".
- Failure scenario: someone auditing a known gap opens `results.md`, searches for "577" or "0.76", finds nothing, and reads the gap as unsupported. The planning session would do exactly this.
- Fix (unverified): repoint the three records at `stage1/world_side.md` and `stage1/posthoc.md`, then run `scripts/records.py index`.

**S2. `spikes/specgen/errata.md` still says the literal reading that O99 overturned.**
- E8 (line 24) still says "computed on the labelled set only". E17 (line 33) still says "per good spec on the labelled set … Author's reading, for the owner to confirm".
- The errata are where the plan's readings are recorded, and this is the same reading the delta's S1 failure scenario named. Now O99 and the errata say opposite things about one contract, and neither points to the other. That breaks the one-owner-per-contract rule (CLAUDE.md, B36).
- The delta proposed an E18-style errata entry. O99 was filed in the decisions log instead, and the errata were left alone.
- Failure scenario: stage 1b's scorer reads E8 and computes the cost per good spec over labelled samples only. S's cost then comes out a third of the true figure, and stage 1b's cost comparison against stage 1 is biased.
- Fix (unverified): add a ruling row or note on E8 and E17 citing O99, the way E18 was done, and mark E17's "for the owner to confirm" as confirmed.

**S3. The headline table's M6 row drops "plain prompts", undoing the ED N1 fix.**
- `results.md:24` says "'yes' among labelled paired specs". The figures (n = 65 and 113) are `m6.paired/*/plain`, which leave out the `hard: shape` items. `stage1/labels.md:14–15` says "plain prompts" correctly.
- Failure scenario: a reader takes 0.11 to cover all 67 of S's labelled paired specs, and can't reconcile it with §6's "Labelled yes" column.
- Fix (unverified): "M6, 'yes' among labelled paired specs, plain prompts".

### NIT

- **N1. `docs/design/decisions/npcs_and_sem/O98-…`** is dated 2026-11-28 and titled as that day's ruling. But it also states "the fewer than 10 labels already given on the SVGs are discarded", which the owner ruled on 2026-11-29 (labels_fold, Delta N1). It also states the ray-cast check (0.21%) as part of the ruling, though that is a measurement. Failure scenario: someone reconstructing what was ruled when gets the date of the discard ruling wrong. Fix: put "(2026-11-29)" on that sentence.
- **N2. `O99-…`** says the literal reading gave S-A3 "a third of its real cost". "Real" is the author's framing, not the ruling: the owner ruled what E8 means, not that the other reading is false. Fix: "a third of its cost per good spec under the ruling".
- **N3. `results.md` Headline, M3 row** gives only the scene-offset ratios (0.90 / 0.84). It leaves out S's half-cell ratio of 0.76, which is the one figure where the offset changes the outcome, and doesn't say the ratio is among M1 passes. The headline flatters S's voxel fidelity. Fix: show both offsets, or say "scene offset".
- **N4. The sub-file headers.** Each has the boilerplate "Rates are the plan's: prompt-clustered 95% bootstrap intervals", including `method.md` and `posthoc.md`, which hold no such rates (`posthoc.md`'s intervals are §6's best case). This is harmless but inaccurate. Fix: drop the sentence from those two.
- **N5. Merge 85774a1.** I found no conflict.
  - O97 and the decisions index were regenerated (lint passes).
  - `stage1b_brief.md:4` cites "§6, decided" and `:20` cites "Post-hoc", and both resolve: the core's "Post-hoc" keeps item 2, the `out_of_range` analysis.
  - `stage1b_plan.md:118`'s labelling page agrees with O98's "redesigned for the next round".
  - `posthoc_note_tags.json`, which the core cites as #90, is on the branch from dd4ddf2.

Nothing in the tree was edited. The only scratch I wrote is under `<scratchpad>`.
