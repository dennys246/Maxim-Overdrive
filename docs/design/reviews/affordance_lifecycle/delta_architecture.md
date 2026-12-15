# Delta round, Architecture lens: affordance lifecycle fold

Reader: Architecture. Tree: worktree `phase3/affordance-lifecycle`, staged diff against `origin/main` (15 files, docs
only), read against `round1.diff` and `fold_core.diff`. Maxim read only at `2247994bd`. Nothing was edited in either
repository.

**Round-1 status: 16 fixed, 2 open (A-B1 half, A-B2 residual), 0 deferred, 0 rejected.
New findings: 0 BLOCKER, 3 SHOULD-FIX, 3 NIT.**

## Status of round-1 Architecture findings (set by this reader, read from the tree)

| Finding | Status | Evidence in the tree |
|---|---|---|
| A-B1 (two writers of "held") | **open (half)** | L2 now asks that the bridge's producer be off for a host that owns acquisition and names booking on a pending return: the two-writer half is fixed. The other half of the fix, a line in §6 saying D86's fix must not make a host-driven body acquire at proposal time, is not there. §6's "Done when" asks only to move the handler off the credit path and out of its `try`, which widens the proposal-time producer. See D-S1 |
| A-B2 (draft contradicts ruled body-act model) | **open (narrowed to SHOULD-FIX)** | §1 states the ruled model first, citing `fire_model.md` §5.4 and `tile_and_client.md` §3.2 (both read; the quotes match). L4 drops the Overdrive claim, and §5's testbed is conditional. Still open: §3 says an Overdrive NPC "is reached by … L2", and L2's *Why* argues from Overdrive's contract. Under the ruled model, Overdrive offers no `pick_up` on an acquirable entity, so Mechanism B never runs for its NPCs. See D-S2 |
| A-B3 (L1 filters names only) | fixed | L1 now covers "its contents (affordances, sensor values)", `sense(name)`, name targeting and the `context` trigger, "each listed fact itself a percept" |
| A-S1 (venue) | fixed | Header: one issue of questions plus a comment on D86, as #1807 and #1810 were filed. README row matches |
| A-S2 (testbed and timeline overclaimed) | fixed | §1: "Carrying, dropping and placing are Phase 4 … none of this is built". §5: "if step 5b adopts the owner's design", "a pick-up intent in a later vocabulary". Lesson 71's consequence: "if step 5b adopts the design" |
| A-S3 (L3 restates OD-C10, wrong mechanism) | fixed (by another route) | L3 is re-aimed at GL2b and GL3 with a new ask (receptor provenance), cites OD-C10 rather than restating it, and drops the azimuth claim. It no longer duplicates OD-C10 |
| A-S4 (kind as content label) | fixed (moot) | L4 asks for no mechanism. Its divergence tag says "naming by instance is ANALOG; similarity by consequence is the EARN path" |
| A-S5 (L6 delivery) | fixed | L6 names correspondence, says a host label "would be an oracle (Overdrive rule B-13)", and needs sight plus action recognition |
| A-S6 (which asks reach Overdrive) | fixed | §3's second paragraph, and the OD-I14 row: "An Overdrive NPC has NAc, so the first doesn't reach it". Its accuracy is D-S2's matter |
| A-S7 (no decision record; brief lacks the idea) | fixed | O170 exists, and the brief's input 2 carries the idea and cites OD-C19 and O170. It restates rather than links (D-N2) |
| A-N1 (proximity claim too broad) | fixed | "The one proximity path is narrator-written sensors". Checked at `2247994bd`: `proximity` in `src/` (`body.py`, `percepts.py`, `motor.py`) means closeness to a pain threshold, not space |
| A-N2 (exception path) | fixed | §6 finding 2. The ≤50-line `small-fix` sizing wasn't added; that was optional and I don't hold it open |
| A-N3 (D1 citation) | fixed | "consistent with Maxim's game-native pressure rule" |
| A-N4 ("keeps today's behaviour") | fixed | grep: no longer in the draft |
| A-N5 (review dir missing) | fixed | `docs/design/reviews/affordance_lifecycle/` with four reports and README |
| A-N6 (player's known acts) | fixed | §3: "host state, saved and replayed, and step 5b's question" |
| A-N7 (OD-B5) | fixed | L5 and the OD-C19 row cite OD-B5 |
| A-N8 (lessons 24, 66) | fixed | Lesson 71 cites both |

## New findings (only in text the fold added or changed)

### SHOULD-FIX

**D-S1. `affordance_lifecycle_DRAFT.md::§6 "Done when"`: the D86 comment asks for a fix that turns on proposal-time acquisition, and doesn't point at L2.**
- **Evidence.** §6 is now a comment on D86, a separate artifact from the issue that carries L2. Its "Done when" is:
  "moves the handler off the credit path and out of its `try`". D86's own fix (Maxim `docs/bugs/README.md` at
  `2247994bd`, read) threads `_aut_entity_map` into `build_executor` in the Slice-1 window. Together these make Mechanism
  B fire in every configuration, still on the tool's return, with no world confirmation.
