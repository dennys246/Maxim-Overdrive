# Review of the affordance lifecycle draft (OD-C19, OD-I14)

The draft is `docs/maxim_upstream/affordance_lifecycle_DRAFT.md`, read at Maxim `2247994bd` (2026-12-12). Round 1 ran
four lenses in parallel on the uncommitted first draft: Executor (`round1_executor.md`), Bio-faithful integration
(`round1_bio_faithful.md`), Architecture (`round1_architecture.md`) and Wire integrity (`round1_wire.md`). Counts:
8 BLOCKER (X1; BF-1, BF-2, BF-3; A-B1, A-B2, A-B3; W1), 22 SHOULD-FIX, 27 NIT. The Executor reader ran Maxim's
`Executor` from a source export to prove §6's findings.

Round 1's state was never committed (the commit waited on the owner's signing prompt), so the draft the round-1 readers
read is kept as `round1_draft_snapshot.md`, and the Executor's probes as `probes.md`. The delta round
(`delta_executor.md`, `delta_bio_faithful.md`, `delta_architecture.md`, `delta_wire.md`) read fold 1 against it: no new
BLOCKER; 15 SHOULD-FIX and 11 NIT in fold 1's text. By the stop rule (`docs/code_review.md`, "Design reviews") the paper
rounds end there; fold 2 below is the author's and unreviewed.

## Fold 1 (author's account; each status is the delta reviewer's, O25)

