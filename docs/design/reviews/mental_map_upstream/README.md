# OD-C17 mental-map draft: review record

**Reviewed:** `docs/maxim_upstream/mental_map_DRAFT.md`, an upstream draft for Maxim (OD-C17, O161, O163). Maxim read
at `ccc57918a` (2026-12-12) by every reader, `git show` and `git grep` only. The place-map plan it questions is
committed nowhere; its points were relayed by a Maxim session (maxim-69), which confirmed the five round-1
questions do not misread it and corrected one relayed point: the heading-as-functional-estimate line was its gloss,
not the plan's text (folded into Q5).

**Round 1** (at `0ffed4c`): three independent readers, Bio-faithful integration, Executor and Architecture. Reports
verbatim: `round1_bio_faithful.md`, `round1_executor.md`, `round1_architecture.md`. Totals: 4 BLOCKER, 20 SHOULD-FIX,
9 NIT. The draft was rewritten to fold them.

**Stop rule** (`docs/code_review.md`): one delta round reviews the fold; if it finds new blockers in text the fold
added, the rounds stop and the owner rules.

## Fold table

The "Fold" column is the author's claim. **Statuses set by the delta round's reader** (O25; `delta.md`): 31 fixed,
2 open (BF2: the author's decline was wrong, `flee` is a pathfinder walk to spawn in `scripts/minecraft_bridge/index.js`;
AR6: Q4 lacked R2's restricted-planner shape). The author's rejections of EX4 and part of EX7 hold.

| Finding | Fold (author's claim) |
|---|---|
| BF1 B | §2 cites the 1.2 descope and D45's "Do NOT build allocentric mapping"; Q1 counts the latter as a reversal and asks the first build PR to fix D45's and `SpatialContext`'s carriers without filling them from the world |
| BF2 S | §2 names bench57's signed position channel and `distance_from_spawn`. Not folded: `flee` as a walk to spawn and `mine_block`/`place_block` coordinates; the author found no `flee` pathfinder in `src/` at `ccc57918a` |
| BF3 S | §3 keeps the pushback, narrowed to what the plan's condition leaves out |
| BF4 S | Q1 separates two reversals from two extensions; lesson 70 matches |
| BF5 S | Q2 states efference and reafference both, their mismatch, the three carriers; §2 cites `place_code.py`'s "commanded yaw" bar and `last_clamped_axes`; §2 quotes the whole open question |
| BF6 S | Q2 asks who owns the error (perfect odometer = GPS); §4 names data file, ANALOG tag, seeded per-NPC stream, size from measured error |
| BF7 S | §4 won't-do names `entity_name` and the `structure` target rule as place labels; withholding them is Overdrive's item |
| BF8 S | Q5 uses Maxim's definitions, assigns no tag, cites the ring-attractor bar; maxim-69's correction folded |
| BF9 N | roadmap row rewritten; "grid cells carry" removed |
| BF10 N | §2 no longer says the where/how stream gives position |
| BF11 N | §4: names from players and NPCs who learned them, never scripted from region ids |
| BF12 N | §2 search terms widened |
| EX1 B | as BF3: §3 asks that oracle-free bind T3 wherever it fires, E2 included, and place-keyed recall; asks whether T3 fires at E2 in 1.4; roadmap row keeps the E2 sequencing |
| EX2 S | Done when accepts any committed Maxim document, with a branch for the plan being dropped |
| EX3 S | §2: position is an oracle on bench57; situation recall's `("world", "audio")` ranking keyed on it; §3 pushback covers it |
| EX4 S | Rejected by the author, for the delta to judge: §5 line 184 states "Adding a `space` modality changes **EC cluster assignment**", now quoted from §5 itself |
| EX5 S | §4 states R2 and O163's end state correctly; "for NPCs outside the experiment" removed |
| EX6 S | as BF1 |
| EX7 S | Partly rejected by the author: the retrosplenial plan's open question itself cites the invariant (line 226), now quoted whole |
| EX8 S | "1.3.8" removed; Q5 no longer says the plan reconciles the rows; E3's distance moved into Q3's framing |
| EX9 N | roadmap row leads with the place-map plan; lesson 66 left as is (its pushback still reaches Maxim through OD-C17) |
| EX10 N | §2 names `tabular_q` as our reading |
| AR1 B | Q2 asks level or events and what sums increments between passes |
| AR2 B | Q4 says a world-minted exit id is the place-identity oracle |
| AR3 S | §2 and Q4 cite `roadmap_1_4.md` item 4 (`"params": {}`) and param-free verbs |
| AR4 S | Q2's three carriers; §2 cites the relay's removal of `efference`; item 4's verbs to report displacement |
| AR5 S | Q2 asks whether drift is Maxim's transduction or the body's; §4 names seeding per NPC if it is the world's |
| AR6 S | §4 aligns with R2 and O163; the interim move surface is 5b's ANALOG |
| AR7 S | Q4 asks E2's pointing response; Q6 asks the where/how cadence; §4 names 5b's interim choice |
| AR8 S | roadmap row cut to a pointer with the pushback and sequencing |
| AR9 N | §2 quotes the whole open question |
| AR10 N | as EX2 |
| AR11 N | Venue links #1810 too |

## Delta round

**Delta** (at `93e7e7e`): one reader across all three lenses, report `delta.md`. No new BLOCKER, so by the stop rule
the rounds end here; the remaining items are text corrections, folded at the next commit without a further round.
The statuses below are the author's claims, unreviewed.

| Finding | Fold (author's claim) |
|---|---|
| BF2 (open) | §2 names `flee` (`index.js`, `GoalNearXZ` to the spawn anchor), `mine_block`/`place_block` coordinates and `minecraft_bench`'s `distance_from_spawn`; search list widened to every Minecraft body file and the bridge script |
| AR6 (open) | Q4 adds R2's third shape, the body's planner restricted to known places, and asks which feeds the restriction |
| DL1 S | §2 attributes `distance_from_spawn` to `minecraft_bench` and `move_to` to the player body, not bench57 |
| DL2 S | header says maxim-69 confirmed round 1's five questions only |
| DL3 S | §4 no longer tags 5b's choice ANALOG or commits 5b; it says 5b chooses before Q4 and must weigh item 4 against OD-C11's `move {forward, turn}` |
| DL4 N | Q2 and §2 name `thalamic_relay.md`; "dropped until a producer exists" |
| DL5 N | Q1 names `SpatialContext`'s odometry and SEM coordinates |
| DL6 N | "after the vision plan" and "mid-2027" removed |
| DL7 N | deferred by the delta reader: the build step that adds world-side self-motion error |
