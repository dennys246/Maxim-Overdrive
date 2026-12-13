# OD-C17 mental-map draft, round 1: Executor

**Lens:** Executor (can Maxim's owner act on each question; is "Done when" checkable; is every claim true).
**Reviewed:** `docs/maxim_upstream/mental_map_DRAFT.md`, lesson 70, the OD-C17 row in `docs/roadmap.md` and the
`docs/maxim_upstream/README.md` row, at commit `0ffed4c`.
**Maxim tree:** read only at `ccc57918a` (2026-12-12 18:49 -0700) with `git show`, `git grep`, `git ls-tree`. No
fetch, no Maxim code run, no issue read. The place-map plan appears nowhere at `ccc57918a` (`git grep -i
'place.map|place graph|mental map'` over `docs` and `DECISIONS.md`: no hits), so it is uncommitted, as the draft says.

## Claim table

| # | Claim (draft §) | Verdict | Evidence at `ccc57918a` |
|---|---|---|---|
| C1 | retrosplenial §3: "Not a new bio-system with its own store" | CONFIRMED | `retrosplenial_spatial_frames.md:140`, verbatim |
| C2 | §3: "a new `ModalityChannel` (`space`) so allocentric bearings cluster in EC" | CONFIRMED | line 150, verbatim |
| C3 | §3: "not SLAM, not a metric map, not grid cells … Range/position come later, if ever" | CONFIRMED | lines 157-158; the ellipsis drops "One angular frame transform plus a modality channel." |
| C4 | Tagged FUNCTIONAL; T1-T4 as named | CONFIRMED | lines 160, 168-177 |
| C5 | "§5 lists the experiments to re-run before it lands, because 'changing azimuth encoding changes cluster assignment'" | WRONG (source and meaning) | That phrase is §6 item 5 (lines 219-220), about §6 step 2 (the Gaussian azimuth code), not the channel. §5's reason is "Adding a `space` modality changes **EC cluster assignment**" (line 184). See EX4 |
| C6 | Open questions: commanded or achieved pose; world anchor | CONFIRMED | lines 225-230 |
| C7 | roadmap_1_4 Phase 3 E2 is MECHANISM-GATED on Phase 5's cluster-keyed relief store; "T3 trigger IS E2's question" | CONFIRMED | `roadmap_1_4.md:305-315`, `:456` ("…IS E2's question verbatim and fires at E2's DESIGN") |
| C8 | `place_code.py` Gaussian population coding, FUNCTIONAL (Exp 46) | NOT CHECKED in depth; file exists | `src/maxim/similarity/place_code.py` |
| C9 | `memory/spatial.py` "Dormant since 2026-12-05: no module imports it" (#1856) | CONFIRMED | `spatial.py:8`, verbatim |
| C10 | `SpatialMemoryBridge` restores zero, always (D45); reads `observations["position"]`, nothing writes it | CONFIRMED | `docs/bugs/README.md:143` |
| C11 | `ConceptExtractor` reads `observations.get("location")` at `concept_extractor.py:190` | CONFIRMED (incomplete) | line 190; line 192 falls back to `"room"`; no producer of either key in `src/` outside `spatial.py` |
| C12 | `PerceptionAgent._on_captured_frame` stamps no head pose | CONFIRMED | `perception_agent.py:376-410`; `_build_context` stamps agent id and time only; `CapturedFrame` has no pose field |
| C13 | Minecraft harness carries `look_pitch` and no yaw | CONFIRMED (harness only) | `minecraft_harness.py:134`. But see C14 |
| C14 | "No pose on percepts" (heading of the bullet) | WRONG for Minecraft | `minecraft_bench57.yaml:21-28,64-70`: world channel is "the bot's SIGNED horizontal position from spawn (offset_x, offset_z)"; `index.js:128-159` emits them; `distance_from_spawn` on `minecraft_bench.yaml:64`. Position is perceived; heading is not. See EX3 |
| C15 | `move_to {x, z}` walked by mineflayer's pathfinder over the server's blocks | CONFIRMED | `scripts/minecraft_bridge/index.js:200-203` (`GoalNearXZ(params.x, params.z, 1)`) |
| C16 | `bio_faithful_roadmap.md` row 42 OPEN, row 87 ANALOG | CONFIRMED | line 42 "Place/grid coding / OPEN"; line 87 "place/grid coding / ANALOG for now" |
| C17 | `hybrid_arbitration.md`; `[engineering]`/`[behavioral]` | CONFIRMED exist | file present; Maxim `CLAUDE.md:90` "New mechanisms enter as `[engineering]` only" |
| C18 | "the Q-learner" | AMBIGUOUS | nearest: `baseline_floors.md:108` `tabular_q`. See EX10 |
| C19 | Relayed: the plan "reuses episodic recall by place" | UNCHECKED, though it names code | shipped: `memory_2s_d_situation_cue.md` (SHIPPED), `pattern_completer.py:47` `SITUATION_RANK_ORDER = ("world", "audio")`. See EX3 |
| C20 | "the place-map plan's paper runs now to 1.3.8" | RELAYED, stated as fact | `1.3.8` appears nowhere in `docs/plans/` or `DECISIONS.md`. See EX8 |
| C21 | Q5: "The plan already reconciles the two rows" | UNSUPPORTED | not among §2's relayed points. See EX8 |
| O1 | lesson 66 exists and says what §3 cites | CONFIRMED | `docs/lessons/66-…md` |
| O2 | OD-C11, O161, O163 exist | CONFIRMED | `roadmap.md:359`; `decisions/boundaries/O161-…`, `O163-…` |
| O3 | `body_standard_note.md` "R2 files the pathfinder as the spinal role" | WRONG | R2 (line 90-94): "choosing a route is not spinal"; the route planner is a "Divergence, ANALOG (O163)". See EX5 |
| O4 | OD-C18's renderer amends `sem_stimuli.md` and `boundaries.md` §8.1 | CONFIRMED | OD-C18 row: "amends `sem_stimuli.md` §2.2 and `boundaries.md` §8.1"; §8.1 exists at `boundaries.md:628` |
| O5 | Word budgets | PASS | draft 1,855 words (≤ 2,500); lesson 70 body 152 words (≤ 500, `records_layout.md` §6 line 239) |

## Findings

### EX1 BLOCKER: §3 "No pushback is left on that point" drops an owner-ruled pushback on a premise that covers only the 1.5 plan

**Where:** draft §3 "Converged: the pathfinder"; lesson 70 ("so that pushback became a convergence"); roadmap row
("so that point has converged"); the sentence "E2 could take T3 sooner only if it ships in 1.4.0…" deleted from
the row.
**Defect:** O163 (3) rules that "the same gap in Maxim's Minecraft body goes to Maxim as a pushback within OD-C17".
The relayed oracle-free condition binds the place-map plan's own worlds (a 1.5 candidate, "paper and offline only"
until after 1.4.0). It does not bind `roadmap_1_4.md` E2, a 1.4 rung whose design fires retrosplenial T3
(`roadmap_1_4.md:456`), nor the shipped Minecraft bodies whose world channel is signed position from spawn
(`minecraft_bench57.yaml:21`), which today feed EC's `world` cluster and the shipped place-tier recall (C19).
**Failure scenario:** E2 opens in 1.4 (T5 conditional, `roadmap_1_4.md:676`), fires T3 at its design, and runs
"two pockets at different bearings" on a body that perceives its position from spawn. A return-rate result then
measures the position oracle, which is exactly lesson 66's confound, while Overdrive has told Maxim the point is
settled. Separately, if the place-map plan is never committed, the pushback has no home at all.
**Fix (unverified):** keep the pushback, scoped to what the convergence does not cover: E2's design and any
return-to-place claim on a body with `offset_*`/`distance_from_spawn` or `move_to {x, z}` before the place-map
plan lands; and ask whether T3 fires at E2 (1.4) or waits for the place-map plan (1.5), since the plan claims T3
as its own. Restore the E2 sequencing sentence in the row. If the owner instead accepts the convergence, record
that as an amendment of O163, not as a fact in a draft.

### EX2 SHOULD-FIX: "Done when" is not checkable if the place-map plan never lands as written

**Where:** draft header "Done when".
**Defect:** it closes only on answers in "the place-map plan's first `DECISIONS.md` entry or its sub-plan". The plan
is uncommitted; Maxim's owner may fold it into the retrosplenial plan, shelve it after 1.4.0, or answer in the issue.
**Failure scenario:** the owner answers Q1-Q5 in the issue thread and amends the deferred plan instead of writing a
sub-plan; by the letter OD-C17 never closes, and by the spirit someone closes it on a comment nobody recorded.
**Fix (unverified):** "answered in a committed Maxim document (a `DECISIONS.md` entry, the place-map sub-plan, or
an amendment to `retrosplenial_spatial_frames.md`), each answer or open-with-trigger cited by path in the OD-C17
row; if the place-map plan is dropped, the questions revert to the retrosplenial plan and EX1's pushback stands."