| Finding | What the fold did | Status |
|---|---|---|
| X1 (D86 missed) | §6 is now a comment on Maxim's open D86, not a new issue; §2 cites D86 and its wiring window; OD-I14 row and lesson 71 rewritten | fixed |
| BF-1 (L4 against grounding) | L4 is a question to `grounding.md` GL4/GL5 offering evidence; no kind-keyed credit asked; §2 cites the grounding thesis | fixed |
| A-B2 (contradicts ruled body-act model) | §1 states the ruled model first (`fire_model.md` §5.4, DC-S7); L4 notes Overdrive NPCs never learn `crowbar_7_pry` | open (narrowed to SHOULD-FIX; fold 2 makes L2's Overdrive framing conditional) |
| BF-2, X5, A-S3 (L3 owner and mechanism) | L3 goes to `autonomic_layer.md` GL2b and `thalamic_relay.md` GL3, with the 0.2 touch-burn, #1161, Exp 42 and provenance named; `sem_motor_binding.md` dropped | fixed |
| BF-3, A-B3, X-N2 (L1 filters names only) | L1 covers contents, `sense(name)`, targeting and the `context` imagination trigger | fixed |
| A-B1 (two writers of "held") | L2 turns the bridge's producer off for a host that owns acquisition, and names booking on a pending return | open (half: §6 lacked L2's producer switch; fold 2 adds it) |
| W1, A-S2 (unruled 5b as settled; no `grab`) | §1 and §5 say the design is unruled and Phase 4 owns carry/drop; testbed is conditional; lesson 71's consequence is conditional | fixed |
| W2, A-S7 (5b brief; records) | 5b brief input 2 carries the narrower idea and OD-C19; O170 records the owner's direction | fixed |
| W3, BF-S4 (sense-tool plans missed) | §2 and L1 cite `sense_tool_registry.md`, `passive_sense_discovery.md`, `sem_entity_ownership.md`, `sem_tool_discovery.md` | fixed |
| W4 (composite "found") | L7 says "inferred, without running" | fixed |
| BF-S1 (no divergence tags) | each of L1 to L6 carries EARN, ANALOG or OPEN | fixed |
| BF-S2 (Reachy claim) | Reachy removed from §1 | open (§3's "in sight"; fold 2 rewrites the split) |
| BF-S3, A-S5 (L6 owner, correspondence) | L6 goes to grounding's observational framing and the ownership rule; correspondence and action recognition named; foreign-advice layer dropped | fixed |
| BF-S5, X-N5 (Mechanism A; "done and felt") | §2 says value persists, availability doesn't; L5 defines known as a sensed consequence | fixed |
| BF-S6 (pushbacks unnamed; default) | L1 and L2 each name the design they argue against; L1 asks default or opt-in | fixed |
| BF-S7, X6 (L7 owner stale) | L7 cites E7's move to GL4 and `find_programs_for_entity`; asks who owns chunking | fixed |
| X2, A-N2, BF-N4 (exception path) | §6 finding 2 | fixed |
| X3 (drop leaves `read_*`) | §6 finding 3, with the run | fixed |
| X4, BF-N1 (two NAc stores) | §2 names both stores and that fear carries across bodies | fixed |
| A-S1 (venue) | an issue of questions plus a D86 comment | fixed |
| A-S4 (kind as content label) | moot: no kind key asked | fixed |
| A-S6 (what reaches Overdrive) | §3's second paragraph | fixed |
| X-N1, A-N1 (proximity too broad) | §2: "the one proximity path is narrator-written sensors" | fixed |
| X-N3, BF-N2 | moot with L4's rewrite | fixed |
| X-N4, A-N3 (D1) | "consistent with" | fixed |
| A-N4, BF-N5 ("keeps today's behaviour") | sentence removed | fixed |
| A-N6 (player's known acts) | §3: host state, a 5b question | fixed |
| A-N7, W8 (OD-B5) | L5 and the OD-C19 row cite OD-B5 | fixed |
| A-N8 (lessons 24, 66) | lesson 71 cites both | fixed |
| BF-N3 (Gibson) | kept "to verify before filing"; ANALOG tag added | fixed |
| W5 (conflict with #131) | none: resolved at merge time with `scripts/records.py` and by hand for the roadmap row | deferred (Wire: resolves when #131 or this branch merges second) |
| W6 (#1967 only on #131) | citation removed | fixed |
| W7 (truncated lesson path) | removed | fixed |
| W9 (B-13, JP1 unglossed) | glossed | fixed |
| W10 (owner direction unrecorded) | O170 | fixed |
| W11 (`action_bar_dive.md` optimistic) | the 5b roadmap row points at D86 (OD-I14); the review note itself is not edited | fixed |
| W12 (lesson 65 muddle) | sentence removed with L4's rewrite | fixed |
| W13, A-N5 (review dir missing) | this directory | fixed |

The reports are verbatim, with private paths replaced by `<home>`, `<scratchpad>` and `<worktree>`.

## Fold 2 (author's, after the delta round; unreviewed under the stop rule)

| Finding | What fold 2 did |
|---|---|
| Exec D1 (Minecraft "picks things up today") | §1: it declares acquirable items, and D86 finds Mechanism B unreachable from every production builder |
| Exec D2 (L1's owners deferred) | L1 states both deferrals and their triggers and asks whether this is a trigger |
| Exec D3, Wire S3 (NAc rules out only the missing bridge) | §3 and the OD-I14 row: interactive mode and speculative calls remain, no acquirable tool runs under either today |
| Exec D4 (G21's baseline reported, not gated) | §2 corrected; G19 added |
| Exec D5 (autonomic §8 answers Exp 42) | L3 cites §8's GL2b(ii) row |
| Exec D6, Arch D-N3 (lesson 71) | lesson 71 adds finding 2 (read, not run) and names `round1_executor.md` |
| Arch D-S1 (§6 "Done when" vs L2) | §6's "Done when" keeps the bridge's producer switchable off for a host that owns acquisition |
| Arch D-S2, A-B2 (L2 framed as Overdrive's need) | §3: under the ruled model "held" is a world-written body sensor and Mechanism B never runs for Overdrive's NPCs; L2 is Maxim-general, Overdrive's need conditional on 5b |
| Arch D-S3, Wire S2 (O170 restates the split under `who: owner`) | O170 records only the owner's direction; the split is marked the author's reading, citing O6 and `boundaries.md` §4.3, §6.1; "for every body" dropped from its title |
| Arch D-N1 (§3 garbled, unwrapped) | §3 rewritten and wrapped |
| Arch D-N2, Wire N2 (the idea worded four ways) | the roadmap's 5b row links the brief's input 2 instead of restating it; the brief carries the D86 warning |
| Bio BF-S2 ("in sight" a host fact) | §3: the world owns physical facts; what is perceived is a perception output (rendered pixels here, a camera on the Reachy) |
| Bio D-S1 (L1 tag) | EARN, with sight as its target |
| Bio D-S2 (L2 untagged; `mechano_proprio`) | L2 also asks `thalamic_relay.md`; EARN until the grasp is felt |
| Bio D-S3 (L4 skips G19, G13) | L4's question cites G19 and G13's disagreement requirement |
| Bio D-N1 (L3 tag, provenance wording) | EARN through GL3.B3; asks which of GL3.B1's open kinds (`declared`, `reported`) a contact reading takes; G6's discount stated |
| Bio D-N2 (grayscale list) | L1: "perceived or remembers" |
| Wire S1 (row overclaims runs) | OD-I14 row: findings one and three run, the second read; the draft says so too |
| Wire S4 (evidence only in the scratchpad) | `probes.md` and `round1_draft_snapshot.md` committed here |


## Fold 3: O171, the owner's rulings on step 5b's input 2 (report: `delta_o171.md`; statuses are the reviewer's, O25, set on `1ffc861`)

| Finding | What changed | Status |
|---|---|---|
| F1 (R3 drops "or away for the player") | R3: left click stops sending `move_to`, which amends T2; whether player click-to-move survives is not ruled, and if it goes T2 changes in substance; the wording line says so | fixed |
| F2 (`fire_model.md` §5.4's Phase 4 carry and drop) | O171 names §5.4 (owner section, also in `fire_model`, with a wording); R1 says 5b builds it and edits §5.4's sentence in place; the brief lists §5.4 among 5b's contract owners | fixed (the reviewer made it conditional on the owner having accepted "build"; the author checked: the walkthrough said "build the narrower idea in 5b") |
| F3 (the §3 trigger lives only in O171) | checklist "Step 8" opens with the trigger, naming the left-click and F rows and the exit script; R3 points at it | fixed |
| F4 (the author's inferences read as ruled) | R2's "refuses no act" and R3's aim point are marked *(author's reading)* | fixed |
| Stale draft, 5b row | OD-C19's row notes that O171 supersedes the draft's "not yet ruled", its Phase 4 carry and drop and its player line; the filed draft is unchanged; the 5b row adds the sense key to what 5b declines | fixed |

The status round found two new NITs in the fold, folded after it and unreviewed under the stop rule (author's):

| Finding | What changed |
|---|---|
| N1 (`move_to` "for pathing and NPCs" read as ruled; OD-C17 argues against NPC `move_to`) | R3 marks it the author's reading: `move_to` stays on the wire, and what NPCs route by is not ruled here (OD-C17) |
| N2 (the supersession note sat in OD-C19's "Was" column) | moved to the end of the Item cell |
