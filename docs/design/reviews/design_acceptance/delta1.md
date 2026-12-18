# Delta round 1 on CS-S6's fold (31adb42), tree read at 9068723

One independent reader, read-only, on the fold's diff (`git diff a660b28 31adb42`); the merge from main (9068723)
touches `checklists.md` and `roadmap.md` only at the Floor rows, away from the fold's lines. The statuses it set are in
`fold.md`'s round 1 table; this report keeps its evidence and its new findings, as given.

## Statuses, with evidence

- **E-B1, A-A1, W-B1: fixed.** `7_protocol.md:6-7` requires O202's pass; `agent_line.md` scope item 2 carries O205's
  gate to the part briefs (agent_line writes no code, so that is the right carrier); roadmap rows 6.0b, 6.1, 7 and
  Agents carry the gates, and a CS-S6 row schedules the passes. Caveat: NB1.
- **E-B2: fixed.** O208 lost "fresh session … builder" and "deferring a mechanism"; O203 lost "drafted by a
  reviewer", B67 and §7's channels; O202's "Not yet" is §7 and §5.3's agent rows only, matching survey items 1, 2, 7.
- **E-S1: fixed.** O203 reads "as amended by `subcell_solids.md` §2 and D31–D38, with Executor X1 and Physics B1 named
  open", matching the owner's ruling.
- **E-S2, A-S1, W-S1, W-S2: fixed.** `ip_marketplace.md:94` points to §6 item 2; `content_store.md` item 3 and the
  checklist's provenance and `content/poc/` items are repointed; `ip_and_licensing.md:92` lists both values; no other
  one-value copy remains under `docs/plans` or `docs/design/*.md`.
- **A-S2, W-S3: deferred, agreed.** Carried as an Open item in the checklist's "Content identity" and the store brief's
  item 3; the content store step is a real trigger.
- **E-S3: fixed in the records.** O202 and O205 carry the no-open-BLOCKER rule; the gates enforcing it don't (NB1).
- **E-S4: fixed.** O205 reads "against the records its log holds".
- **E-S5: fixed.** `bodies.md:3-4`; word count unchanged at 5,373.
- **E-S6, W-N: fixed.** O213 adds D7 (`npcs_and_sem.md:1003`), tile_and_client §7 and §8 (`:241`, `:366`) and roadmap §6
  row 10 (`:270`); O212 adds `kinematics.md:339` and `client_objects.md:409`; §4.3 dropped (npcs §11.1 cites it only
  as superseded).
- **E-S7: fixed.** `npcs_and_sem.md:3-4`.
- **A-S3: fixed.** agent_line item 2 names O202/O204/O205, O205's gate, the OD-A20 redesign and O84's items; the
  checklist note "Superseded in part by O204" cites `agent_draft_v3/fold.md:75-89`, which shows that variant can't go
  red.
- **A-S4: fixed.** The inspector row is scheduled by a roadmap row; O204's day item is marked "unscheduled: no step adds
  the day yet"; O84's items are in agent_line. See N3.
- **A-S5: open.** The deferral lives only in `fold.md`; O202's pass covers the delta-1 BLOCKERs, TB2-S9 and the audit
  overclaims, and its named items are §3, §5.2, §11, §8.2 and §13. Nothing a pass session reads names §2.2, and
  `boundaries.md:109` and `:775` still name `World.advance`. Fix: a line in the checklist's boundaries row, or the
  owner.
- **A-N1: deferred, agreed.** Trigger: O208's pass merges (that session edits the file); `6_0b_fuel_objects.md:4-6`
  already holds the builder.
- **A-N2: fixed.** The section header says it "only schedules"; each row's step matches its record.
- **A-N3: rejected, agreed.** A record states its ruling; §6 item 2 stays the owner.
- **W-N (G2b): fixed.** O204 names S3b shipping, consistent with `roadmap.md:254-255`.
- **W-N (survey line 1): fixed.** Marked as the snapshot the owner ruled on.
- **W-N, E-N (O203's fold; known gaps): fixed.** Only `region-breached-picks-its-axis…` cites 8a.
- **E-N (npc_inspector): fixed.** "its paper rounds ended (O82)".
- **E-N (O209 triggers): fixed.** D-BF4 is M20/OD-C12; D-BF5 is `phase1/agents`' design.
- **E-N (O207's bar): fixed.** 0.41–0.49 and 0.58–0.65 match `stage1b_results.md:31-34`.
- **E-N (npcs §8, §10–§12; boundaries §8.3, §8.4, §10): open.** Neither O202 nor O204 names a pass for them, so nothing
  moves them; a ruling gap the survey shares. To the owner, or a checklist row.

## New findings

**NB1 (BLOCKER): three gates don't carry the no-open-BLOCKER rule.** `7_protocol.md:6-7`, the roadmap's 7 and Agents
rows, and `agent_line.md` item 2 open when the status pass "has merged"; O202 and O205 take effect only if that pass
leaves no BLOCKER open. Failure: the boundaries pass merges with DD-B1 `open`, a step-7 session finds every condition
merged and builds protocol v1 on a world half that isn't accepted. The same for the agent line's part briefs after an
O205 pass that leaves taint's leg open. Fix (unverified): "has merged and left no BLOCKER open, or the owner has ruled
on each (O202)", and the same for O205.

**N1 (NIT):** the fire_solid row's continuation in `checklists.md` is indented 6 spaces against its siblings' 2.

**N2 (NIT):** the "Superseded in part by O204" line in `checklists.md` has no blank line before `**OD-A20's
divergence…**`, so it renders as one paragraph.

**N3 (NIT):** the inspector row names no step though the roadmap's CS-S6 row says "each before the step its row names";
overdue since 2026-11-28. A named step or date would make it fire.

**N4 (NIT):** `world_model.md:3` reads "§1.1, as amended (O203)" without saying X1 and Physics B1 are open; a reader
following CLAUDE.md to §1.1 finds them only through O203.

## Checked and clean

No design grew against `origin/main` (bodies 5,373 → 5,373, ip_marketplace 1,681 → 1,678, npc_inspector 4,333 →
4,326, npcs_and_sem 15,805 → 15,804, realtime 4,750 → 4,750, world_model 3,663 → 3,663). Briefs are under 2,500
words (7_protocol 1,116, agent_line 637, content_store 808). No added prose line is over 120 characters. No record says
more than the owner ruled. The G2b, step-8a gap, stage1b and agent_draft_v3 citations resolve.
