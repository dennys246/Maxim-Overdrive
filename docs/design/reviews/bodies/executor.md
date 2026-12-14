# Step 5b design review, round 1: Executor

**Lens:** Executor: are the design's claims about the tree, documents and numbers true? **Read:** the draft as tree
`e87537639327b9aa76667bcf4e1d69b44b520fe1` (equal to the worktree's index: `git write-tree` returns it) against
main `91120b1`; `src/` at `91120b1` (the worktree's `src`, `tests`, `data` equal it: `git diff --quiet 91120b1 HEAD --
src tests data`); O171 read with `git show phase3/affordance-lifecycle:…` (branch head `91ef7b5`). **Ran:**
`scripts/lint_standards.py` on the worktree: `PASS (0 finding(s))`.

**Counts:** 0 BLOCKER, 10 SHOULD-FIX, 9 NIT.

A correction to the brief I was given: O171's branch is not local only. `origin/phase3/affordance-lifecycle` is at
`91ef7b5` (`git ls-remote`), and `gh pr view 133` reports it OPEN, draft, at that head. So the design's "recorded on
PR #133, not yet merged" is accurate.

## SHOULD-FIX

**E1. `regulate`'s refusal names a code that doesn't exist.** `bodies.md::§6.1` says `regulate` "is refused
`malformed` until a body declares agent regulation", and `checklists.md` "Step 5b" repeats it. `malformed` is not a
`RefusalCode` (`src/simcore/core/refusals.py`, lines 24–84; `grep -rn malformed src/` finds only imagination's helper
and comments). It is a *receipt kind* (`sem_stimuli.md` §6.2, `receipt.kinds: malformed limit accepted`), and a receipt
kind is decided by stage 1 alone, while "a body declares agent regulation" is body state. §6.3's list of appended
codes doesn't add one either. *Failure:* a player's `regulate` reaches `intent_result`, which carries a refusal code
(tile §3.3), and 5b's code session has no code to send; it invents one or reuses a wrong one (`unknown_kind`), and
the generated refusal table and the gate rows disagree with the design. *Fix (unverified):* name the refusal code and
its stage, and keep `malformed` for the NPC's receipt.

**E2. §6.3's producer list omits three reserved codes 5b first produces.** `bodies.md::§6.3` says 5b "becomes the
producer of tile §3.4's `coalesced` and of the reserved `no_body`, `no_path` and `unreachable`". But §5.2's `grab`
and `drop` refuse with `out_of_reach`, `ambiguous_point` and `not_on_surface`, which `refusals.py::CLASSES` classes as
`producer="step 6 (fire)"` (lines 51–53 of the map), and the module docstring says "a test holds the class to the
tree: a built code has a producer in `src/`, a planned one none". *Failure:* 5b's code produces those three codes
while their class still says step 6; the class test goes red, or the build edits the producer strings with no
design line saying so, and `generated/refusals.md` names step 6 as their first producer when 5b is. (`no_igniter` and
`over_item_max` too, if 5b's `kindle` ships as tile §3.2 says.) *Fix (unverified):* list every code 5b first
produces.

**E3. A `kindle` with nothing held now refuses differently from tile §6.2's exit script, which isn't edited.**
`bodies.md::§5.3` puts "nothing held (`empty_handed`)" before "doesn't offer the act (`act_not_offered`; `kindle`
keeps … `no_igniter` for this)". `tile_and_client.md` §6.2 (line 380, unedited) asserts the stage-2 variant "with no
item (`no_igniter`)". *Failure:* step 8's exit script, written from tile §6.2, expects `no_igniter` for an empty hand;
5b's applier returns `empty_handed`; the exit variant goes red, or someone changes the applier back to satisfy the
script and §5.3's order is broken. Two owner sections now state different contracts for the same input.
*Fix (unverified):* edit tile §6.2's variant in place, or state which code an empty-handed `kindle` gets.

**E4. Need laws write `body_points` fields, but no writer allowlist names them, and §13 lists no edit to make it.**
`bodies.md::§2` says `Bodies` (every per-body field of `body_points`, "need stores" included) "changes through the
store's writer allowlist (`sem_stimuli.md` §7.1)". That allowlist is "load, motion, the applier, `tissue.py`,
`irradiance.py`, `contact.py`" (sem §7.1, unedited), and its stated home is `boundaries.md` §6.4's table, which holds
no store writer at all (§6.4: construction, the applier's strike/ignite/douse/imagine, Topology, the laws). §8.2
gives every need law "writes (its own stores …)". §13's list of revisions names `boundaries.md` §6.2 and §6.3 only.
*Failure:* 5b's ownership scan, built from the allowlist as written, fails on the first need law's write, or the
build widens the allowlist with no design line; either way the design's claim that need stores change through the
allowlist is false as the documents stand. The same gap applies to `Items`' writers (`join`, `leave`, construction).
*Fix (unverified):* add the need laws (and the item writers) to the allowlist's owner, and list that edit in §13.

**E5. "The body instance … its content is digested in the header, `boundaries.md` §6.3" isn't what §6.3 says.**
`bodies.md::§6.2`. §6.3 digests "the body archetypes, items, spawns and the navigation constants" and says "Bodies
and bindings ride `join` records"; body *instances* have no header digest. §13 lists §6.3 edits only for "the need
files and item types". *Failure:* the `join` record carries the instance's name only (§6.2's payload); with no header
digest, a replay against an edited instance file (a skin colour, an initial store from a cradle) runs silently on the
new content and diverges at the join, which is exactly what the header's content refusal exists to stop.
*Fix (unverified):* add the instance digest to §13's §6.3 edit, or carry the instance's content in `join`.

**E6. Gaze has three incompatible representations.** `bodies.md::§3.3` calls gaze "a unit vector in world axes",
says stage 1 "canonicalises it as tile §2.3 does `dir`, in three components", and says it is "otherwise equal to
`facing`". Tile §2.3's canonical `dir` is max-norm (d'_i = sign·((2000|d_i| + m) // 2m), m = max|d|, so (1, 1) becomes
(1000, 1000)), not a unit vector; `facing` is "unit vector × 1000" (tile §2.2), a Euclidean norm. *Failure:* a body
walking diagonally has `facing` (707, 707) and so default gaze (707, 707, 0); an agent sending that gaze gets
(1000, 1000, 0) after canonicalisation; the `gaze` column flips between two encodings of one direction, the digest
and the client's drawn gaze change with no change in state, and "equal to `facing`" is false byte-wise. The
checklist's surviving plant "a NaN gaze is a `malformed` receipt" is also unreachable under an integer canonical
form (a NaN is `not_int` first). *Fix (unverified):* state one encoding.

**E7. `douse`'s record format changes, and the design doesn't say so.** `bodies.md::§5.3` makes `douse` an
extinguisher's act and says "an act aimed at the world carries its point, `point_mm`, and stage 2 derives the
target as `kindle` does". Today `douse` takes no parameters and logs a region `target`
(`intents.py::_PARAMS["douse"] = ()`, `_ALLOWED_PARAMS["extinguish"] = frozenset()`; `Extinguish` has no fields).
*Failure:* 5b's code session reads §5.3 as a behaviour note, keeps v0's region-targeted `douse` record, and the first
client caller of `douse` (step 8) has to name a region, which tile §3.3 forbids ("No client message names a region or
actor"); or the record changes with no stated payload, ceiling or gate row. *Fix (unverified):* state `douse`'s v1
params and `target: null`, as tile §3.2 does for `kindle`.

**E8. K1 is told it reads a body-modulator rule from 5b that is K1's own edit.** `bodies.md::§9` lists "the body
modulator's refusal of undeclared kinds (tile §3.2, DC-S7)" among what K1 reads from 5b. Tile §3.2 (DC-S7) says only
that an NPC's `kindle` comes through its body modulator; the refusal of undeclared kinds is a revision
`kinematics.md` §10 assigns to *K1's* branch ("§3.2 (DC-S7): the body modulator refuses undeclared kinds";
"`boundaries.md` … §7.2: the adapter refuses undeclared kinds"). §1 of this design builds no body modulator (NPCs are
`phase1/agents`). *Failure:* K1's session looks for the rule in 5b, finds nothing, and either builds it believing it a
5b gap or skips its own §10 edit believing 5b made it. *Fix (unverified):* drop it from §9, or say which step builds
it.

**E9. Tile §2.2 now says `energy` and `dose` are needs in the needs table, which 5b doesn't build.**
`tile_and_client.md` §2.2 (edited): "Body temperature, `energy` and `dose` (DC-N2) are needs, in `bodies.md` §7.1's
needs table." `bodies.md::§8.4`: "No game need beyond warmth." DC-N2's zero columns are removed and land nowhere.
*Failure:* a reader of the owner section (step 7's wire, the client) expects `energy` and `dose` rows; none exist,
and nothing records that they are dropped until a need for each is designed. Calling `dose` (a toxicology quantity)
a need is also a reclassification no ruling cites. *Fix (unverified):* state that they are absent until their needs
exist.

**E10. The design depends on PR #133 and conflicts with it, and says neither.** It cites O171, OD-C19 L2 and OD-I14
(none on main: `grep -c` in `docs/roadmap.md` gives 0 for OD-C19 and OD-I14) and "the lesson on holding, on PR #133"
(lesson 71 there). Main's brief still reads, at input 2, "Ask the owner … before writing it in"; #133 rewrites that
input to the O171 ruling. Both branches edit `docs/roadmap.md`'s 5b row (`git diff 91120b1...phase3/affordance-lifecycle
-- docs/roadmap.md` shows #133's edit to the same line), so they conflict. *Failure:* merged first, this branch puts
on main a design citing a decision and roadmap items that don't exist there, answering a brief that says the opposite;
the second merge conflicts on the 5b row. *Fix (unverified):* state the merge order (after #133) in the status line or
the hand-off.

## NIT

**N1. `bodies.md::§6.1`: "Over 5a's v0, v1 adds the bounded pilot, the two held-thing acts and three body kinds."**
Code v0 is `ignite`, `strike`, `douse`, `imagine` (`intents.py::KIND_RANK`; `intent_log.py::VOCABULARY`'s comment), so
v1 also adds `move` and `move_to`. Ranks for them exist in `boundaries.md` §6.2 ("moves 20"), so nothing breaks, but
the delta is stated wrong (as `sim_core.md` §14 and tile §3.2 already did).

**N2. `bodies.md::§7.3`: "Tile §2.2 and TP11 name `i32` for the pilots table only."** Tile §2.2's actor table has
`pos_mm` 3 × i32 (and had `body_temp_mk` i32). The conclusion stands: the shipped dtypes are `u8 u16 u32 f16 f32`
(`catalogue.py::DTYPES`), so `i16` and `i32` are both new.

**N3. `sem_stimuli.md::§3.1`: a sentence deleted that no input changes.** "So `core_temperature` moves: it rises
beside a fire and falls in the cold until shivering saturates." is cut; `bodies.md` doesn't restate or replace it.
The brief allows sem §3.1 edits "only where an input changes them". Likely a word-budget cut (sem: 5,898 → 5,896
words; tile 5,235 → 5,220; fire_model 5,427 → 5,426, so no owner document grew).

**N4. `sem_stimuli.md::§4.5`** keeps "An inert or failed agent breathes on a default schedule, so a crashed NPC is
still poisoned" after breathing leaves the intent list. Consistent with `bodies.md` §8.3's future air law, but the
section now states a mechanism with no carrier.

**N5. `bodies.md::§13`** omits `sim_core.md` §2's composition table, whose "Body state | reserved | … | 5b" row
becomes stale when `Bodies`, `Items` and `NeedRegistry` land.

**N6. `bodies.md::§7.1`, §5.2: the 0 sentinels.** `held` is 0 for none and `holder` 0 when resting, but neither
`item_id`'s nor `actor_id`'s first value is stated, and `LogRecord` accepts `actor_id` 0 (`intents.py`,
`_bounded(…, _U32)` with minimum 0).

**N7. `bodies.md::§5.1`:** "The order is the one the client binds to M1, M2 and shift+M1 (O171 R3)". R3 says the
three buttons "do the held thing's acts"; it rules no order-to-button mapping. A reading, attributed as a ruling.

**N8. `bodies.md::§11`:** validation lists tile §2.1's convection constant, which `sem_stimuli.md` §3.1 supersedes
by name.

**N9. `bodies.md::§2`:** "(§13 lists the `body-layers` edit)"; §13 lists sem §7.3 as edited, not the contract by
name. The edit itself is there (`tissue | irradiance | needs`, `store | items`), and sem §7.3 now honestly says the toy
(**D**) ran on v5's orders, not these.

## Checked and true

- **Byte counts:** actor row 4+1+12+4+(6+1)+(1+1)+2+(4+2) = 38 B, so tile's unchanged "38 B per actor" still holds;
  items 4+1+12+4+4 = 25 B; needs 4+2+4 = 10 B; pilots 30 B.
- **Word counts:** `bodies.md` 4,258 (≤ 6,000); no existing design document grew (N3).
- **Nutrients' time:** a week is 6,048,000 ticks at `tick_us` 100,000 (`config.py`); × 1 ms (slice 3 §3.6,
  "measured on slice 1's simulation") = 6,048 s ≈ 101 min, as stated.
- **Refusal codes:** `no_body`, `no_path`, `unreachable` reserved for 5b and `coalesced` for 5b's moves
  (`refusals.py`); `space_taken`, `out_of_range` (stage 2 included) built; `hands_full`, `no_item`, `empty_handed`,
  `act_not_offered`, `item_spent` absent, so appending is right.
- **Vocabulary and log:** `KIND_RANK` closed (`intents.py` line 164); the header carries `vocabulary` and the
  reader refuses another (`intent_log.py` line 167), so v0's golden is refused by version;
  `tests/fixtures/replay/v0/alley.log` exists; `INTENT_LOG` is v0; join/leave are not yet log kinds; `join` ranks 0
  (`boundaries.md` §6.2); K1's `shift` is v2 (`kinematics.md` §3.4); the pilots member is §9's sixth.
- **Wire:** `tick` is "JSON with integer columns only" and "Tables have typed columns" (`client_rendering.md` §4.1),
  so Q4's contradiction is real; `welcome` already has 1-based archetype and item lists; `path_mm` on `path_version`.
- **Documents cited:** tile §1.3 (spawn clearance at `join`, `holding` in the spawn, and in `scene.py`), §2.1
  (`content/bodies/`, reach from the axis segment, constants *from memory*), §3.2 (`content/items/torch.yaml`);
  sem §3.1 (three effector commands, 80 W basal), §4.1 (steps 1–3), §6.2 (receipts stage-1-only), §7.2 (`STIMULI`),
  §7.4 (completeness, "no central switch"); `boundaries.md` §6.1 rule 3; `subcell_solids.md` §2.1 (the µm
  quantum); `torch_pilot.md` §9.4 (`douse` applied and fruitless until 6.2); `fire_model.md` §5.4; `kinematics.md`
  §3.2, §3.3 (quote exact), §7.1, §7.2; `body_standard_note.md` R2 and R3 (stand, walk, crouch, reach, fallen);
  roadmap row 3b; TP11; OD-C11 holds the Maxim-bodies evidence cut from tile §3.1.
- **Decisions and lessons:** O91–O96, O137 (creator is the `body_key`), O143–O146, O152 (golden on CI's Linux),
  O153, O159, O162 ("until sight exists, NPCs perceive no appearance"), O163, O115, O118 all exist and say what
  they're cited for; lessons 46 and 62 exist and match.
- **O171:** R1 (one held thing, grab and drop as body acts, the bar and the sense key declined, §5.4 edited in
  place), R2 (no record of known acts; "refuses no act as unknown" marked the author's reading), R3 (direct control;
  the act's point and NPC `move_to` marked the author's reading; client §3 changes at step 8) are all cited
  accurately; `fire_model.md` §5.4's edit matches its `wordings` line. OD-C19's L2 is "one writer of 'held', the
  host's" on #133.
- **`acquirable`:** a Maxim `metadata` key (`maxim/embodiment/tool_bridge.py:986`, pymaxim 1.3.5); nothing under
  `src/` sets it, so "no entity the SEM bridge builds is marked `acquirable`" is true today.