### EX3 SHOULD-FIX: "What exists" misses Maxim's shipped place recall and its oracle key, so a question is missing

**Where:** §2 "What exists", "No pose on percepts"; the search list.
**Defect:** two shipped facts the draft's own search should have found (the roadmap row cited the first before this
commit): (a) `memory_2s_d_situation_cue.md` is SHIPPED, and `pattern_completer.py:47` ranks recall by
`("world", "audio")`, the `world` EC cluster being Maxim's "place"; (b) on `minecraft_bench57` that world channel is
`offset_x, offset_z`, signed position from spawn. "No pose on percepts" is therefore false for Minecraft: position
is perceived, heading is not. OD-C11's own row already names "bench57's offset sensors".
**Failure scenario:** the relayed plan "reuses episodic recall by place" and adds "no new EC channel". If the reused
recall is keyed by the `world` cluster, its place identity on Minecraft is an EC cluster of oracle coordinates; with
offsets removed (the plan's stage 2) that key changes meaning, and nothing in Q1-Q5 asks what "place" the reused
recall keys on. Maxim's owner reads "no pose on percepts", knows bench57 perceives position, and discounts §2.
**Fix (unverified):** state (a) and (b) in §2; add to Q1 or Q4: "which key does the reused recall-by-place use, the
`world` EC cluster or the graph node, and what happens to rows earned on `offset_*` clusters when offsets are
removed?" Mark the relayed "reuses episodic recall by place" as checked against `pattern_completer.py`.

### EX4 SHOULD-FIX: Q1's registry question rests on a misattributed quote

**Where:** §2 retrosplenial bullet ("§5 … because 'changing azimuth encoding changes cluster assignment'"); Q1 last
sentence.
**Defect:** C5. The quote is §6 item 5, which says §6 step 2 (the azimuth population code, no channel) "alone
probably triggers most of" the §5 table. `roadmap_1_4.md:452-455` also says a world-channel substrate rule "fires …
the retrosplenial §5 registry".
**Failure scenario:** Q1 asks "with no channel added, which of its rows still bind?" as if the registry were about
the channel; Maxim's owner answers from §6 ("most of them, the encoding change alone triggers them"), and the
question has spent a slot on something the plan already says.
**Fix (unverified):** cite §5 line 184 for the channel and §6 item 5 for the encoding; ask instead whether the
place graph's multimodal signatures, or any change to the `world` channel (EX3), re-cluster rows the registry lists.

### EX5 SHOULD-FIX: §4 misstates R2 and departs from O163's ruling on the planner

**Where:** §4 last paragraph ("whose R2 files the pathfinder as the spinal role"); §3 ("keep their A\* as a named
ANALOG until the game builds an oracle-free body"); §4 ("A\* over the true walk grid kept for scoring and for NPCs
outside the experiment").
**Defect:** O3. R2 says the opposite (route choice is not spinal; ANALOG). O163 (3) rules "the planner is restricted
to the NPC's own map once place memory lands"; R2 says "then plans only over places the agent knows". The draft
replaces that with "until the game builds an oracle-free body" and keeps the true-grid A\* for non-experiment NPCs.
Lesson 66's "R2 files that as the spinal role" is the pre-O163 wording, which the draft copied.
**Failure scenario:** Maxim's owner reads Overdrive's stated end state for its planner as "unrestricted A\* for most
NPCs", which contradicts the pushback Overdrive is making; an Overdrive reader cannot tell which of O163 or the
draft governs.
**Fix (unverified):** quote R2 as it stands; state O163's end state (planner restricted to the NPC's own map); if the
oracle-free body (egocentric steps or exits, per Q4) is a change from O163, flag it for an owner ruling.

### EX6 SHOULD-FIX: Q1 omits a fourth stance the plan reverses: D45's "Do NOT build allocentric mapping"

**Where:** Q1; §2 D45 bullet.
**Defect:** `docs/bugs/README.md:143` (D45, open) says "Do NOT build allocentric mapping: the Reachy Mini cannot
translate", and `archive/roadmap_1_1_to_1_3.md` §"Spatial — descoped, deliberately" adopts "landmark-anchored
symbolic location" as the smallest version, with `SpatialContext` as its carrier (the dormant trigger in
`spatial.py:9`). A persisted pose with position and a place graph reverse both. The draft cites D45 only as a dead
bridge.
**Failure scenario:** the first `DECISIONS.md` entry amends the retrosplenial plan's three stances (Q1 as asked)
while D45's directive and `spatial.py`'s resurrection trigger keep pointing at the descoped design; the "two plans
both governing" problem Q1 exists to prevent survives in a third document.
**Fix (unverified):** add D45's directive and the 1.2 descope to Q1's list, and ask whether `SpatialContext`'s
resurrection trigger is retargeted or retired.

