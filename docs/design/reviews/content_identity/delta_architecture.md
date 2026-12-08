# Content identity, delta round: Architecture

Scope: the fold's diff only, `git diff d34b0e1..92c2a0e` on `phase1/content-identity-review`, read against round 1's
Architecture findings (`round1_architecture.md`), the README's stop rule, O137 and fold table, `docs/code_review.md`
("Design reviews") and CLAUDE.md's one-owner rule. Surrounding text read only to check the fold's claims:
`boundaries.md` §6.2–§6.3 (against main, `git diff 27a36da..92c2a0e`), `tile_and_client.md` §2.1, `sim_core.md` §6,
§9, `sem_stimuli.md` §7.4, `generation_harness.md` §7 (U11), §8 and H4, `subcell_solids.md` §11.2, the content
identity review brief's "Files you may touch", the roadmap's rows 7 and 9, `checklists.md` (step 5b's `join` item,
step 9), `src/simcore/core/fields.py` and `scene.py`. Word count: `wc -w docs/design/ip_and_licensing.md` gives
1,526 (main 1,580), as the README says. Nothing was run beyond `git`, `grep` and `wc`.

Counts: round 1: 11 fixed, 1 deferred, 1 open. New: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT.

## Round-1 statuses (read from the tree at 92c2a0e)

| Finding | Status | Evidence in the tree |
|---|---|---|
| A1 BLOCKER, store in two layers | fixed | "host metadata" is gone from §6. Item 4 makes the store, references and provenance world state with registry writers (Topology, construction, the loader: the same tuple `fields.py` gives `regions`), checkpointed, saved, "never perceivable", built by a core step. Item 6 cites `sem_stimuli.md` §7.4, whose `perceivable` flag is the guard (`sim_core.md` §6 lists the flag as a registry column). The lesson still says "host metadata"; see AD2. |
| A2 SHOULD-FIX, no writer path, no digest member | open (narrowed) | The writer half is fixed: item 4 says Topology sets each in the naming batch and it rolls back with it, and names the declared writers. The digest half is not: item 4 says only "they join the tick digest under a new scheme name". It never names `sim_core.md` §9, the owner of the member list and its order, and nothing says the content store step amends §9. The README's fold table says "the member list is `sim_core.md` §9's, amended by the content store step" (row D1, D4, A13). That text isn't in `ip_and_licensing.md` (`grep -n "§9\|sim_core" docs/design/ip_and_licensing.md` finds nothing), so the fold table overstates the fold. Failure: the store step adds its members and a scheme name in code, §9 keeps listing members 1–6, and the next reader of §9, the digest's owner, sees a member list the code doesn't match. Fix (unverified): item 4 adds "(members and order: `sim_core.md` §9, amended by that step)". |
| A3 SHOULD-FIX, provenance's state class | fixed | Item 4: derived within a segment, checkpoint state at a restore. The checklist makes the store, references and records `Checkpoint` members, restored equal. 6c's brief and 6c's checklist item require the restore identity to cover every checkpoint member. |
| A4 SHOULD-FIX, `SpecId` restated in three documents | deferred | Reason: `subcell_solids.md` §11.2 and `generation_harness.md` §8 are outside the brief's touch list. The copies don't contradict item 1 yet: both describe the v1 form, and item 1's N is 1 from then on, but neither mentions micrometres or the lower-corner translation. Trigger: the third planning session's sweep, or the next edit of either file, whichever comes first. |
| A5 SHOULD-FIX, version semantics contradict | fixed | Item 1: every id is in the current version N, older specs migrated first, written `v<N>:`, never stored by a world file; comparing two versions' ids is refused. The `v<N>:` prefix gives the refusal something to key on, such as verdicts keyed by an older id (`generation_harness.md` §5.2). Refusing older logs at a spec bump follows from §6.3's content-mismatch rule once spec v1's step adds the version, and §6 rightly doesn't restate it. |
| A6 SHOULD-FIX, item 5 restated the log contract | fixed | §6 no longer describes the header. Item 4 links §6.2 for "derived". `boundaries.md` §6.3 is back to main's text: `git diff 27a36da..92c2a0e -- docs/design/boundaries.md` shows only §6.2's derived-list line. |
| A7 SHOULD-FIX, nothing to name the spec version at 6c | fixed | O137 ruling 2. 6c's brief no longer lists a spec version and its touch list drops `imagination.py`. Spec v1's step adds the version with an `intent_log` bump that reads an absent value as v0. |
| A8 SHOULD-FIX, step 7 is a protocol step | fixed | O137 ruling 3: the store is a core step of its own, and step 7 only sends ids. Checklist "Step 7" points to "Content identity". The scheduling gap that remains is new text, AD1. |
| A9 SHOULD-FIX, leak scan runs before what it guards | fixed | The scan moved to the content store step, with "planting one turns it red". The wrong anchor (`sem_stimuli.md` §9) became §7.4. |
| A10 SHOULD-FIX, renumbering orphaned U11 | fixed | The old numbering is restored, so §6.2 is provenance again and U11's "§6.2" and §8's "§6.1" land on the right items. Item 2 says offline-generated props gain an origin before the first ships, and the checklist ties that to H4 (`generation_harness.md` H4, the first consumer). |
| A11 NIT, a scene region's "spec" undefined | fixed | Item 1: "A scene region is its one named primitive in that form". Item 3 makes a change to a shared primitive key a spec format bump. |
| A12 NIT, admin material edit | fixed | Item 4: "damage and material edits never change it". The checklist tests it. |
| A13 NIT, step 7's break filed under 5a's §12 | fixed | The §12 reference is gone. The break is a new digest scheme name, refused by name. |