- **Failure scenario.** A Maxim author fixes D86 from its row and this comment alone, and never reads the L2 issue. Any
  host whose `execute` returns `pending` (Overdrive's `sem_stimuli.md` §4.4 shape) now gets a hold booked before its
  world decides. That is round 1's A-B1 failure scenario, made reachable by the comment's own "Done when".
- **Fix (unverified).** Add one clause to §6: the fix keeps the producer switchable off for a host that owns
  acquisition (L2), so wiring it doesn't make proposal-time acquisition the default for such a host.

**D-S2. `affordance_lifecycle_DRAFT.md::§3 ¶2` and `::L2 Why`: an L2 need is claimed for Overdrive that only the unruled item-subtree model has.**
- **Evidence.**
  - §3: "An Overdrive NPC is reached by … L2 (one writer of 'held')".
  - L2 *Why*: "Under Overdrive's propose, receipt and settle contract … Maxim would hold a thing the world then refuses."
  - Under the model §1 calls ruled, holding reaches the agent as a body sensor that `requires` names (`fire_model.md`
    §5.4: "`requires` names only sensors the body exposes (holding, reach)"). The NPC builder's tool surface is pinned
    by a golden test and offers body acts, not `pick_up` on an `acquirable` entity.
  - Mechanism B (an affordance name plus `acquirable`) therefore never runs for an Overdrive NPC under the ruled model.
    The draft names no Overdrive contract that would put an acquirable `pick_up` on an NPC.
  - L2's regeneration half ("Maxim regenerates or removes exactly the tools acquisition registered") is an
    item-subtree mechanism. That is round 1's A-B2 point, left standing in the text the fold rewrote.
- **Failure scenario.** Maxim's D86 owner shapes the host seam around Overdrive's stated need. 5b then rules body acts
  as its owners already say, Overdrive never calls the seam, and the evidence cited for it never exists.
- **Fix (unverified).** In §3, say that L2 reaches Overdrive only if 5b adopts item subtrees. Under the ruled model,
  "held" is a host-written body sensor, which already has one writer through `world_set_axis` and
  `live_world_set_sensors`. Reword L2's *Why* to say Overdrive's contract shows the hazard, not that Overdrive needs
  the seam. L2 stands as a Maxim-general ask on its own (the Minecraft body is `acquirable`).

**D-S3. `decisions/npcs_and_sem/O170-…md`: the decision credits the owner with a rule the owner didn't state, and restates the host/agent split that other documents own.**
- **Evidence.**
  - The owner's quoted direction is "a moment to refine Maxim since we should have those kinds of functionality
    inherently". The record, `who: owner`, also rules: "The world keeps every world fact (range, sight, contact, who
    holds what, what an act did)".
  - That list is the author's split (draft §3). It is a rule other modules depend on: what the bridge may write, and
    what Maxim may decide. Its owners are O6, `boundaries.md` §4.3 and §6.1, and `sem_stimuli.md` §4.4.
  - The list extends those owners: "range" and "sight" as host-owned facts are not stated in them. It now exists in
    three places: O170, draft §3 and lesson 71.
- **Is recording the direction as a decision right?** Yes. Round 1 asked for it (A-S7), and OD-C18/O159 and OD-B14/O166
  set the precedent. What is wrong is the second sentence.
- **Failure scenario.** A later session cites O170 as the owner's ruling that sight is a host-owned world fact. It
  designs OD-C18's renderer placement or a sense filter against that sentence, though no design section holds it and
  the owner never said it. Under B36, a later edit to `boundaries.md` leaves O170 stale.
- **Fix (unverified).** Keep the direction and the source. Replace the world-fact list with a citation: "the split
  stays O6's (`boundaries.md` §4.3, §6.1)". Alternatively, mark that sentence as the author's reading, not the owner's.
  `owner_section: []` is normal (107 records carry it) and is not a finding.

### NIT

- **D-N1. `draft §3 ¶2`.** "It has NAc, so §6's first finding would not stop it; L2's booking on a pending return
  would." The sentence is garbled: "would" what? It also ignores D86 itself. With no production caller passing
  `entity_map=`, acquisition is a no-op for any agent built through `build_executor` today. Say: "nothing stops the
  producer once D86 is wired; then L2's booking on a pending return reaches it". That line is also unwrapped (about
  165 characters), unlike the rest of the file.
- **D-N2. `5b_bodies_design.md` input 2, roadmap 5b row, O170, draft §1.** The 2026-12-12 idea is now worded four
  times, and the copies already differ:
  - The roadmap says the fixed keys are "for the player and NPCs alike".
  - The brief, O170 and §1 say "fixed keys for the player and offered tools for NPCs".
  - It isn't a contract, so B36 doesn't strictly bite. Still, round 1's fix said "a link, not a restatement". Let O170
    hold the wording, and have the brief and the roadmap link to it.
- **D-N3. `lessons/70` *Evidence*.** "a stronger oracle than lesson 24's". This is fine, but "run in this branch's
  review" points at `round1_executor.md` without naming it. Cite the file, so the evidence survives once the review
  directory is the only record of the run.

## Checked and found sound

- **The 5b brief's and the roadmap's status words.**
  - Both say "an idea, not a ruling" for the 2026-12-12 design, and the roadmap keeps the earlier dive recommendations
    as "not ruled".
  - "Under the ruled model those acts are body acts the held thing allows" is supported by `fire_model.md` §5.4 (the
    `strike` and `requires` holding lines) and by `tile_and_client.md` §3.2 DC-S7 (limits intersected with the item's
    capability). Nothing unruled is presented as ruled there.
  - "Left-click is `move_to` today" matches `client_rendering.md` §3's table.
- **The roadmap's OD-I14 row** frames the issue as evidence for D86, not as a game need, and says its first finding
  doesn't reach an NPC.
- **The roadmap's OD-C19 row** routes each question to its owner and offers L4 as evidence with "no mechanism asked".
- **D86's quotes** ("production-UNREACHABLE", "Slice-1 merge window") match Maxim's `docs/bugs/README.md` at
  `2247994bd`.
- **The fold table** (`README.md`) leaves every status `open` for reviewers, per O25.
- **Draft length:** 1,947 words, within the 2,500 budget.
