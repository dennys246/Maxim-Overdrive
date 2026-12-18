# Round 1, Executor lens (phase1/design-acceptance at a660b28)

Reviewer: an independent reader, read-only, sealed paths excluded. Verbatim.

**Checked and true at HEAD.**
- O202–O213 exist, and none is on origin/main. Every record is under 400 words; the longest is 245.
- No design grew (`wc -w` against `git show origin/main:<path>`).
- fire_solid's fold: 98 rows, all `open` (16 BLOCKER, 55 SHOULD-FIX, 27 NIT).
- world_model round 1 at 66310f4: 15 BLOCKERs (3+2+1+2+4+3). X1, Architecture B1, Physics B2–B4 and BM-2 stand where cited.
- The foundations delta-1 files, `fold_audit.md` and TB2-S9 exist.
- bodies `fold3_status` rows DE8, DD-S1, DD-N2, Wire S6/N2/N3, D1-C-S3 and D1-C-N3 are all "Trigger: 5b's code".
- O211's deferral list matches `reviews/content_identity/README.md` lines 124–134.
- Stage 1b's precisions: 0.58–0.65; hosted 0.89.
- `bridge.py:192` has its TEMPORARY marker. ecca3a4 is #81's merge. Known gap `npc-inference` exists.
- The 6.0b and 6.1 Start-when lines name the new condition and end "if any hasn't, stop and tell the owner", so both gates block.

### BLOCKER

**B1. `docs/plans/next_steps/7_protocol.md::Start when`: the owner's "boundaries before step 7" is enforced nowhere a builder reads.**
- O202 and the checklist row say "before step 7", but this brief's start line (lines 5–7) is unchanged: it lists only 5b's code, 6.0b, the store and the budget.
- 6.1's brief even says "step 7 may [run beside you]".
- Failure: once those four merge, a step-7 session starts with the foundations delta-1 BLOCKERs still unstatused. That is what the owner ruled out.
- Fix (unverified): add "and O202's reviewer status pass has merged" to that line, as was done for 6.0b and 6.1.

**B2. `O208` (and the checklist row) add a condition the owner didn't rule.**
- The survey proposed "a reviewer status pass on fire_solid's fold before 6.0b's code".
- O208 adds "A fresh session, neither its author nor 6.0b's builder" and "deferring a mechanism to its step". O25 already excludes the author, but excluding 6.0b's builder is new and binding. By the review's own rule, a record that adds a ruling is a BLOCKER.
- Fix: drop the clause, or get the owner's word and quote it.
- The same pattern, smaller, appears twice more. I'd fold these as SHOULD-FIX unless the owner objects:
  - O203 adds "drafted by a reviewer", and names B67 and "undeclared" reserved channels for the ruling. The survey listed §7's channels only as unbuilt, and B67 not at all.
  - O202 adds §6.1's agent half and §8.1's agent adapters to "not yet".

### SHOULD-FIX

**S1. `O203::Accepted` accepts §1.1 while saying §1.1 holds standing BLOCKERs.**
- X1 is §1.1's first bullet (`world_model.md:31`, the "1.6× real time" claim), and O203 itself lists X1 as standing.
- Physics B1 ("§1.1, the verification rule: not gateable as written") has no status and isn't named.
- §1.1's thin-features bullet rests on "docs-contracts ruling 72", which `subcell_solids.md:488` says is superseded, yet O203 defers "subcell_solids' revisions of §1.1" to the later ruling.
- The survey proposed exactly this, so the record is faithful, but the owner should see the contradiction.
- Failure: a builder treats §1.1 as accepted contract and follows ruling 72 over subcell_solids §2, or cites the inverted speed figure.
- Fix (owner's call): either "§1.1 as amended by subcell_solids §2 and D31–D38; X1 and Phys B1 open", or move §1.1 under the later ruling.

**S2. `docs/plans/next_steps/content_store.md` item 3, `checklists.md:536–537` and `ip_marketplace.md:94`: O211 leaves stale copies.**
- The content store brief and its checklist test still fix every placement's licence at `first-party/all-rights-reserved`, and ip_marketplace §5 still says §6 "holds one value today".
- Failure: the content store step builds one value, and a `content/poc/` placement is mislicensed or refused, which is the conflict O211 was ruled to remove.
- Fix (unverified): point all three at §6 item 2, or add a checklist item that carries O211 into the store step.

**S3. `O202` and `O205`: "accepted once a reviewer has set a status" leaves a status that comes back `open` unaddressed.**
- If the pass marks DD-B1 `open`, O202 still reads as accepted.
- The survey's "after one reviewer pass" has the same gap. It needs the owner's word, and the record shouldn't silently settle it either way.

**S4. `O205::Then accepted` ("its log's 13 records") is false at HEAD.**
- This branch added O205 and O206, so the inference_placement log now holds 15 records, one with no id, against §0's "11 rulings" (`inference_placement.md:30`).

**S5. `bodies.md::Status`: "rounds stopped (O175) after fold 4" gets the order wrong.**
- O175 stopped the rounds after fold 3 (its title says so), and fold 4 came after it (fold4.md line 3).
- The line also drops "no reader has checked fold 4", which the survey wanted shown.

**S6. `O213` and `realtime_lanes_coop.md::Status`: the list of cited sections is wrong both ways.**
- npcs_and_sem §11.1 (lines 1050–1053) cites §4.3 only as superseded, so §4.3 doesn't "stand".
- `tile_and_client.md:366` cites "realtime §8's stepped host mode" as live, and §8 is missing from the list.
- `npcs_and_sem.md:1003` cites "realtime D7", which is also missing.
- In O212's list of citing files, `kinematics.md:339` (world_v2 §2.4) and `client_objects.md:409` (world_v2's reserved `kind: delta`) are missing.
- Failure: the clean-up O212/O213 schedule misses those citations.

**S7. `npcs_and_sem.md::Status` against O204.**
- The new line asserts "§6 folded, under O36" and drops "A reviewer sets fold statuses (O25)".
- O204 lists "O36's reopen of §6 closed on the record" as still open, so the status line states as fact what the record calls open.

### NIT

- `npc_inspector.md::Status`: "v3, accepted as ruled (O82 …)" reads as the document being accepted, though O82 accepts only the end of the rounds. "rounds ended (O82)" is exact.
- `checklists.md::Design acceptance`, the npc_inspector row: §9 also promises drafts for "the two pushbacks", which the row omits.
- O209: D-BF4's trigger is "the first body declaring agent regulation (M20, OD-C12)", not `phase1/agents`; D-BF5's is `phase1/agents`' design.
- O207: the 0.8 bar applies to the exact lower bound (0.41–0.49), not to point precision. The conclusion holds, but the wording is loose.
- O204 and O202 leave npcs_and_sem §8, §10–§12 and boundaries §8.3, §8.4 and §10 neither accepted nor "not yet". The survey has the same gap.
- O203's "two known gaps" cite step 8a: I could confirm only one (`region-breached-…`), so that claim is unverified.
