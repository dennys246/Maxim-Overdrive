# Round 1 fold: what changed per finding

The author's fold of round 1 (`README.md`), on the uncommitted tree after `e875376`. **No status is set here:**
reviewers set each finding's status from the tree (O25). "Not folded: review Qn" names the README's owner question.
Sections are `bodies.md`'s unless named; "tile" is `tile_and_client.md`, "sem" `sem_stimuli.md`, "CL" checklist
"Step 5b". The seven reports are frozen verbatim (`freeze.sha256`), since they cite a lesson that is only on #133.

**Verification used throughout:** V1, the core node's closed form, computed (scratch script, numpy and scipy on
this worktree's `.venv`): two-node system, core 231.7 kJ/K, skin 13.3 kJ/K, K = 20 W/K, G = 30 W/K, time constants
264 s and 19,488 s; backward Euler max error over 600 s 2.52e-3, 1.26e-3, 6.30e-4, 3.15e-4 K at Δt 0.4, 0.2, 0.1,
0.05 s, against the bound (Δt/2)·∫|T″| = 6.15e-3 … 7.69e-4 K (ratio 0.41 at each); a 10× core capacity moves the core
2.17 K, a cadence-5 law stepping one tick 4.97 K. V2: `src/` at `91120b1` read (`intents.py` `KIND_RANK`,
`LogRecord`; `intent_log.py` `Header.read` checks format version, then scheme, vocabulary, protocol; `refusals.py`
classes). V3: pymaxim 1.3.5 in `.venv`, `maxim/embodiment/tool_bridge.py` lines 972–993 read: `drop`, or `use` with a
drop action, emits `entity_released` for any `object` or `target`, with no `acquirable` check. V4: owner sections read
(tile §1.3, §2–§4, §6.2; sem §3.1, §4.1, §4.5, §6.2, §7.1, §11.1; boundaries §6.1–§6.4; sim_core §5.1, §6).
V5: `lint_standards.py --base origin/main` PASS.

## BLOCKERs

| Finding | What changed | Verified | Not folded |
|---|---|---|---|
| D-B1 | §6.2 rewritten: join/leave are not intent records, no `seq`/`apply_us`, key `(apply_tick, 0, 0, actor_id, 0)`; host stamps `last_actor_id + 1` at the door, replay reads it; ids from 1, never reused (rejoin = new id); refused join consumes its id, makes no item; `last_actor_id` in `Bodies`, checkpointed and digested (§2, §12); CL §6.2 tests | V2: `TickRule` duplicate check is per intent; `LogRecord` needs kind in `KIND_RANK` | Placement in boundaries §6.2: review Q1 |
| D-B2 | Instance content inline in `join` (§6.2); §13 lists need and coupling files, item types, body and need law versions for boundaries §6.3's refused world part; §12 header bullet | V4: §6.3 digests archetypes, not instances; SEM slots only reported | Owner edit: review Q1 |
| D-B3 | §6.1: fixture at log v1 with only `vocabulary: 0`, asserting the field, with a deleting plant; v0 golden is the format-version fixture (§12, CL §6.1, §12) | V2: `Header.read` order | — |
| A-B1 | §8.2: effectors slot (carried by `regulate` keyed by need and effector, ranges as ceiling, §6.4); intake acts stated as vocabulary bumps (§6.1, §8.2); reads of body laws' and other needs' fields; warmth's perfusion as `perfusion_exchange` (§8.2); need laws in sem §7.1's allowlist; need order made irrelevant (§2) | V4: sim_core §5.1 "laws couple only through fields", `contact_exchange` pattern | Whether stores are registry fields: review Q2 |
| A-B2 | One line in §8.2 | — | review Q2 |
| A-B3 | §13 restructured: owner edits listed with their content | — | review Q1 |
| Wire B1 | One line in §7.1, §7.3 | — | review Q4 |
| Wire B2 | §13 names each edit's content (ranks, scheme, members, scene keys) | — | review Q1 |
| P-B1 | §11: transient closed form, step refined apart from the tick, bar (Δt/2)·∫|T″|, order 1; the steady state demoted; CL core-node item with capacity and cadence plants | V1 | — |
| P-B2 | §8.2 "Warmth through the interface": perfusion computed once by warmth, handed to tissue through `perfusion_exchange`, booked when it lands | V4 sim_core §5.1 | — |
| C-B1 | One line in §1 | — | review Q4 |
| C-B2 | One line in §7.1 | — | review Q4 |
| BF-B1 | §8.2: couplings write plant inputs only, never an effector or what scales one; shivering is `metabolic_rate`; energy reads that effector; new example (dehydration capping deliverable sweat); "modulator inputs" renamed plant inputs | V4 sem §3.1 PH2-S2 (c) | Lesson 62's amendment: `docs/lessons/` is outside the brief's files |
| BF-B2 | One line in §6.1 and §10 | — | review Q3 |

