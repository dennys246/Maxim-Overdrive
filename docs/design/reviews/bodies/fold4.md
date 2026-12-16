# Step 5b design: fold 4, the status check's findings

The status check (`fold3_status.md`, one reader, after O175 stopped the paper rounds) set fold 3's statuses and found
one BLOCKER and new defects in fold 3's own text. This fold takes the contract ones. **Every line below is the
author's claim, not a status:** no reader has checked this fold. Words by `wc -w`, `origin/main` → now: sem 5,893 →
5,889; bd 5,969 → 5,334.

## Folded

- **N1 (BLOCKER), sem §11.1:** fold 3 deleted the 5a row as finished; the SEM 5a half isn't built, and its brief,
  checklist line 213 and `long_term_features.md` quote the row as its scope. Restored word for word from `0e8a025`.
- **N4, sem §2.2:** `held_charged` is three slots in the item's act order (`bodies.md` §5.1's limit of three acts),
  0 for an empty slot or an empty hand, so the width never changes with what is held.
- **N5, sem §6.2:** `limit` comes from stage 1 or from `over_item_max`; the later mapping sentence drops its copy.
- **N6, bd §2 and sem §4.1:** bd §2 no longer restates step 3; it links to sem §4.1, which now states the whole read
  rule itself (it used to cite bd §2 back).
- **N7, bd §13:** adds sc §4, §6 and sem §2.1, §2.2.
- **Wire S5, N2, checklists:** the `bodies` send and its stall test moved from Step 5b's section to Step 7's, where the
  push loop is built.
- **C-S4, C-N4, checklists:** Step 8 gains a line for each trigger.

Budget cuts, sem §11.3: three risks that restate their sections (§0's limits on the first body, §6.2's
target-independent receipts, §4.4's OD-EA7 stop).

## Not folded, for the owner

- **N3 and D1-C-N2, the unit vocabulary:** no one section lists the closed unit vocabulary. sem §2.1 names `index`
  and `flag` (O175), and `client_objects.md:85` lists `id`, `celsius`, `m`, `ratio`; mrad and CIELAB hundredths are
  in neither. Naming an owner section moves a contract three documents share.
- **N8, `held_type`'s order:** "by name" over item types means adding a type renumbers what a bound NPC has learned;
  a stable index (append-only, like the refusal codes) is a contract choice.
- **BF-B1's lesson 62 part:** lesson 62 still lists "cold raising hunger" as a coupling.
- **BF-S1:** deferred on OD-C20's merge; its branch, `phase3/vital-drift-upstream`, awaits its gate and a PR.
- NITs the reader left: none beyond the above.

## Ruled after this fold (O176, the author's claims)

The owner ruled the first three items above: N3 and D1-C-N2 fold as `sim_core.md` §6's one unit vocabulary
(`client_objects.md`, sem §2.1 and bd §5.1, §8.2 link to it); N8 as permanent item numbers (bd §5.1, §7.1, sem §2.2);
BF-B1's lesson part as lesson 62's amendment on `phase3/vital-drift-upstream`. Checklist lines: Step 5b (the vocabulary
and the number list), Step 7 (wire units). BF-S1 still waits on OD-C20's merge.
