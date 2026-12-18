# Round 1, Architecture lens (phase1/design-acceptance at a660b28)

Reviewer: an independent reader, read-only, sealed paths excluded. Verbatim.

## BLOCKER

**A1. `docs/plans/next_steps/7_protocol.md::line 5–7` (Start when): the owner's "boundaries before step 7" is not enforced, though "world_model before 6.1" in the same sentence is.**
- O202 makes the world half effective "before step 7 (owner, the same day)", and `checklists.md` "Design acceptance" repeats "Trigger: before step 7".
- The branch added a Start-when condition to the 6.0b brief (for O208) and the 6.1 brief (for O203). Step 7's brief still starts on "5b's code, 6.0b, the content store and the imagination budget step", with no O202 status pass.
- Under `rules.md`, the brief's Start-when line is the only gate a step session checks.
- Failure: once the 6.0b and content-store prerequisites merge, a fresh session starts step 7 from its brief and builds protocol v1 on `boundaries.md` §5 and §9. The delta-1 BLOCKERs (Wire B1/B2, DD-B1…) still have no status, so the owner's ruling recorded in this very branch is broken.
- Fix (unverified): add "and the reviewer status pass O202 names" to 7_protocol.md's Start-when line, in the 6.0b brief's wording.

## SHOULD-FIX

**S1. The licence vocabulary now has stale copies that this branch made false (B36).** `ip_and_licensing.md` §6 item 2 now admits `CC-BY-4.0` under `content/poc/`, but three places still state the old one-value rule:
- `docs/design/ip_marketplace.md::§5` (line 94): "holds one value today, `first-party/all-rights-reserved`". O210 defers T6 as a restatement, but this branch turned that text from a duplicate into a false statement.
- `docs/plans/next_steps/content_store.md::item 3` (line 30): "licence (`first-party/all-rights-reserved`)". Failure: the content-store session builds its provenance reader with one value and refuses PoC placements, against accepted §6, or it adds CC-BY with no path condition.
- `docs/plans/checklists.md::line 548`: "§6 item 2 gains a licence value for it first". That has now happened in this branch, so the item is stale and misleads whoever picks it up.
- Fix (unverified): point the brief and the checklist at §6 item 2 rather than restating the value. Either correct ip_marketplace §5 now, or move T6's trigger to "now".

**S2. `docs/design/ip_and_licensing.md::§6 item 2`: the accepted rule depends on something the reader may not be able to see.**
- The licence is allowed "under `content/poc/`", but the provenance record (origin, creator, tick, parents, licence) holds no source path.
- A reader of a save or log record, which item 2 itself calls "its save's claim, checked for form", may have no way to tell whether a `CC-BY-4.0` record came from `content/poc/`. So "a reader refuses others" cannot be enforced as written.
- Failure: the content store accepts `CC-BY-4.0` on any authored record, or it invents a path field outside §6.
- O211 accepted this without naming it. It should be a named open item, with the content store step as its trigger.
- Unverified: whether the scene loader carries the source path.

**S3. The agent line misses items O204, O205 and O206 assign to it.**
- O204 assigns the line three items: the receipt-key ruling `(pid, kind)` vs `(actor_id, seq)` before its code; OD-A20's gate redesign "before that gate is written"; and the Maxim citation re-read at "`phase1/agents`' audit". O205 gates "`phase1/agents`' code" on the fold_check status pass.
- None of these is in `docs/plans/next_steps/agent_line.md` (scope item 2 lists what the audit confirms) or in `checklists.md` "The agent line's PR".
- `checklists.md::line 736` still tells the builder to land OD-A20's two strict red gates as specified. O204 says that gate "can't go red", so the checklist and the ruling now contradict each other in the tree.
- The new "Design acceptance" section collapses all of this into one row, "Trigger: `phase1/agents`", and the audit brief's scope never points at that section.
- Failure: the audit cuts the line and writes part briefs without the O205 gate or the receipt-key ruling, and a builder lands an OD-A20 gate that cannot fail.
- Fix (unverified): name these items in agent_line.md's scope item 2, and mark line 736 as superseded by O204's item.

**S4. Triggers that won't fire, and one survey item dropped.**
- The npc_inspector row in `checklists.md` "Design acceptance" says "Trigger: now; it is overdue." That names no event and no owner. The item has been overdue since 2026-11-28 precisely because nothing fires it. It needs a named step or session, or a roadmap row.
- O204's "§9's `day_length_ticks` and `epoch_us` (the step that adds the day)": no such step exists in the roadmap or the checklists (grep found no `day_length_ticks` under `docs/plans` or in the roadmap).
- Survey item 5 notes that "phase1/agents' checklist has no inspector items yet, though O84 says they enter it". No record, row or checklist line carries that forward. It is silently dropped.

**S5. `docs/design/decisions/boundaries/O202::Accepted`: the accepted text still holds stale content that no item names.**
- O202 accepts §2–§6 "as built". Survey item 1 listed "O8's window owners name `World.advance` and `imagination.place`" as stale.
- `boundaries.md:109` (§2.2, inside the accepted range) still reads "Today the rig decides physics (…`World.advance` takes `rig.min_substeps_per_turn`…)". Neither name exists in `src/simcore/core/` (grep).
- O202's named open items cover only the tripwire, §5.2, §11, §8.2 and §13. The survey's "§7 handed to npcs_and_sem §6" is covered by the record's "Not yet" clause; the stale-owner text is not covered at all.
- So the record accepts text that contradicts the code without saying so.

## NIT

**N1. `docs/design/fire_solid.md`: its status line is not edited.**
- O208's substance is fire_solid's 98 unstatused rows, but O208's owner_section is `fire_model.md` header, and `fire_solid.md` still has no status line (survey item 7's own point). A reader of the build spec gets no pointer to O208.
- The 6.0b brief gate covers the builder, so this is a NIT.

**N2. `docs/plans/checklists.md::Design acceptance`: the section header says "the records name the items; this list only tracks them", yet each row restates a trigger.**
- The O204 row's single trigger, "`phase1/agents`", already differs from the record's per-item triggers ("the next edit of §5 or §6", "Maxim #1361's answer"). That is the stale-copy pattern B36 exists to prevent.
- Fix: drop each row's trigger and point to the record, or keep them identical.

**N3. `O211::The licence rule` restates §6 item 2's vocabulary inside the record.**
- A record states its ruling, so this is defensible.
- But it is now a second copy of a closed vocabulary with no lint over it: `contracts.md` registers no licence vocabulary, and grep found none in src/ or data/.

## Checked and found sound

- **Log placement:**
  - O209 is in `sem_stimuli` with O172 and O174–O176 and O201 (O173 is in `tile_and_client`).
  - O207, O210 and O211 are in `boundaries` with O137 and O151.
  - O212 and O213 are in `world_model`.
  - Every owner_section points at the ruled document, and one record per document matches what the survey proposed.
- **Budgets:**
  - records run 86–202 words, under the 400 limit;
  - the survey is 1,389 words, under 3,000;
  - no design grew: every one shrank by 0–21 words.
- **Brief gates:** the 6.0b and 6.1 Start-when edits follow `rules.md`'s form, with the condition, the stop-and-tell rule and the cited record.
- **Roadmap row 1** points at the checklist section without restating the rulings.