## SHOULD-FIX

| Finding | What changed | Verified | Not folded |
|---|---|---|---|
| E1 | New code `no_regulation`, stage 2 (§6.1, §6.3); sem §3.1 edited from `malformed` | V2: no `malformed` code | NPC receipt: review Q3 |
| E2 | §6.3: 5b first produces every reserved code tile §3.4 gives its kinds; class strings move (§13) | V2 `refusals.py` 168–180 | — |
| E3 | §5.3: `kindle` keeps `no_igniter` for an empty hand too, matching tile §6.2 | V4 tile §6.2 | — |
| E4 | Need laws added to sem §7.1's allowlist; `Items` leaves the body store (§2); boundaries §6.4 rows in §13 | V4 | §6.4 itself: review Q1 |
| E5 | Instance content inline in `join` (§6.2) | V4 | — |
| E6 | Gaze is yaw and pitch from `facing` in mrad, 2 × i16 (§3.3, tile §2.2); no canonicalisation; NaN plant replaced by `not_int` (CL) | 36 B row recounted: 4+1+12+4+4+1+1+1+2+4+2 | — |
| E7 | `douse {point_mm}`, target null (§5.3, §6.1) | V2 `_PARAMS["douse"] = ()` | — |
| E8 | Body-modulator rule removed from §9 | `kinematics.md` §10 read | — |
| E9 | Tile §2.2: `energy` and `dose` wait for stores of their own; §8.1 says the registry holds body stores | — | — |
| E10 | Status line and roadmap 5b row: merges after #133 | — | — |
| A-S1 | Tile §2.3 predicate edited in place (posture height; every step < radius); the patch bullet removed; §3.2 loader refusal | — | — |
| A-S2 | `actions.yaml` keys in tile §3.2 (gaze ceiling added there); §6.4 links; `regulate` ceilings from need files | — | — |
| A-S3 | `holder` is the one record; `held` derived at publication (§5.2, tile §2.2) | — | — |
| A-S4 | `Items` moved to `core/items.py`, outside `body-protected` (§2); `items` dropped from sem §7.3 and the module table | — | — |
| A-S5 | Applier records the drop point; the motion step rests and re-rests on `topology_version` (§5.2) | V4 sim_core §5.1 | — |
| A-S6 | Kind classes stated (§6.1); `douse` params; tile §3.1 Authority edited to link | — | — |
| A-S7 | Other needs' fields read as held at tick start, so order changes nothing (§2); determinism bar forward/reversed (§11, CL §2) | — | — |
| A-S8 | Bounds are impossibility only; a law owns depletion; test need runs past it (§8.1, §8.2, §8.4) | — | — |
| A-S9 | Need file's `rows` list removed; models' reads are the one statement (§8.2) | — | — |
| A-S10 | Cues built with their first consumer, wire column with them (§1, §8.2) | — | — |
| A-S11 | §7.2: no perceiver reads the needs table, `charge` or appearance; leak scan in CL §7 | — | — |
| A-S12 | Sem §7.3 evidence says "before `needs`"; first sentence restored to main's | `git show 91120b1:` text | — |
| A-S13 | Status line: merges after #133 | — | — |
| Wire S1 | As E5 and D-B2 | — | Header edits: review Q1 |
| Wire S2 | As D-B3 | V2 | — |
| Wire S3 | As D-B1; held item from the spawn's `holding`, not the line | V4 tile §1.3 | — |
| Wire S4 | §6.1 params; record `schema_version` 1 with nullable target (§6.1, §12); `strike` keeps v0's | V2 | — |
| Wire S5 | §6.1: 5b removes the bridge's `ignite` and `extinguish` | V4 fire_model §5.4 | — |
| Wire S6 | As E1, E2; `drop` into solid now `space_taken`, not `not_on_surface` | — | — |
| Wire S7 | As E6 | — | — |
| Wire S8 | `charge` per session (§7.2); appearance rows on first delivery and resync (§4); cues as A-S10 | — | Per-session encoding: review Q4 |
| Wire S9 | §6.1 states when a kind joins and that tests are 5b's only callers; tile §3.3 wording "no client message yet" | — | `hello`'s `protocol`: review Q4 |
| Wire S10 | Sem §4.5: breathing sentence and ceilings edited | — | §11.1's breath: review Q1 |
| P-S1 | As A-S8 | — | — |
| P-S2 | §3.2: every posture has the same site points; loader refuses otherwise | — | — |
| P-S3 | §2: one walk grid per posture height; a posture change replans; tile §2.3 | — | — |
| P-S4 | CL §3.2 names observables and the 0.2 m quantisation margin | — | — |
| P-S5 | Bar: rest within one cell (dx) of the authored support (§11, CL §5.2); structure-object gap in §5.1 | — | — |
| P-S6 | Re-rest on topology change (§5.2); CL plant with `imagine` | — | — |
| P-S7 | §8.2: cell exchange deposited over a declared volume by overlap, reads as reductions; §8.3 air arithmetic | Re-derived: 20e-6/0.008 = 0.25%, /1.25e-4 = 16% | — |
| P-S8 | §8.2: a cadence-N law reads an accumulator's integral; CL square-wave plant | — | — |
| P-S9 | Energy reads `metabolic_rate`'s accumulator (§8.2, §8.3) | — | — |
| P-S10 | As E6 | — | — |
| P-S11 | Sem §3.1: core node is 245 kJ/K less the columns'; §11 validates the total | V1 uses the split | — |
| D-S1 | §2: row order by `actor_id`/`item_id`, points in site-set order | — | — |
| D-S2 | §2: motion state, counters, plant inputs, accumulators in `Bodies`/`Items`; cadence phase `tick % cadence`; CL checkpoint test | — | sim_core §9 checkpoint text: review Q1 |
| D-S3 | §2: rehash on a window-bumped version | — | — |
| D-S4 | §8.2: sums in `(actor_id, point)` order | V4 boundaries §6.2 | — |
| D-S5 | — | — | review Q2 |
| D-S6 | §6.1 ranks: posture, gaze 20; grab, drop, regulate 30 | — | boundaries §6.2 placement: review Q1 |
| D-S7 | §5.2: item table read sequentially in key order; CL tests | — | — |
| D-S8 | §12 lists record, scene, actions, protocol, registry, content, laws; publication said not a digest break | — | — |
| D-S9 | §8.2: bands decided each tick in the simulation lane | — | — |
| C-S1 | Rule kept (§7.2) | — | Encoding: review Q4 |
| C-S2 | `charge` for own held item only (§7.2) | — | — |
| C-S3 | `welcome`'s store list carries unit and wire scale (§7.3) | — | — |
| C-S4 | As A-S10 | — | — |
| C-S5 | As Wire S8; `appearance_version` starts at 1 | — | — |
| C-S6 | As E6: gaze held relative to `facing` can't leave its range | — | — |
| C-S7 | `welcome` carries part names and posture heights (§7.3); §3.1's "sent by name" sentence removed | — | Drawn-figure divergence: step 8 |
| BF-S1 | — | — | Needs a Maxim run (B44) before its units and polarity rule is verified; sem §3.2's worker checks are outside the brief's files |
| BF-S2 | §5.2: no bridge affordance named `pick_up`, `drop` or `use` carries `target`/`object`; CL scan | V3 | — |
| BF-S3 | Gaze egocentric (§3.3); act target by percept id, reduced by the adapter (§5.3) | — | — |
| BF-S4 | §5.3: the agent line's NPC builder owns tool names and their surface, checked against affinity words | — | — |
| BF-S5 | As A-S8; the deleted sem sentence's meaning moved to §8.1 | — | — |
| BF-S6 | §5.1 gap states perception; §7.2 names the item table as the renderer's input | — | — |
| BF-S7 | §8.3: breathing a default rhythm an agent overrides, ANALOG; sem §4.5 links | — | — |

