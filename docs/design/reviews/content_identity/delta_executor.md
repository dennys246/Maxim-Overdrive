# Content identity, delta round: Executor

Scope: the fold `d34b0e1..92c2a0e` on `phase1/content-identity-review` (base 27a36da, origin/main). Read:
`docs/code_review.md` ("Design reviews", the Executor row), this directory's `README.md` (stop rule, O137, fold
table) and `round1_executor.md`, the fold's whole diff, and to check its claims: `src/simcore/core/geometry.py`
(`whole_micrometres`), `scene.py` (`BOX`, `CYLINDER`, `PRIMITIVE`), `imagination.py` (`SPEC_KEYS`, `parse`,
`Imagine`), `topology.py`, `writers.py`, `subcell_solids.md` §11.2, §12, §13, `fire_solid.md` §5.2,
`sem_stimuli.md` §7.4, `tile_and_client.md` §2.1, `checklists.md` "Step 5b", "Step 9" and "Content identity", the 6c
brief, and `boundaries.md` against main.

## Checks run

- **Exit test** (`docs/plans/next_steps/content_identity_review.md`), run with `.venv` at 92c2a0e: exit 0. The status
  line no longer says "note, not a reviewed design"; `ip_and_licensing.md` is 1,526 words against main's 1,580; the
  `*bio*` and `*trust*` reports exist (the round-1 ones are committed; the working tree also holds three uncommitted
  delta reports, which the `ls` doesn't need); `git diff --quiet origin/main -- src tests data` exits 0;
  `scripts/lint_standards.py` prints `PASS (0 finding(s))`. `prepush: PASS` and the CI jobs were not run by me.
- **Budgets:** `boundaries.md` 10,750 words, main 10,750. `git diff 27a36da..92c2a0e -- docs/design/boundaries.md`
  touches §6.2's derived list only, so §6.3 is main's text again.
- **Ran:** `round(x * 1e6)` (the rule `geometry.whole_micrometres` already uses) gives `round(2.5e-6 * 1e6) == 2`,
  while the double 2.5e-6 is exactly 2.50000000000000020…e-6 m, which rounds to 3 µm by its exact value. With the
  parts' lower corner at 0.5 µm and a coordinate at 3.0 µm, translate-then-round gives 2 µm and round-then-translate
  gives 3 µm. `x = 0.1234565` and its next double round to 123456 and 123457 µm (ED1).
- **Read, true at 92c2a0e:** `fire_solid.md` §5.2 is headed "(6.0b)" and builds "Spec v1 … One tagged format with
  structural parts; today's unversioned form is v0, migrated"; `subcell_solids.md` §11.2 says `version` "is settled
  in S0, before 6.0b ships a different v1" (ED-E2 below). `tile_and_client.md` §2.1: "save v0 maps each body to a
  persistent `body_key`"; `checklists.md` "Step 5b": "`join` records carry `body_key`"; `src/` holds no `body_key`
  outside a comment (ED3). `sem_stimuli.md` §7.4 holds "`perceivable` defaults false; material ids and table
  constants never are" (BF3/E6 anchor right).

## Status of round 1's Executor findings (read from the tree, O25)

| Finding | Status | Why |
|---|---|---|
| E1 (6c's spec-version slot has no source) | **fixed** | O137 ruling 2: 6c's brief (Scope 3), its checklist item and the roadmap bullet carry no content-identity slot; `boundaries.md` §6.3's "Every version" no longer lists the spec format; no document left says 6c's header names it (grepped `spec format's version`, `starting digest`, `restored state's digest`). |
| E2 (v1 step unnamed; "`version` is hashed" false at v0) | **open** | The false claim is gone (§6 item 1: N is 0, the unversioned form, until v1). But the step the fold names is wrong: §6 item 1 says "until v1 (S1)", and `fire_solid.md` §5.2 puts spec v1's format in 6.0b, a Phase 1 step after 5b, well before S1 on the Phase 2 line (`subcell_solids.md` line 17). The checklist names "the step that builds spec v1's `Format`" without a step. See the failure scenario under ED-E2. |
| E3 (hashed document's shape undefined) | **open, narrowed** | Folded: names left out, the `v<N>:` prefix, whole µm, the lower-corner frame, a scene region as its one primitive. Still unstated, each a point where two builders get two ids for one object: the rounding rule's arithmetic and its order against the translation (ED1); the order of parts (authored order, or sorted); a cylinder's "lower corner" (its bounding box is the natural reading, not written); and the v0 document's wrapping (`{"primitives": [...]}`, with `kind` as the tag, is implied by "every key the spec reader accepts", which I accept as stated). |
| E4 (re-derive vs recompute-and-refuse) | **fixed** | §6 item 1: "Ids are computed, never stored by a world file"; step 9's checklist: the save holds rows, references and records, "never a `SpecId`". A spec bump migrates the rows and recomputes. One residue is ED4 (parents). |
| E5 (no writer; `judge` names nothing) | **fixed** | §6 item 4 names the writer (Topology, in the naming batch, rolling back with it), the declared writers (Topology, construction, the loader, all three already writers the registry knows per `writers.py`), checkpoint, save and digest membership under a new scheme name. How the spec reaches Topology (`NameRegion` carries none today) is mechanism for the content store step, which its checklist's rollback test covers. |
| E6 (leak scan vacuous; wrong section) | **fixed** | The scan moved to the content store step, the step that creates the fields, with "planting one turns it red"; §6 item 6 cites §7.4. |
| E7 (restored-segment digest pre-empted 6c's ruling) | **fixed** | The restored-state digest is out of 6c's scope and of §6.3; 6c's brief leaves the segment to the owner's ruling. The replacement text has its own gap: ED2. |
| E8 (step 7 won't find its work) | **fixed** | O137 ruling 3 makes the store its own core step; `checklists.md` "Step 7" now opens with a pointer to "Content identity", and step 7's item there is the wire half only. The content store step has no roadmap row yet; the Phase 1 bullet says the third planning session schedules it, which is O137's ruling. |
| E9 (key-coupling test top-level only, can't fail) | **fixed** | §6 item 3 and the checklist now cover every level, a shared primitive key included, and the test reads as a planted key in a part schema that must move the id; that test fails if the projection is hand-listed. |
| E10 (two origins, imagined only) | **fixed** | Ruling 5's lower-corner frame makes identical scene objects at two places share an id too, and the checklist says so. |
| E11 (rig condition dropped) | **fixed** | §6.3 is main's text, the rig line included (diff against 27a36da above). |

## New findings (text the fold added)

### ED1. SHOULD-FIX: the micrometre rule can be built two ways that give two ids, and "float noise never changes an id" is false

`ip_and_licensing.md::§6 item 1`, `checklists.md::Content identity (the content store step, SpecId)`

"Lengths and positions are whole micrometres (nearest, ties to even), translated so the parts' joint lower corner is
the origin, so placement, float noise and the split between `origin_m` and the parts never change an id." Three
things are open, and I ran each (Checks run):

1. **Which value is rounded.** The code's one micrometre rule, `geometry.whole_micrometres`, rounds the float product
   `length_m * UM_PER_M`. "Ties to even" on the exact value of the double is a different rule: 2.5e-6 m gives 2 µm
   by the product and 3 µm by the exact value. §6 doesn't cite the existing rule, so it is a second statement of it
   that already differs from it at ties.
2. **Rounding before or after translating.** Corner at 0.5 µm, coordinate at 3.0 µm: translate-then-round gives
   2 µm, round-then-translate 3 µm.
3. **"Never."** Any rounding to a grid has boundaries: 0.1234565 m and its next double round to 123456 and 123457
   µm, so a 1-ulp change does change an id there, and so can moving the split between `origin_m` and the parts (the
   relative coordinates differ in their last bits). The checklist's "a 1-ulp change … keep[s] one id" is a test
   that passes or fails depending on the input chosen. It isn't a test that can't fail, but it asserts a property
   the contract can't promise.

Failure scenario: the content store step rounds the exact value after translating; the IP gate (Phase 6) or the
harness's scorer (`generation_harness.md` §8, which A4 will make a link) reuses `whole_micrometres`'s product
arithmetic before translating. One object gets two ids, so §4's re-upload-by-hash check misses it, and a save
written by one build and loaded by another recomputes different `welcome` ids for the same rows. On one machine a
single implementation is deterministic, so this isn't a replay break; it is an id contract that names no single
function. Proposed fix (unverified): name the arithmetic and the order in item 1 (or name one function, as
`geometry.whole_micrometres` is named for lengths), and say ids are stable except within half a micrometre's
rounding boundary, replacing "never". The checklist's 1-ulp test then picks an input away from a boundary and says
so.

### ED-E2. SHOULD-FIX: spec v1 is 6.0b's, not S1's, so the header bump and the `v1:` switch are scheduled to the wrong step

`ip_and_licensing.md::§6 item 1` ("until v1 (S1)"), `checklists.md::Content identity ("The step that builds spec v1's Format")`, O137 ruling 2

This is E2's fold, recorded here because the error is in new text. `fire_solid.md` §5.2 (headed 6.0b) ships "Spec
v1", the one tagged format with structural parts, with v0 migrated; `subcell_solids.md` §11.2 says `version` is
settled "before 6.0b ships a different v1". 6.0b's trigger is 5b merged (roadmap row 6); S1 follows 6.0b on the
Phase 2 line.

Failure scenario: the third planning session briefs 6.0b from `fire_solid.md` §5.2 and its own checklist; neither
mentions the log header. 6.0b declares the spec `Format` at v1, and 6.0b's imagined specs are logged in `imagine`
records under an `intent_log` v0 header that still reads no spec version. The checklist item that adds the version
and the `intent_log` bump is filed under a step nobody builds until Phase 2, so a Phase 1 log that mixes v0-era and
v1-era specs is read under one assumption, which is E1's failure through another door. Meanwhile any `SpecId` the
content store step already ships stays `v0:` while the reader accepts v1. The fix is a name: 6.0b, or "whichever
step first declares the spec `Format`", in §6 item 1, O137's record text and the checklist heading.

Related, NIT: 6.0b's v1 brings fuel entries (`recipe`, `kind: rod` with an axis, `slab`, variants) into the hashed
content. Item 1 says "lengths and positions" are rounded and translated; a rod's axis is a direction, neither one.
Whoever builds v1 has to classify each numeric key. Trigger: 6.0b's brief.

### ED2. SHOULD-FIX: the restore half of item 4 rests on an identifier 6c may rule out

`ip_and_licensing.md::§6 item 4` ("at a restore it is checkpoint state, covered by whatever identifies that
state"), `6c_intent_log.md::Scope 3`, `checklists.md::Content identity (6c)`

6c's brief still asks the owner whether "the log's root id and segment" is carried, reserved or left for a bump. If
the ruling reserves it (a named slot with no value) or leaves it out, nothing identifies a restored state. Then the
6c checklist test "a planted change to any checkpoint member changes whatever the header uses to identify a restored
state" has nothing to plant against, and item 4's restore clause covers the store with nothing. That is round 1's
T1/D2 failure (derived identity fails at a restore) back, conditional on a ruling not yet made. The brief's "so the
store joins it later unchanged" also holds only if the identifier is a digest over the whole checkpoint (the tick
digest of the restored state, say), not over a fixed member list. Neither condition is written down.

Failure scenario: the owner rules segments reserved until step 9. 6c ships with no restore identity and marks its
checklist item not applicable. The content store step adds the store to `Checkpoint`. Step 9 restores a save into a
new segment, and replaying that segment's log from a different save with a different store passes the header check,
because nothing in it names the starting state. Proposed fix (unverified): item 4 says which it is. Either a
restored segment names its starting state's tick digest (a contract, so 6c must carry it), or the clause names step
9 as the step that first restores and owes that identity. Trigger if not folded: 6c's owner ruling on the segment.

### ED3. SHOULD-FIX: "the acting body's `body_key`, resolved at apply" has no source before 5b, and no value for a bodiless actor

`ip_and_licensing.md::§6 item 2`, `checklists.md::Content identity (the content store step, Provenance; Step 9)`

`body_key` exists in the documents as save v0's mapping (tile §2.1, step 9) and on 5b's `join` records. The core holds
no body or `body_key` today, and 6b's `imagine` is issued by bare `actor_id`s in tests. The content store step is
ordered only "before step 7", and 5b's code and this step both wait on 6c, so nothing orders the content store step
after 5b. Item 2 also gives "none" only for authored placements, so an imagined placement by an actor with no body
(a test actor today, a host or guest session later) has no defined creator, and step 9's reader refuses a record
whose `body_key` doesn't resolve to a body in the save.

Failure scenario: the planning session runs the content store step beside 5b. Its builder has no `body_key` to resolve
and stores the `actor_id`, which ruling 4 forbids, or `None`. Step 9 then refuses every save holding an imagined
object from a bodiless actor, or loads ones whose creator silently isn't a body. Proposed fix (unverified): order the
content store step after 5b in the contract (or say it builds the actor-to-`body_key` map it reads), and say what an
imagined placement records when the actor has no body (refused at stage 2, or a named value).

### ED4. NIT: "never stored by a world file" and saved parent spec ids

`ip_and_licensing.md::§6 items 1 and 2`, `checklists.md::Content identity (Step 9)`

Item 1 says no world file stores a `SpecId`; item 2's record has "parent spec ids", and step 9's reader checks
"parent counts". Empty in v0, so nothing breaks now. The first producer of a parent has to store either an id, which
item 1 forbids, or a row reference, which item 2 doesn't say. Trigger: the first intent that derives one spec from
another.

## Summary

Round 1: E1, E4, E5, E6, E7, E8, E9, E10 and E11 **fixed**; E2 **open** (the v1 step it now names is wrong, ED-E2); E3
**open, narrowed** (ED1, part order, a cylinder's corner). New: 0 BLOCKER; 4 SHOULD-FIX (ED1, ED-E2, ED2, ED3); 1 NIT
(ED4, plus ED-E2's axis NIT). None changes 6c's header: every one lands at the content store step, 6.0b or step 9,
so under the stop rule they can move to those steps' checklists as deferrals with those triggers, with the owner's
acceptance, unless the author folds the one-line fixes (ED-E2's step name, ED1's arithmetic). The ED1 numbers were run
with `.venv`; no proposed fix above was verified by building it.