## New findings (text the fold added)

### AD1 SHOULD-FIX: the content store step has no stated predecessor, and it needs `body_key` from step 5b

**Anchor:** `roadmap.md::Phase 1, the content identity bullet` ("a core step of its own before step 7"),
`checklists.md::Content identity` (the content store step, its provenance item), `ip_and_licensing.md::§6 item 2`
(creator is "the acting body's `body_key` ... resolved at apply").

**Defect.** O137 ruling 4 makes provenance's creator a `body_key`, and the content store step's checklist tests that
an imagined placement's record holds "the acting body's `body_key`". That value doesn't exist in the engine yet.
`join` records gain `body_key` in step 5b's code (`checklists.md`, the 5b list: "`join` records carry `body_key`"),
and the persistent mapping is save v0's (`tile_and_client.md` §2.1; checklist "Step 9": "the actor and pilots tables
and `body_key`"). The fold says only that the step comes "before step 7". Nothing says it comes after 5b's code. Step
7's roadmap row still triggers on "6c and 5b" and doesn't wait for the store step, and checklist "Step 7"'s new
sentence ("its tests are in 'Content identity', below, after the content store step") reads either as a place in the
list or as an order.

**Failure scenario.** The third planning session reads "before step 7" and runs the store step right after 6c,
beside 5b's code. That session has bodies with no `body_key`. It either records `actor_id`, which ruling 4 forbids
because it is session-scoped and not unique across a restore (T2, W4), or invents a placeholder key that a later step
has to migrate in a save format. Or step 7 starts on its own trigger before the store exists and computes ids in the
protocol layer, which is A8's failure again.

**Fix (verified by reading only, not run):** the roadmap bullet, which is in the brief's touch list, says "after 5b's
code (`join` records carry `body_key`) and before step 7, which waits for it". Row 7's trigger is outside the touch
list and is the third planning session's to change; the bullet should say that session changes it. The checklist
"Step 7" sentence should say "after the content store step merges".

### AD2 NIT: lesson 60 calls the store "host metadata", the layer word A1 removed

**Anchor:** `docs/lessons/60-a-creator-chosen-name-is-a-percept-that-carries-identity.md::Consequence`.

**Defect.** The lesson says "host metadata (`SpecId`, provenance) stays out of percepts by rule and by a leak scan
(`ip_and_licensing.md` §6 item 6)". Item 4 now makes them core world state, and the leak scan is the content store
step's checklist item, not item 6.

**Failure scenario.** Lessons are the evidence base that pushbacks to Maxim cite, as the project's standard says. A
later reader, or the store step's author, takes "host metadata" from the lesson and puts the store under
`simcore/host`. That is A1's failure, coming in through the lessons file.

Fix (unverified): "world state that is never perceivable (`ip_and_licensing.md` §6 items 4 and 6, a leak scan in
the content store step)". Trigger if left: the content store step.

### AD3 NIT: step 9's "`body_key` resolves to a body in the save" assumes bodies outlive their creators' sessions

**Anchor:** `checklists.md::Content identity, Step 9`.

**Defect.** The test refuses a save whose provenance record names a `body_key` with no body in the save. No design
says what happens to a guest's body when the guest leaves (`boundaries.md` §6.2, "Joins and leaves are records").
Provenance is meant to outlive its subject: a destroyed region keeps its reference (item 4).

**Failure scenario.** A guest imagines a crate and leaves. If leaving removes the body, the next save holds a
provenance record naming a `body_key` that isn't in the save, and save v0's own reader refuses a valid world. Or step
9 keeps every body forever so the check can pass, which is a decision about body lifetime made by a provenance test.

Trigger: step 9. It is decided there along with body lifetime at a leave, or the check becomes "resolves to a
`body_key` the save's key table has ever held".

## Checked and found sound

- `boundaries.md` §6.3 equals main's text. §6.2 changes only the derived list, so the "one owner for the header"
  claim holds.
- The writers named in item 4 match the registry's existing pattern for `regions` (`fields.py`: Topology, then
  construction and the loader). Construction goes through Topology (`sim_core.md`, "Construction to
  `Simulation.from_scene`, through `Topology`"), so "set by Topology" and "construction" as a declared writer agree.
- `tile_and_client.md` §2.1 defines `body_key` as cited, and `boundaries.md` §6.2 states "one ordering key" for
  item 2's priority rule.
- O137's record (`decisions/boundaries/O137-…`) agrees with the README's five rulings and with §6 as folded.
- The 6c brief's restore-identity requirement ("must cover every checkpoint member") is a requirement on the ruling
  6c writes into §6.3, so §6.3 stays the owner. It isn't a second copy of the contract.
