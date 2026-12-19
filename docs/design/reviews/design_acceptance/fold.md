# Fold: CS-S6's records, round 1 (a660b28)

Three independent readers reviewed a660b28 (Executor, Architecture, Wire integrity); their reports are beside this
file. The owner answered the two questions the round raised: "yes, accept the amended §1.1 and the no-open-BLOCKER
rule" (2026-12-18, relayed). The statuses below were set by the delta round's reviewer (O25), reading 9068723;
its report is `delta1.md`.

| Finding | Fold | Status |
|---|---|---|
| E-B1, A-A1, W-B1: step 7, the agent line and the roadmap table don't carry the new gates | `7_protocol.md`'s start line gains O202's pass; `agent_line.md` scope item 2 carries O202/O204/O205's items and O205's gate into its code briefs; the roadmap table's 6.0b, 6.1, 7 and Agents rows carry their gates, and a CS-S6 row schedules the passes | fixed |
| E-B2: records add terms the owner didn't rule | O208's "fresh session … builder" clause, O203's B67 and §7 channels, and O202's §6.1/§8.1 cut; each record now says what the survey proposed | fixed |
| E-S1: O203 accepts §1.1 with X1 inside it | the owner ruled (a): §1.1 as amended by `subcell_solids.md` §2 and D31–D38, X1 and Physics B1 named open | fixed |
| E-S2, A-S1, W-S1, W-S2: stale one-value licence copies | ip_marketplace §5 and content_store item 3 point to §6 item 2; the checklist's two content-identity items repointed | fixed |
| A-S2, W-S3: no reader can check "under `content/poc/`" | deferred: the content store step settles it (writer binds, or a source field); a checklist item names it. Not put in O211, which records only the ruling | deferred (reviewer agrees; trigger: the content store step) |
| E-S3: an open BLOCKER after a status pass | the owner ruled (a): O202 and O205 accept only if no BLOCKER stays open; an open one goes to the owner | fixed |
| E-S4: O205's "13 records" | "the records its log holds" | fixed |
| E-S5: bodies' status line order | "rounds stopped after fold 3 (O175), fold 4 is unchecked" | fixed |
| E-S6, W-N: O212/O213's cited sections | O213 lists §2.2, §4.1, §5, §6, §7, §8 and D7 (not §4.3) and adds tile_and_client; O212 adds kinematics and client_objects | fixed |
| E-S7: npcs_and_sem's status line says §6 folded | "§6 was reopened under O36 (its closure is O204's item)" | fixed |
| A-S3: the agent line misses O204/O205 items; checklist OD-A20 contradicts O204 | agent_line scope item 2 names them; the OD-A20 checklist entry is marked superseded in part by O204 | fixed |
| A-S4: triggers that won't fire; inspector items dropped | the npc_inspector row is scheduled by the roadmap's CS-S6 row and names the two pushbacks; O204's day item says "unscheduled: no step adds the day yet"; the inspector's O84 items are in agent_line's scope | fixed |
| A-S5: O202 accepts §2.2's stale `World.advance` text | deferred to O202's status pass, whose fold rewrites §5.2 and §11 too; not added to O202, which records only the ruling | open (reviewer: no carrier; folded in delta 1) |
| A-N1: fire_solid.md has no status line | deferred: the session running O208's pass is editing fire_solid's fold now; a status line there waits for that pass's merge. 6.0b's gate already holds | deferred (reviewer agrees; trigger: O208's pass merges) |
| A-N2: checklist rows restate triggers | the section now schedules only; each record holds its items' triggers | fixed |
| A-N3: O211 restates the licence vocabulary | rejected (author's view): a record states its ruling; §6 item 2 stays the owner | rejected (reviewer agrees) |
| W-N: G2b's trigger already happened | O204 names S3b shipping, citing Maxim's 2026-11-19 answer | fixed |
| W-N: survey line 1 is stale | marked as the pre-ruling snapshot | fixed |
| W-N, E-N: O203's fold.md; "two known gaps" | "no fold of its own (`fold.md` there is v2's table)"; "a known gap" | fixed |
| E-N: npc_inspector's "accepted as ruled" | "its paper rounds ended (O82)" | fixed |
| E-N: O209's D-BF4/D-BF5 triggers | M20/OD-C12 and `phase1/agents`' design | fixed |
| E-N: O207's 0.8 bar wording | "the exact lower bound (0.41–0.49; point precision 0.58–0.65)" | fixed |
| E-N: sections neither accepted nor "not yet" (npcs §8, §10–§12; boundaries §8.3, §8.4, §10) | deferred: the survey proposed no ruling on them; they stay as they were until the passes their records name | open (reviewer: no pass names them; folded in delta 1) |

## Delta 1 (on 31adb42's fold), folded

The statuses here were set by the delta 2 reviewer (O25), reading 6848f7b; its report is `delta2.md`.

| Finding | Fold | Status |
|---|---|---|
| NB1: the step 7, roadmap and agent line gates open when the pass merges, even with a BLOCKER left open | each gate now reads "leaving no BLOCKER the owner hasn't ruled on" (or "unruled"), and the checklist's boundaries row says an open one goes to the owner | fixed |
| A-S5 (reopened): nothing a pass reads names §2.2 | the checklist's boundaries row has the pass check §2.2's `World.advance` text against the tree | fixed |
| E-N (reopened): sections no record rules | a checklist row names them for the owner's ruling, and they are put to the owner | fixed (the owner's split, folded in delta 2) |
| N1: fire_solid row misindented | reindented | fixed |
| N2: the OD-A20 note runs into the next paragraph | a blank line separates them | fixed |
| N3: the inspector row names no step | not changed (author's view): no step depends on it; the roadmap's CS-S6 row has the coordinator schedule it, and a date would be invented | rejected (reviewer accepts, NIT) |
| N4: world_model's status line hides X1 and Physics B1 | "§1.1 as amended (O203; X1 and Physics B1 open)", same word count | fixed |

## Delta 2 (on 6848f7b's fold), folded

The statuses here were set by the delta 3 reviewer (O25), reading 695795b; its report is `delta3.md`.

| Finding | Fold | Status |
|---|---|---|
| S1: `boundaries.md`'s status line omits the no-open-BLOCKER condition | "O202 accepts the world half if a reviewer's status pass leaves no BLOCKER unruled", at main's word count | fixed |
| N5: the checklist's O205 row lacks the no-open-BLOCKER clause | added | fixed |
| N6: "the owner hasn't ruled on" reads as met by any ruling | not changed (reviewer: no change needed) | rejected (reviewer agrees: no change needed) |
| N7: `fold.md` ends with a blank line | trimmed | fixed |
| The owner's split for the unruled sections ("yes, accept that split for the unruled sections", relayed) | O202 and O204 record it; the checklist's placeholder row now lists what moves with Phase 3 and §12; §10 joins O202's pass row; §8.3 joins the agent half row | fixed |

## Delta 3 (on 695795b's fold)

Delta 3 found no BLOCKER and no SHOULD-FIX, so the rounds stop (`docs/code_review.md`). Its one NIT is deferred by
the reviewer's verdict ("optional and only the owner can settle it"), with the owner's question as its trigger.

| Finding | Fold | Status |
|---|---|---|
| N8: O202 takes §10 into the world-half pass but its accepted list is still §2–§6 and §9, so whether a clean pass accepts §10 is unsaid; O202's §8.4 clause omits "(the upstream lane's trigger)" | O222 (the owner: "yes to N8", 2026-12-18): a clean world-half pass also accepts §10; the §8.4 wording gap stays as O204 carries it | ruled (author's status, after the owner's ruling) |