### EX7 SHOULD-FIX: Q2 presents as new a tension the retrosplenial plan already records, and misattributes it

**Where:** Q2 ("The retrosplenial plan's retained-axes invariant says commanded").
**Defect:** the invariant is Maxim's (`CLAUDE.md:115`, Reachy motion rules); the plan only cites it, and in the same
sentence answers the draft's point: "a *memory* key may want achieved instead" (line 227).
**Failure scenario:** Maxim's owner reads Q2 as missing the plan's own note and answers "already open, see §open
questions", which leaves the part only Overdrive can add unanswered: a game body's moves are refused by the world.
**Fix (unverified):** "The plan's open question already leans to achieved for a memory key (line 227); the game adds
that a refused move makes commanded and achieved differ by a whole step. Will the self-motion surface carry
achieved increments only?"

### EX8 SHOULD-FIX: relayed content stated as fact in three places

**Where:** header "Why now" ("the place-map plan's paper runs now to 1.3.8"); Q5 ("The plan already reconciles the
two rows"); Q3 ("the plan's own E3 … needs distance").
**Defect:** C20, C21. "1.3.8" appears nowhere at `ccc57918a`; the row reconciliation is not among §2's relayed
points, so the draft asserts plan content it does not even relay. The header's attribution covers §2's list, not
these.
**Failure scenario:** the session that relayed the plan, or its owner, changes it before committing (the draft's
own lesson 70 says plans move); Maxim's owner reads Q5's premise as Overdrive's claim and has to correct it first.
**Fix (unverified):** prefix each with "as relayed"; add the row reconciliation to §2's relayed list or drop
"already" and ask whether it will.

### EX9 NIT: roadmap row mixes the superseded asks with the new questions

**Where:** `docs/roadmap.md` OD-C17. The lead still reads "as questions to Maxim's
`deferred/retrosplenial_spatial_frames.md`" and "its T1 … has no firing point", then later says the place-map plan
fires T1 and the draft asks "five questions to that plan". README's row names both plans. Lesson 66's consequence
("reaches Maxim as a pushback within OD-C17") is not amended to match the convergence claim (`amended: []`).
**Fix (unverified):** retitle the lead to match the README row, mark the old asks as answered or carried, and amend
lesson 66 once EX1 is decided.

### EX10 NIT: "the Q-learner" names no baseline

**Where:** §2 kill criteria. Maxim has several (`baseline_floors.md:108` `tabular_q`; DECISIONS OD3's Q-learners).
**Fix (unverified):** "`baseline_floors.md`'s `tabular_q` floor, as relayed" if that is what was meant.

## Can each question be acted on as written?

- **Q1:** yes, once EX4 and EX6 fold; the amendment request is concrete.
- **Q2:** yes after EX7; the surface question ("through which surface") is the part only the plan can answer.
- **Q3:** yes; binary with a clear scoping follow-up.
- **Q4:** yes; three options and the consequence for Overdrive are stated.
- **Q5:** partly; its premise (EX8) must be relayed or dropped first.
- **Missing:** the T3 / E2 sequencing question and the recall key (EX1, EX3).

## Summary

1 BLOCKER (EX1), 7 SHOULD-FIX (EX2-EX8), 2 NIT (EX9, EX10). Every quotation of the retrosplenial plan, D45,
`spatial.py`, roadmap_1_4 E2 and bio_faithful rows 42/87 is verbatim, and every cited path and symbol exists at
`ccc57918a`. The errors are an attribution (C5), a heading that is false for Minecraft (C14), a misread of
Overdrive's own R2 (O3), and relayed content asserted as fact (C20, C21).