## NITs

| Finding | What changed | Verified | Not folded |
|---|---|---|---|
| E-N1 | §6.1: v1 adds the moves too | V2 | — |
| E-N2 | §7.3 sentence removed; protocol is review Q4's | — | — |
| E-N3, A-N7 | Not restored in sem (budget: 5,893 of 5,898); its meaning is in §8.1 | — | Sem budget |
| E-N4 | As BF-S7 | — | — |
| E-N5 | §13 lists sim_core §2's row | — | review Q1 |
| E-N6, Wire N1 | Ids start at 1; held item's `pos_mm` is its holder's (§5.1); counters are members (§12) | — | — |
| E-N7 | §5.1 marks the button order the author's reading | — | — |
| E-N8 | §11 validation drops tile's convection; names sem §3.1's per-point convection | — | — |
| E-N9 | §13 names `body-layers` | — | — |
| A-N1 | §6.1 states the test for joining v1 | — | — |
| A-N2 | — | — | Unifying `no_igniter` with `empty_handed` edits tile §6.2: review Q1 |
| A-N3 | "need order" named (§2); "field-registry order" in §12 | — | — |
| A-N4 | §7.1 links tile §2.2's columns; §6.1 no longer lists kinds (the contracts lint, V5) | V5 | — |
| A-N5 | Counter only in `Items` | — | — |
| A-N6 | Per-act "item maximum" (§5.1, §5.3) | — | — |
| Wire N2 | As E-N1 | — | — |
| Wire N3 | As C-S3 | — | — |
| Wire N4 | As E10 | — | — |
| Wire N5 | `scars` reserved via `schema.py` (§4) | `Schema.reserved` exists | — |
| Wire N6 | §6.4 says `grab` and `drop` | — | — |
| Wire N7 | `Simulation.step` refuses past 2³² − 1 (§7.3) | 2³²·0.1 s = 13.6 years | — |
| P-N1 | Property tests moved out of Verification (§11) | — | — |
| P-N2 | As A-S7 | — | — |
| P-N3 | Positive face side (§5.2, CL) | — | — |
| P-N4 | §8.2: each law ships its closed form and cross-grid test | — | — |
| P-N5 | Warmth's store is a temperature in kelvin (§8.1) | — | — |
| D-N1 | `sha256/raw-2` (§12) | — | — |
| D-N2 | Radius to integer mm at load, half to even (§5.1) | — | — |
| D-N3 | Rest height half to even from µm (§5.2) | — | — |
| D-N4 | Scene item list order (§2) | — | — |
| D-N5 | Posture applies in step 1, motion uses it in step 2 (§3.2) | — | — |
| D-N6 | `appearance_version` wraps; compare for inequality (§4) | — | `path_version` is tile's, unchanged |
| C-N1 | Posture index into the archetype's list (§3.2) | — | — |
| C-N2 | As A-S3, Wire N1 | — | — |
| C-N3 | Acts by kind name (§7.3) | — | — |
| C-N4 | §4: telling bodies apart without colour is step 8's | — | — |
| C-N5 | Scars join the row with the damage law's bump (§4); gaze sent on change, coalesced (§3.3) | — | — |
| BF-N1 | §8.1: `dose` is a store, not a need | — | — |
| BF-N2 | Renamed plant inputs (§8.2) | — | — |
| BF-N3 | Reach from the axis segment marked ANALOG (§3.2); "hand's skin points" (§7.2) | — | — |

## Counts and budgets

The reports hold 123 findings, not the README's 121: `architecture.md` lists 13 SHOULD-FIX (A-S1–A-S13) and 7 NITs
(A-N1–A-N7) against its count line's 12 and 6. Of the 123: **folded in the design** 110, P-S4 among them **moved to
the checklist** as a test (its observables and margin), with checklist tests added for about 20 others; **left for
owner questions** 9 wholly (A-B2, A-B3, Wire B1, Wire B2, C-B1, C-B2, BF-B2, D-S5, A-N2), and the placement or one
part of 13 folded findings points at a question (D-B1, D-B2, A-B1, E1, E4, E-N5, Wire S1, S8, S9, S10, D-S2, D-S6,
C-S1); **not folded for other reasons** 3 (BF-S1, E-N3, A-N7), plus BF-B1's lesson 62 amendment as a part.
`bodies.md` 5,969 of 6,000 words; owner documents against `91120b1`: tile 5,233 of 5,235, sem 5,893 of 5,898,
fire_model 5,426 of 5,427 (unchanged by this fold), roadmap 13,377 of 13,464. `checklists.md` is a plan, not a
design: 15,121 on main, 15,795 now, the step's test list (B32 sends mechanisms there).
