# Delta status: owner-sections review, fold 5e9e390 (on ecd0c96; reports on 05c434f)

Reviewer-set statuses, read from the tree at 5e9e390 (worktree `.worktrees/bodies`, read-only). Checked against
`git diff ecd0c96 5e9e390`, O201 as it now stands, and origin/main b113e46.

**Checks run:**
- `wc -w`, main → 5e9e390. bodies 5383 → 5373, boundaries 10644 → 10644, sem_stimuli 5887 → 5883, sim_core 3756 →
  3756, tile_and_client 5228 → 5223, torch_pilot 5010 → 5009. No design doc is over main's count, and every number
  matches the commit message. The checklist grew from 17762 to 18036 words; it is not a design doc.
- O201's body is 365 words, under the decision budget of 400.
- `scripts/lint_standards.py --base origin/main` (PYTHONDONTWRITEBYTECODE=1): `PASS (0 finding(s))`. The tree is still
  clean afterwards.

**Summary.** 42 findings. 36 are fixed (N2 and F7 in the commit message, which is what they asked for). 3 are fixed
with a residual NIT (D5, D6, BF-4). 2 are fixed in part and still open (S1's brief half, BF-3's last test). 1 is
rejected (N4).
The one BLOCKER (D1) is fixed: the owner's re-cut takes away the window it lived in, and a checklist item with a
plant guards the reader. The fold adds 1 new SHOULD-FIX (N-1: R2's "the core keeps its capacity" isn't bound to the
column's lower boundary) and 4 NITs.

## Status table

| Finding | Status | Evidence at 5e9e390 |
|---|---|---|
| S1 | fixed in part; **open** for the brief | torch_pilot §11 row now reads "`boundaries.md` §6.4's writer table … `kindle`'s row keeps only pilots". `docs/plans/next_steps/6_1b_torch_pilot.md` step 3 still says "`ignite`'s and `douse`'s writer rows leave `boundaries.md` §5". The author names this only in the commit message (it is outside 5b_code's file list). The tree records no trigger, so it is not deferred. Close it by the owner widening the list for one line, or by a deferral written into the tree with 6.1b's kickoff as its trigger. |
| S2 | fixed | sem §11.1 `tissue_temperature` row: "the other laws in the checklist's order (B28 first)". |
| S3 | fixed | The checklist's Sinks bullet is annotated "the fixed reservoir and the secant test are Step 5b's, O201". The stand-in's tests (idle steady state, hour ledger, three-grid cross-tier, validation) are in Step 5b's new "Warmth's plant" item. |
| S4 | fixed | boundaries §6.2: "Lifecycle lines are keyed alike with the joined `actor_id`, unstamped". |
| S5 | fixed | O201 R4 (2): "`sha256/raw-2` with members 6, 7 and 9 filled" in the same PR as `kindle`. |
| S6 | fixed (owner ruling, author-recorded) | R4 (3): "values only … a field it adds moves the header's `registry` digest, so older logs are refused by name". Member 8 stays "each digested `body_points` field" (sim_core §9), so with no fields it carries nothing. The ruling overrides the brief's shape-once rule for member 8, as the brief allows. |
| N1 | fixed | checklist Step 5b: "keyed as `join` is with the joined `actor_id` at ranks 1 and 2, carrying `body_key`". sem_5a_half.md:73 ("payload keys on") is a closed brief and describes the payload, so it is left. |
| N2 | fixed (commit message) | The fold message lists the tile §3.2 and §6.2 removals. |
| N3 | fixed | boundaries §6.2's edited bullets are now ≤120 columns (one line is 121). See N-5 for new long lines elsewhere. |
| N4 | rejected | 5b_bodies_design.md:53 is a finished brief, and the reviewer offered "leave it". Agreed. |
| A1 | fixed | sem §11.1 5b row: "one skin node per point over its depths (`tissue.py`), its convection, evaporation and radiation from a point source (`irradiance.py`); warmth's plant and stand-in". O201 R1 says the same. |
| A2 | fixed | checklist Step 5b: "Warmth's plant, its stand-in and the skin sinks" (moved tests, secant, PH2-N3 at join). The later bullets point to it. BF-3 has one residual. |
| A3 | fixed (owner ruling) | R4 merges world state and formats into (2). There is no undigested window, so no markers are needed. Roadmap 5b row: "in four PRs (O201)". |
| A4 | fixed | Shape: R4 (3) values only (see S6). Save owner: §11.1's `tissue_temperature` row no longer names "the save's body state", so §5 ("the first law", now 5b's) is its one owner. BF-4 keeps the migration half. |
| A5 | fixed | R4 places units, item numbers, body instance and `body/spec.py` with `body-protected` in (1). It places `regulate` (refused `no_regulation`), efference copy, the bridge's `ignite` and `extinguish` gone, and `kindle` in (2). It places O195's store token, `body-layers` and the held-thing rows in (3), and the pilots' `i32` in (4). `CORE_PUBLIC_SURFACE` follows `body/spec.py` and the writer scan follows the store, through their checklist items. The scenario of `regulate` accepted with no handler is gone: (2) refuses it. |
| A6 | fixed | §6.2 no longer names the payload field. O201 R3: "carry `npcs_and_sem.md` §6.6's `npc` (the `body_key`)". |
| A7 | fixed | bodies §1, §6.4, §12, tile §7 table, torch_pilot and checklist now link tile §3.2. Only tile §3.2 (line 200) says v2. Residual stale-able copy: N-4. |
| A8 | fixed | torch_pilot §11, as for S1. |
| A9 | fixed | bodies §1: "warmth (the core node and a skin node per point, O201)". |
| A10 | fixed | roadmap 5b row: "in four PRs (O201): data and loaders; world state and formats; needs and body physics; the wire. None merged". |
| A11 | fixed | Ranks are now `join` 0, `agent_ready` 1, `agent_failed` 2, `leave` 3 (boundaries §6.2; O201 R3). |
| F1 | fixed | as for N1. |
| F2 | fixed | as for A8. |
| F3 | fixed | sim_core §9 member 5: "`join`, `leave` and lifecycle lines included". |
| F4 | fixed | "unstamped, one per kind, actor and tick at most (O201)". |
| F5 | fixed | as for S2 and A1. The plant and evaporation are in the 5b row; immersion, damage and accuracy fall under "the other laws". |
| F6 | fixed | as for S3. |
| F7 | fixed (commit message) | as for N2. |
| D1 (BLOCKER) | fixed | R4 (2) lands world state and vocabulary v1 / intent log v2 in one PR, so no v1 log ever coexists with body kinds. Checklist Step 5b adds "The reader admits a kind only in a vocabulary that has it, apart from the core's rank table … plant: a `join` line in a vocabulary-0 log is refused by name, never a `KeyError`". |
| D2 | fixed (owner ruling) | The window is gone: members 6, 7 and 9 are filled in the PR that adds the state (R4 (2)). Body-point fields in (3) enter member 8 the moment they exist. |
| D3 | fixed (owner ruling) | The checkpoint is in R4 (2), with the state it must hold. |
| D4 | fixed | as for S5. `PER_TICK`'s pilots exclusion is code that (2) must change; sim_core §9 already says a checkpoint holds member 6. |
| D5 | fixed; residual **NIT** | R4 (2) fills 6, 7 and 9, and member 8 alone grows in (3), refused by `registry` digest. The NIT half is unaddressed: (2) records `v2/`, and (3)'s registry move makes that golden refused, so (3) re-records `v2/` on CI's image as a named break. Neither R4 nor the checklist says so. |
| D6 | fixed; residual **NIT** | Uniqueness is stated ("one per kind, actor and tick at most"), and lifecycle lines now precede `leave`. Unstated: who enforces the uniqueness (the host coalesces, otherwise `TickRule` refuses the batch). Also unstated: whether "the joined `actor_id`" covers `agent_failed(build)` for a refused join, whose id was consumed but never joined. The absent-actor outcome is still open. |
| D7 | fixed | as for F3. Member 5 now holds them with index, refusal number and effects, so they are stepped. |
| D8 | fixed | as for N1. |
| BF-1 | fixed in text; see **N-1** | sem §3.1: "in 5b one node over the column's depths (O201), so the core's capacity holds". O201 R2 says the same. The checklist gives capacity = area × deepest depth × ρc and a Known gap for the slower surface. |
| BF-2 | fixed | as for S2. |
| BF-3 | fixed in part; **open** | Moved: idle steady state, hour ledger, metabolic-source plant, three-grid cross-tier, validation, PH2-N3. Not moved: "with effectors fixed, the two-node steady state in closed form" (checklist "The core and thermoregulation", line ~1000). It is in neither "Warmth's plant" nor "The core node" (the latter only says "the steady state catches neither"). Yet the later bullet now says "its tests are Step 5b's". |
| BF-4 | fixed (owner half); residual **NIT** | One owner now: §5 "the first law" and §11.1's row no longer names the save's body state. §11.1 says the column is "a recorded break (`sim_core.md` §12)". Unstated: what a save v0 holding one-node skin does when the column lands (refuse by version, or a named lossy migration). Step 9's checklist is the natural trigger, but the tree records none. |
| BF-5 | fixed | Warmth's plant item: "The stand-in reads what rows will carry (`core_temperature`, the area-mean skin node), so it moves into Maxim unchanged (M20)". |
| BF-6 | fixed (actor_id: "joined", "unstamped"; order: before `leave`) | The absent-actor edge is D6's residual. |

## The fold's own diff

**N-1 SHOULD-FIX: `sem_stimuli.md::§3.1` and `checklists.md::Step 5b, "Warmth's plant"`. R2's "the core keeps its
capacity" is not tied to the column's volume.**
- The 5b node's capacity is "area × deepest depth × ρc". The column puts "a node at each declared depth" (0.1, 2 and
  10 mm; checklist "Tissue").
- A node-centred column gives its deepest node a control volume that extends past 10 mm, half a spacing deeper or to
  wherever the core boundary is put. Nothing states that the column's lower boundary is the deepest declared depth.
- §2.2's "declared depths" are also the row's sensing depths. A body may declare them shallower (receptors sit at
  20–570 µm, §0), and then the 5b node shrinks to about 0.6 mm.
- Failure scenario: `tissue_temperature` builds a standard Pennes column whose deepest control volume reaches about
  14 mm. Skin capacity grows again, the core drops, and every NPC's core time constants move: the change BF-1 named,
  now hidden behind a design line that says it can't happen.
- Fix (unverified): one clause in §3.1. The skin volume is the point's area × [0, d_max], with d_max its deepest
  declared depth. The column partitions exactly that volume, and its inner boundary is the core node.

**N-2 NIT: `bodies.md::§11`, the core-node transient's illustrative body.**
- The numbers (skin 13.3 kJ/K, a node about 2 mm deep; core 231.7 kJ/K; 264 s and 19,500 s; 6.3 × 10⁻⁴ K against
  1.5 × 10⁻³ K) describe a body R2 no longer builds. Over 10 mm the skin is about 67–72 kJ/K, per BF-1's own figures.
- The bar formula stands. The derived example should be re-derived for the shipped body before measuring (B30), or
  marked as illustrative only.

**N-3 NIT: `checklists.md::The SEM stimulus laws`.**
- "The core and thermoregulation" and "Sinks" still carry their test text in full, now duplicated in Step 5b.
- Closing 5b's items leaves the same tests open-looking in the later section.
- Cut the moved tests there to the pointer. The checklist has no word budget, but two copies drift.

**N-4 NIT: `roadmap.md:92` (Imagination budget row).**
- It still ends "5b's code takes action limits v2". The statement is correct today.
- It is a version copy that A7's one-owner fold missed; link tile §3.2 instead.

**N-5 NIT: line wrap in prose lines the fold added past 120 columns.**
- bodies §1: 125 and 147.
- sem §3.1: 197.
- sim_core §9 member 5: 160.
- checklist Step 5b's "Action vocabulary v1" line: 156.
- Pre-existing lines in these files also overrun, so this is cosmetic.

**Checked, no finding:**
- sem §0's "Limits" bullet was cut as a restatement. §3.3 (no `drive:`) and §6.4 (what the LLM sees; no learning claim
  from an LLM-primary NPC) still hold both halves. npc_inspector's `§0` citation is about the line, not Limits.
- bodies §12's "More ticks publish a `Frame` … breaks no digest" was informational, and cutting it loses no contract.
- The torch_pilot row "`kindle`'s row keeps only pilots" holds against torch_pilot §9.4: `douse` stays but writes
  nothing ("applied and fruitless").
- The decision indexes were regenerated, and the lint passes.
- O201's `owner_section` cell "§3.1, §11.1" matches the edited sections.

## Counts

- Round 1: BLOCKER 1, SHOULD-FIX 28, NIT 13. Fixed: 36.
- Fixed in part, still open: S1 (brief half), BF-3 (one test).
- Residual NITs: D5, D6, BF-4.
- Rejected: N4.
- New in the fold: SHOULD-FIX 1 (N-1), NIT 4.
