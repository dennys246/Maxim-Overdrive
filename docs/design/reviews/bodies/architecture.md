# Step 5b design review, round 1: Architecture

**Reader:** Architecture lens (`docs/code_review.md`, "The always-on lenses", "Design reviews"). **Diff:**
`git diff 91120b1 e87537639327b9aa76667bcf4e1d69b44b520fe1` (the uncommitted draft's tree). **Brief:**
`docs/plans/next_steps/5b_bodies_design.md`. O171 read read-only from `phase3/affordance-lifecycle` (91ef7b5).

**Counts:** 3 BLOCKER, 12 SHOULD-FIX, 6 NIT.

## What I checked

- **Word budgets** (B24), words before and after: `fire_model.md` 5,427 → 5,426, `sem_stimuli.md` 5,898 → 5,896,
  `tile_and_client.md` 5,235 → 5,220, `roadmap.md` 13,464 → 13,372, `checklists.md` 15,121 → 15,535 (the step's test
  list, where B32 sends mechanisms). `bodies.md` is 4,258 of 6,000. No existing design grew.
- **Lint:** `.venv/bin/python scripts/lint_standards.py` on the draft tree (`git write-tree` = e875376): PASS,
  0 findings. The `intent.kinds` marker in tile §3.2 was updated to the eleven kinds, with `bodies.md` excluded.
- **Edits outside the brief's file list:** only `fire_model.md` §5.4. O171's `owner_section` names fire_model §5.4
  and its wording asks for that edit in place, so the edit is authorised by a ruling. That ruling isn't on main
  (S13). The cut in tile §3.1 (Maxim's body evidence → "OD-C11 holds the evidence") checks out: roadmap OD-C11
  does hold the paths.
- **Byte count in tile §2.2:** I recounted the edited actor table: 4+1+12+4+6+1+1+1+2+4+2 = 38 B. "38 B" is
  still right.
- **Refusal codes** the design reuses (`space_taken`, `out_of_range`, `ambiguous_point`, `not_on_surface`,
  `out_of_reach`, `no_body`, `no_path`, `unreachable`, `coalesced`, `no_igniter`) all exist in
  `src/simcore/core/refusals.py`. `hands_full` and the other new codes don't exist yet, as §6.3 says.
- **sim_core §5.1** (inputs declare, laws resolve) against grab, drop, held acts and need laws; **sim_core §6**
  (code-primary registry, writers column) against the need stores; **D2** in
  `decisions/sem_stimuli/D2-the-registry-is-code-primary.md`; **boundaries §6.1–§6.4** against join, ranks, the
  header and the writer classification; **sem_stimuli §3.1, §4.1, §4.5, §7.1–§7.4** against §2 and §8.

## BLOCKERs

### A-B1. The need interface fails its own test: warmth and air don't fit it, and adding one edits shared lists

`bodies.md::§8.2`, `§8.3`, `§2`; `sem_stimuli.md::§3.1`, `§7.1`

**Defect.** Input 6 asks for a body where a need is added "as a new need, never an edit to another", with the body
law, the wire, the log and the SEM bindings iterating the registry and naming no need. §8.2's interface has stores,
a law, modulator inputs, rows, cues and couplings. It has **no slot for a need's effectors or intake acts**, and
§8.2's law reads list ("its own stores, perceivable cell fields …, effector fields") has **no read of another body
law's fields**. Both cases already exist:

- **Warmth, the one need 5b builds,** doesn't fit. Its effector commands are an intent kind in the closed action
  vocabulary (`regulate`, tile §3.2; ceilings in `actions.yaml`, §6.4; a `kind_rank` in boundaries §6.2; a
  gate-registry row). Its plant is coupled to tissue: skin blood flow is "the skin–core conductance"
  (sem_stimuli §3.1), so `tissue.py`'s column operator reads the core node's temperature, and the warmth law reads
  skin temperatures written by `tissue.py`. Neither read is in §8.2's list. Warmth's store names (`core_temperature`
  and the three effector names) therefore have to appear in `intents.py`, the applier and `tissue.py`, outside "its
  file, its module and tests". §8.2's lint either fails on the shipped warmth or needs an exemption list, and that
  list is the central switch it forbids.
- **Air** is judged to "fit, given gas fields and `breathe`". `breathe` is a new kind in the vocabulary owned by
  tile §3.2. It bumps the vocabulary to v2, which refuses every v1 log by version (§6.1). It needs a `kind_rank`, a
  gate row and an `actions.yaml` ceiling. That is an edit to the log and to shared lists, which is exactly what the
  input rules out. The same holds for water (`drink`) and nutrients (`eat`).
- **The store's writer allowlist** (sem_stimuli §7.1: "load, motion, the applier, `tissue.py`, `irradiance.py`,
  `contact.py`", held by an ownership scan) doesn't include need laws. The design neither adds them nor lists the
  edit in §13. If the allowlist names modules, every new need's law module edits it.
- **Ordering:** §2 runs need laws "after contact and tissue". Warmth's core is co-stepped with tissue today
  (sem_stimuli §3.1, its perfusion exchange). Moving the core into a later law with no declared exchange field
  between them, as sim_core §5.1 requires for law coupling, is a change to the plant that no contract states.

**Failure scenario.** The slice 3 re-check (O144) adds `water` as a new need with a `drink` act. It has to edit tile
§3.2's vocabulary (v1 → v2, so every v1 log and golden is refused), boundaries §6.2's ranks, `actions.yaml`, the gate
registry and the store's writer allowlist. That breaks O145's condition ("added later … without changing the
others"), which the owner extended to 5b. §8.3 told the owner it "fits". On the shipped path, 5b's code session
can't satisfy §8.2's literal-name lint and sem_stimuli §3.1's warmth at the same time.

**Proposed direction (unverified).** State in §8.2 which shared registrations a need necessarily touches (its
effector or intake kinds, their ranks and ceilings, its law's place in the writer allowlist), as §8.2 already does
for couplings. Alternatively, give effectors a registry-driven form, for example one `need_effector` kind whose
payload is keyed by registered need and effector name. Then put warmth's tissue coupling in the interface as a
declared exchange field. Whichever is chosen, §8.3's "it fits" verdicts must be re-derived against it.

### A-B2. Data-registered need stores silently reverse the owner's code-primary field registry (D2)

`bodies.md::§8.1`, `§8.2`, `§8.4`, `§12`; `sim_core.md::§6`

**Defect.** sim_core §6: the field registry is "**Code-primary** (`sem_stimuli.md` D2; owner, 2026-11-21): one tuple
of `FieldSpec` values in `simcore/core/fields.py`". Its writers column is "the writers' one owner", and
`docs/generated/fields.md` is compared byte for byte. bodies.md defines need stores in `data/needs/<name>.yaml`,
"registered by name", and makes them fields: "stores are `body_points` fields, digested in registry order" (§8.2).
§8.4's test registers "a test-only need … from data" that reaches the tick digest. So data now defines fields, their
units and bounds, and (through `law:` and couplings) their writers. The design neither names D2 nor asks the owner
to amend it.

**Failure scenario.** The test-only need is loaded from a fixture. Two things can happen, and both break the
registry's contract:
- The need's store is a registered field. Then `fields.md` (generated from the code tuple) depends on which data
  files a run loaded. The byte comparison either omits the fixture store, so the registry is incomplete and the
  writers column is not the one owner, or changes under tests.
- The store isn't a registered field. Then the claims in §8.2 and §12 that it is digested, saved and read through
  the `FieldReader` "as fields" have no mechanism.

A coupling file that writes another need's modulator input adds a writer to a field whose writers sim_core §6 says
are declared in code.

**Proposed direction (unverified).** Either the stores are rows of one code-declared keyed `body_points` field whose
row set comes from data, with its writers declared once as "need laws by registered name", or this is a reversal of
D2 that goes to the owner as an open question in §14. In both cases sim_core §6 says it in place.

### A-B3. Contracts stated in bodies.md while their owner sections are left stale until the code branch

`bodies.md::§13`, `§2`, `§6.2`, `§7.3`, `§8.2`, `§12`

**Defect.** CLAUDE.md, "One owner per contract": "When a change touches a contract stated in two places, move it to
one owner in the same branch." §13 lists owner edits "made in 5b's code branch, outside this design's files". Until
then, bodies.md is a second, newer statement of each contract:
- **sem_stimuli §4.1**, the tick: step 3 is still "contact and tissue substeps". bodies §2 adds need laws to it.
- **sem_stimuli §11.1**, the 5b row, still lists breath. §6.1 and the §4.5 edit removed it.
- **boundaries §6.3**, the header: need files and item types. bodies §8.2 states the header entry's shape.
- **sim_core §9**: new digest members and a new scheme (bodies §12). **sim_core §14**: `intent log` v1 and
  vocabulary v1. §14 still says "5b's v1 adds `kindle`", which is now false by six kinds.
- **client_rendering §4.1**: protocol v1's dtypes and the tables (bodies §7.3 even records a contradiction with it,
  Q4).
- **tile §1.3**: the scene format bump for item placements (bodies §5.1, §13).

Two more are missing from §13 entirely: the store's writer allowlist (sem_stimuli §7.1 / boundaries §6.4, see A-B1)
and boundaries §6.4's writer classification for grab, drop and held acts.

The brief's file list doesn't name these sections. That is a reason to ask the owner to widen it (or put them under
§14). It is not a reason to state the contract here and edit the owner later. A code branch that edits owner
sections bypasses this design review for those edits.

**Failure scenario.** The third planning session briefs 5b's code from sem_stimuli §4.1 and sim_core §14 as the
owners say. The coder implements step 3 as contact and tissue, then adds need laws "somewhere" from bodies §2. The
coder's reader also refuses logs whose vocabulary isn't `ignite`, `strike`, `douse` plus `kindle`. Nothing checks
§13's list: the contracts lint sees only code spans over a threshold, and none of these restatements crosses one.

## SHOULD-FIX

### A-S1. Posture heights and steps are patched onto tile §2.3 rather than edited in place; an invariant is lost

`tile_and_client.md::§2.3`, `§2.1`; `bodies.md::§3.2`

tile §2.3 gains "Steps and heights are the posture's …; the numbers here are standing's". The blocked predicate
still hard-codes `[feet + 0.05 m, feet + 1.8 m]`, the step formula hard-codes 140, and tile §2.1's archetype table
still gives the archetype one cylinder height. So who owns the height (the archetype or the posture) is split
across two documents. The predicate's stated safety invariant, "140 mm < the radius", isn't carried to postures:
bodies §3.2 lets data declare any step. **Scenario:** an archetype declares a posture step of 300 mm with radius
250 mm. Sliding then tunnels a 0.2 m wall in one tick, and no loader rule refuses it.

### A-S2. `actions.yaml` v1's contents are stated in two places

`bodies.md::§6.4`; `tile_and_client.md::§3.2` (the `actions.yaml` v1 bullet)

tile §3.2 states v1's contents (the sphere-era `kindle` ceiling, `ignite` dropped) and wasn't edited. bodies §6.4
adds `regulate` and gaze ceilings to the same version. **Scenario:** 6.1b edits tile §3.2's bullet for
`torch_pilot.md` §6's keys and bumps the version, and bodies §6.4's keys are left out of the new version's
statement.

### A-S3. One fact, who holds what, is stored twice in two stores

`bodies.md::§5.2`, `§7.1`; `tile_and_client.md::§2.2`

The actor table's `held` (in `Bodies`) and the item table's `holder` (in `Items`) both encode the hold. No invariant
ties them, and no single field is named the truth. **Scenario:** `leave` removes the actor row and drops the item.
If the item's `holder` isn't cleared on the same path (or a checkpoint restore rebuilds only one table), the frame
shows an item held by a departed actor. Both digest members still hash consistently, so replay passes.
**Proposed direction (unverified):** one is stored and the other is derived at publication.

### A-S4. The item table sits in the body package, behind `body-protected`

`bodies.md::§2`; `sem_stimuli.md::§7.1`, `§7.3`

Resting items are world objects that "become objects" later (`kinematics.md` §7.2). Here they live in
`core/body/items.py`, and only layer 6, `stimuli` and `adapters` may import `simcore.core.body`. **Scenario:** K1
"states what it does with items in its swept box" (§9). The kinematics law can't import the item table without
editing `body-protected`, and fire 6.2 can't read a resting torch either. The item table is a world concern placed
under the body's protection.

### A-S5. A dropped item's rest height is an outcome the applier decides once and no law owns

`bodies.md::§5.2` (`drop`); `sim_core.md::§5.1`

sim_core §5.1: the applier "turns each record into inputs … and writes no outcome". `drop` has the applier compute
where gravity puts the item ("lowered to the top of the first solid truth cell below it"), and nothing re-resolves
it afterwards. **Scenario:** a crate's fuel bed burns out or `imagine` destroys the slab under a dropped
extinguisher, and the item hovers indefinitely. K1's sliding door leaves it in mid-air too. The ANALOG gap in §5.1
covers conduction and burning, not support.

### A-S6. No owner for which kinds are held-thing acts, or for `douse`'s new parameters

`bodies.md::§5.3`; `tile_and_client.md::§3.1`, `§3.2`

`douse` today takes no parameters (`intents.py`, `"douse": ()`) and needs no body. §5.3 makes it a held act with
`point_mm` and a consumable, refused `empty_handed` with nothing held. `strike` is "unchanged". No section states
each kind's class (body act, held act, unconditional), and none states `douse` v1's parameters. tile §3.1's
"Authority" bullet still lists only `move`, `move_to`, `kindle`. **Scenario:** the SEM bridge's builder and 5a's
`douse` tests call `douse` with no body. Whether v1 refuses them `no_body`, `empty_handed`, or applies them is
undefined.

### A-S7. Need laws run in alphabetical order, with no order-insensitivity bar

`bodies.md::§2`, `§8.2`

Need laws run "in registry order", sorted by name, and couplings write modulator inputs that other laws read.
**Scenario:** adding a need named `air` moves it ahead of `energy`. A coupling's write then lands before rather than
after its reader in the same tick, which changes an existing need's results. The new need has edited another in
effect, and only because of its name. sim_core §11 bar 3 (tuple forward and reversed) has no counterpart here.

### A-S8. "Fails loudly, never clamps" on store bounds turns depletion into a dead world

`bodies.md::§8.2` (stores, the `linear` law)

The `linear` law is "a constant rate per store", with no floor, and a store outside its physical bounds "fails
loudly". **Scenario:** a linear energy store drains across a fast-forwarded rest (O146). At the tick it crosses 0,
`Simulation.step` raises and rolls back, every later tick raises the same way, and the session can't advance. An
empty store is game state, a starving body, and the design treats it as an invariant violation. The interface needs
the law to own what happens at a bound.

### A-S9. A need's `rows` list restates what each stimulus model's `reads` already declares

`bodies.md::§8.2` ("rows"), `§2` ("Layers")

§2 says a need's stimulus rows are models that read its store through the `FieldReader` (model → store). §8.2 also
has the need file list "the stimulus rows it feeds, by name" (store → model). That is two declarations of one
relation. **Scenario:** a new model reads `glycogen` but `nutrients.yaml` doesn't list it, or the file lists a row
whose `reads` don't include the store. Nothing says which one wins, and sem_stimuli §7.4's honest-reads check covers
only the model side.

### A-S10. Cues are contract with no wire slot and no consumer

`bodies.md::§8.2` ("cues"), `§7.1`

Cues are decided by the server and "sent as the cue's index", but none of §7.1's four tables and none of
`welcome`'s additions (§7.3) carries them. Their only consumer is parked slice 3 (O144). By §8.4's own reasoning
they are capability with no caller. **Scenario:** 5b builds the cue loader, which the checklist tests ("a cue with
no hysteresis margin"), and no producer or wire field exists for the result.

### A-S11. The needs table travels in the `Frame`, and the leak rule covers sessions only

`bodies.md::§7.2`; `tile_and_client.md::§4`

"Perceivers read the `Frame`", and the `Frame`'s bodies part holds every body's needs rows. §7.2 limits only what
a *session* receives. **Scenario:** in `phase1/agents`, an NPC adapter that reads the bodies part (as tile §4's
pinned-actor-table test does) can read another body's `core_temperature` or glycogen directly. That bypasses
sem_stimuli §7.4's perceivable flag, since these are table rows, not registered fields.

### A-S12. A toy-verified claim now covers import orders the toy never ran

`sem_stimuli.md::§7.3`; `checklists.md::Step 5b`

§7.3's table gains `needs` and `items` in `body-layers`. Its evidence line was reworded to "On toy packages
(**D**, rerun for v5): v5's orders keep every import …". The checklist itself says the toy was "verified … before
`needs` and `items` joined; rerun the toy with them". The **D** tag (derivation or measurement) now overstates what
was run. The edit also reworded §7.3's first sentence, a change that follows from no input and is the kind the
brief allows only "where an input changes them".

### A-S13. bodies.md and fire_model §5.4 rest on a ruling that isn't on main, and nothing enforces merge order

`bodies.md::Status`, `§5`; `fire_model.md::§5.4`

O171 exists only on the unpushed `phase3/affordance-lifecycle` branch (PR #133). `ls docs/design/decisions/*/` on
this tree finds no O171, yet `lint_standards.py` passes. **Scenario:** this branch merges first. Main's fire_model
§5.4 then cites "(O171)" for `grab` and `drop`, and bodies §5 grounds its held-thing contract on a record that
doesn't exist. Main also lacks the "lesson on holding, on PR #133". The dependency should be stated as a merge
precondition in the hand-off, or the design should wait for #133.

## NITs

- **A-N1** `bodies.md::§3.2`, `§6.1`, `§4`: "capability with no caller" is applied unevenly. It excludes `fallen` and
  `breathe`, but `regulate` (always refused in 5b), the scar list (no writer in 5b) and `posture`, `gaze`, `grab`,
  `drop` (no wire message and no NPC in 5b) ship with no shipped caller. §6.1's real reason for `breathe` ("no
  world effect") is a different and valid one; saying which test applies would stop the next reader citing the
  wrong one.
- **A-N2** `bodies.md::§5.3`: "`kindle` keeps `no_igniter` for this" is a per-kind special case inside a general
  check (one condition, two codes depending on the kind).
- **A-N3** `bodies.md::§8.2`, `§12`: "registry order" means two things: the field registry's order and
  `NeedRegistry`'s sorted names.
- **A-N4** `bodies.md::§7.1`, `§6.1`: §7.1 restates tile §2.2's column delta, and §6.1 and tile §3.2 point at each
  other for which kinds v1 adds. Below the lint's threshold, but each is a second copy.
- **A-N5** `bodies.md::§2`: the next item id is held by `Items` in the composition table and by "a counter the world
  holds" in the Identity bullet.
- **A-N6** `bodies.md::§5.1`, `§5.3`, `§6.4`: "ceiling" names both `ActionLimits`' ceiling and an item's per-act
  capability. In boundaries §6.1 rule 3 the ceiling is only the former.
- **A-N7** `sem_stimuli.md::§3.1`: the cut sentence ("So `core_temperature` moves: it rises beside a fire …") follows
  from no input. It reads as trimming to keep the word count flat.
