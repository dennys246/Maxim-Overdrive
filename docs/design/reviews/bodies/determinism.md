# Determinism and replay: round 1 on `docs/design/bodies.md`

Reader: Determinism and replay lens (`docs/code_review.md`). Diff: `91120b1..e875376` (the draft's index tree).
Checked against the code on `91120b1`: `src/simcore/core/intents.py` (`KIND_RANK`, `LogRecord`, `read_record`),
`core/tick_digest.py` (`StateDigest`, `MemberDigests`), `core/simulation.py` (`identity`, `_tick_digest`,
`_publish`), `core/fields.py` (`FIELDS`), `core/inputs.py` (`Identity`), `core/schema.py` (`read_version`),
`host/intent_log.py` (`Header.read`, `TickRule`, `WORLD_KEYS`), `host/replay.py`; and the owner sections
`boundaries.md` §6.1–§6.3, `sim_core.md` §9, §12, §14, `sem_stimuli.md` §4.1, §5, §7.1–§7.2, `tile_and_client.md`
§2–§4, O152, O153 and O171 (read with `git show phase3/affordance-lifecycle:…`, read-only).

Counts: 3 BLOCKER, 9 SHOULD-FIX, 6 NIT.

## BLOCKER

### D-B1. `join` and `leave` have no record contract, and `actor_id` assignment is circular with the ordering key

**Anchor:** `bodies.md::§6.2`, `bodies.md::§12` ("join and leave lines are new line kinds").

**Defect.** §6.2 gives `join`'s payload (body key, archetype, instance, spawn, held type, bindings) and says "the host
assigns `actor_id` in record order". It doesn't say which fields a `join` or `leave` line carries beyond that. The
ordering key (`boundaries.md` §6.2) is `(apply_tick, kind_rank, apply_us, actor_id, seq)`. So "record order" among
joins is decided by `actor_id`, which is what the host is meant to assign *from* record order. Four more gaps make
the record ambiguous:
- **No `seq` for a join.** The network lane, not a client message, emits it. `TickRule.check` refuses a second
  `(actor_id, seq)` anywhere in a log (`intent_log.py`, `DUPLICATE_KEY`), and `LogRecord` requires both fields.
- **Reuse is unstated.** The design doesn't say whether a freed `actor_id` can be reused after `leave`. A client's
  `seq` "must increase within a session" (tile §3.3), so a reconnecting session that gets a reused id restarts at a
  low `seq`. Its first intent then collides with the earlier life's `(actor_id, seq)`. The writer and the reader
  share `TickRule`, so the recorder refuses the batch and the session breaks.
- **A refused join is unclear.** Clearance is a stage-2 check (§6.2), so a refused join is still logged. The design
  doesn't say whether it consumes an `actor_id`, or an `item_id` for its `holding` (§2: "assigned … in log order").
  Either answer is deterministic, but the writer and replay must apply the same one, and checkpoint and restore must
  carry the counters it moves.
- **The counters have no home.** "The host assigns" puts the `actor_id` counter outside `Simulation`. Only the item
  counter is named as checkpointed (§2). Restoring a segment (O153) therefore has no `actor_id` counter to resume
  from.

**Failure scenario.** Two players connect in the same tick. The host must pick one key ordering, and the key needs
the ids it is assigning. If it gives ids in arrival order and logs them with `apply_us = 0`, replay reads the joins
in `actor_id` order, which matches only by construction. The first time an implementation stamps `apply_us` from
arrival time (as intents do), arrival order and `actor_id` order can disagree. Replay then applies the joins in a
different order, the second spawn's clearance check sees a different occupant, and the first digest mismatch
appears at the join tick. In a second case, a player leaves and rejoins, the id is reused, and their first `move` is
refused by the log writer as `duplicate_key`.

**What's missing (unverified):** the `join` and `leave` line schemas: whether they carry `actor_id`, `seq` and
`apply_us`; whether ids are reused; whether a refused join consumes ids; and where both counters live and are
checkpointed. The fields are `boundaries.md` §6.2's to state, but the design must decide them, because K1 and the log
v1 golden depend on them.

### D-B2. The world part of the header doesn't name everything 5b's world is built from

**Anchors:** `bodies.md::§6.2` ("its content is digested in the header, `boundaries.md` §6.3"), `bodies.md::§8.2`,
`bodies.md::§13`.

**Defect.** §6.2 says a body instance's content "is digested in the header, `boundaries.md` §6.3". It isn't:
§6.3 lists archetypes, items, spawns and navigation constants, but not body instances. §13's edit list for §6.3 adds
only "the need files and item types", so no planned edit fixes this. Three more inputs miss the refused part:
- **Coupling files** (`data/needs/couplings/<name>.yaml`, §8.2) change need laws' behaviour. The header gets "one
  entry per need file", and the couplings aren't mentioned.
- **Body and need law versions.** The header's `laws` entry is the physics law tuple
  (`Simulation.identity`: `self._laws`). Body laws (tissue, contact, irradiance) and need laws (§8.2: "a law, by
  registered name and version") aren't in it. Their versions appear only in the SEM slots ("each law's version",
  `boundaries.md` §6.3), and since O152 (2) those are *reported, never refused* (`replay.py` compares them against
  `EMPTY_SEM` and only reports).
- **Instances made at run time.** A cradle-built body instance has no file at session start, so a header can't name
  it in advance.

**Failure scenario.** A writer edits `npc_x`'s instance file to set a higher initial glycogen store, or bumps the
warmth law's version, then replays last week's bug-report log. Replay accepts the world (no `content_mismatch`),
steps to the join tick, and reports `first_difference` there. The log looks like an engine nondeterminism, and the
true cause, changed content, is hidden. That defeats the header's rule ("A content mismatch is refused, loudly").

**What's missing (unverified):** every body instance (in the header, or its digest in the `join` line), every
coupling file, and each body and need law's name and version, all in the refused world part.

### D-B3. The returning "v0-log refusal" test can't fail on the vocabulary

**Anchors:** `bodies.md::§6.1` ("A v0 log is refused by its vocabulary version"), `bodies.md::§12` (first two
bullets), `checklists.md` "Step 5b" §12 ("the v0 replay golden is refused by vocabulary version").

**Defect.** 5b bumps the `intent log` format to v1 (§12), the digest scheme (§12, "a new scheme name"), the
vocabulary to 1, the protocol to 1, and the scene format (§13). `schema.read_version` checks a document's `version`
before anything else, and `Header.read` checks it through `INTENT_LOG.read` before it compares `tick_digest`,
`vocabulary` and `protocol`. So the committed v0 golden is refused for its format version, and the vocabulary check
is never reached.

**Verified.** I read the golden's header (`tests/fixtures/replay/v0/alley.log`: version 0, vocabulary 0, scheme
`sha256/raw-1`) and checked it against `Format("intent log", 1, HEADER, …)`. Result: `bad_version`, "version must be
1, got 0". A test that asserts `bad_version` on this fixture stays green with the vocabulary check deleted. It can't
fail on the bar it names (DC-S5), and the CLAUDE.md testing rule ("Prove a guard by deleting what it guards") calls
that a BLOCKER.

**What would fix it (unverified):** a fixture at log v1 with `vocabulary: 0` (and one with only the old scheme), each
asserting the refusing `field`, plus a plant that deletes each check and turns its test red.

## SHOULD-FIX

### D-S1. Row order across bodies and items is undefined in the digest, the checkpoint and the save

**Anchor:** `bodies.md::§12` ("the actor table, the `body_points` fields in registry order and the item table").

**Defect.** The design orders the *members* but not the *rows* within them. `array_member` hashes C-order bytes,
so the order of bodies inside each `body_points` array is part of the digest. Is that order by `actor_id`, by join
order, or compacted on `leave`? The item table has the same question. `sem_stimuli.md` §5's lanes sort by `npc_key`,
but the world digest doesn't say. **Scenario:** step 9's save writes bodies keyed by `body_key` and the load rebuilds
them in that order. The state is equal but the bytes are permuted, so the digest of the first tick after the load
differs from the live run's, and "a save anywhere reloads bit-identical" (`sem_stimuli.md` §5) fails.

### D-S2. State that persists across ticks is neither a digest member nor a checkpoint item

**Anchors:** `bodies.md::§2`, `§7.1`, `§8.2`, `§12`.

**Defect.** The actor table (tile §2.2) is a per-tick view. Some state that decides later ticks lives outside it:
- the held `move` direction ("applies every tick until replaced", tile §3.1);
- the `move_to` target and its pruned waypoints;
- the next item id and the `actor_id` counter (D-B1);
- each need's modulator inputs (§8.2: "named per-body fields … default 1", not said to be `body_points` fields);
- a need law's cadence phase (§2: "at their own cadence"; the design doesn't say whether that is `tick % cadence` or
  counted from the body's join);
- the cue hysteresis band (§8.2).

The design names only the item counter as checkpointed. sim_core §9's checkpoint holds members 1–4, so whatever
isn't a member is lost on `restore` unless the design names it. **Scenario:** take a checkpoint mid-walk and
restore. The path, which is not a member, is gone, the body stops, and replay from the checkpoint differs from the
live run at the next tick, though every digest up to the checkpoint matched.

### D-S3. The rehash key for each new member isn't stated

**Anchor:** `bodies.md::§12`.

**Defect.** `MemberDigests.refresh` skips the hash when the key is unchanged (sim_core §9). The design gives no key
for the actor table, the `body_points` fields or the item table. If an implementation keys `body_points` on a
version that a writer forgets to bump (say tissue writes in place and `contact.py` bumps nothing), the digest goes
stale and replay passes over a real divergence. Today's cell fields have `grid.field_version`, so the pattern
exists, but the design doesn't carry it over. **Scenario:** the contact law writes skin values without bumping the
store's version, a reordering bug changes the skin, and both runs report the same stale digest.

### D-S4. Need laws' exchanges into shared cells have no summation order

**Anchors:** `bodies.md::§8.2` ("declared exchange fields to cells, ledgered antisymmetrically").

**Defect.** `boundaries.md` §6.2 requires float accumulations over named collections to run in sorted-key order.
`sem_stimuli.md` §7.2 sets that order for radiant emitters and per-point flux, and sets batch invariance ("each body
computes at its own shape"). §8.2 doesn't carry either rule to need laws, whose exchanges from several bodies can
land on one cell. A later air law's gas exchange is the obvious case. **Scenario:** two NPCs breathe into one cell.
The sum follows store row order (D-S1). After a leave and a rejoin, the row order changes and the cell's value
changes by 1 ulp. A physics law then thresholds that value, and the outcome class can change.

### D-S5. Need stores registered from data meet a static field registry

**Anchors:** `bodies.md::§2` (`NeedRegistry`), `§8.2` ("stores are `body_points` fields, digested in registry
order"), `§8.4` (the test-only need).

**Defect.** `fields.FIELDS` is a module-level tuple, and the header's `registry` digest is computed from it
(`Simulation.identity`). A need's stores come from data files at construction, and a test registers a fixture need.
There are three problems:
- The order of static `body_points` fields (tissue, contact) relative to data-registered stores is unstated.
- If registration mutates the module's registry, the test-only need leaks into every later test in the process, and
  the digests then depend on test order.
- If the registry becomes per-simulation, the header's `registry` digest and `fields.render`'s generated artifact
  change meaning.

The design names neither path. **Scenario:** the §8.4 test registers `test_need` and the next test's digest differs
depending on whether it ran first, so a determinism test flakes by test order.

### D-S6. `kind_rank` values are left to the code branch, though they decide same-tick outcomes and K1 reads them

**Anchors:** `bodies.md::§6.1` ("Ranks"), `§9`, `§13`.

**Defect.** Ranks are part of the contract, and the design gives none for `grab`, `drop`, `posture`, `gaze` or
`regulate`. Rank decides outcomes. With `leave` at 0 and `grab` at 30, the actor's own grab in its leave tick is
refused `no_body`. Whether `posture` ranks with moves (20) or with acts (30) decides whether a crouch-and-step in one
tick uses the crouched step. §9 says K1 reads "its `kind_rank` table", which doesn't exist yet. **Scenario:** K1 and
5b's code pick different ranks for `posture`, and K1's golden, recorded against one, breaks when the other merges.

### D-S7. Whether held-thing acts see earlier records in the same tick is unstated

**Anchors:** `bodies.md::§5.2`; tile §2.3 ("stage 2 reads the body as of the tick's start").

**Defect.** Tile §2.3 says stage 2 reads the body at the tick's start. The applier applies records one after
another in key order. For `held` and the item table, the design doesn't say which rule wins. **Scenario A:** two
actors `grab` the same resting item in one tick. Read at the tick's start, both see it resting with "exactly one"
match, so both succeed and one item has two holders. **Scenario B:** one actor sends `grab` (seq 5) then `drop`
(seq 6) in one tick. The drop is `empty_handed` under tick-start reads and applied under sequential reads. Both
rules are deterministic, but two implementations (the live recorder and a later refactor) can disagree, and the
invariant "one holder per item" depends on the choice.

### D-S8. §12 understates what 5b breaks

**Anchor:** `bodies.md::§12`.

**Defect.** sim_core §12 requires each break to be named. §12 leaves these out:
- the scene format bump (§13: "v1 is refused by version"), so the golden's own scene no longer loads;
- `actions.yaml` v0 → v1 (§6.4);
- the protocol going to 1 (a header world-part entry);
- the `registry` digest (new `body_points` fields);
- the header's `content` list gaining archetypes, items and needs.

Its fourth bullet ("Publication … more ticks publish one") isn't a digest break. `TickReport.digest` is computed
every tick whether or not a frame publishes, and `frames_published` is a work counter, not a member. **Scenario:**
the 5b commit names the breaks §12 lists. A reviewer checking the golden's diff against them finds the scene-version
refusal unexplained, and "goldens change only on a recorded change" is met only on paper.

### D-S9. Cue hysteresis may depend on the dial

**Anchor:** `bodies.md::§8.2` ("cues … decided by the server and sent as the cue's index").

**Defect.** Hysteresis has memory. If the band is evaluated when a message is sent rather than every tick in the
simulation lane, then at 20× (or under a wire stall) it samples fewer values and can settle in a different band
than at 1×. That breaks tile §4's rule that what the bodies part carries at tick T is the same at every dial, and
"state carries what events announce". **Scenario:** a store crosses into a band and back between two sends at 20×.
The 1× client shows the cue and the 20× client never does, for the same world.

## NIT

- **D-N1** `bodies.md::§12`: "a new scheme name" isn't given. Name it (for example `sha256/raw-2`) so
  `Header.read`'s by-name refusal and §9's text change together.
- **D-N2** `bodies.md::§5.2`: `grab` compares an integer-mm distance against `radius_m` + 50 mm. Say that the radius
  is converted to integer mm once, at load, with a stated rounding, so the match is an integer comparison.
- **D-N3** `bodies.md::§5.2`: the `drop` rest height is "lowered to the top of the first solid truth cell" in integer
  mm. With `dx_um` not a whole number of mm the conversion needs a rounding rule (the 3b spawn note, N7, has one).
- **D-N4** `bodies.md::§2`: "construction order" for scene items should name the order (list order in the digested
  scene, or sorted by name).
- **D-N5** `bodies.md::§3.2`: a posture change "applied next tick like `move`" is ambiguous, since records apply at
  their `apply_tick` and the motion step runs in that same tick (sem §4.1).
- **D-N6** `bodies.md::§7.1`: `appearance_version` and `path_version` are u16. Say whether a version wraps or is
  refused at 2¹⁶, as TP11 does for u32 ticks; a wrap is deterministic but a client can miss a change.

## Checked and found sound

- **No new randomness or clock.** Skin tone is drawn at authoring and stored in the instance (§4), so it is content
  (given D-B2's fix), not a world draw. §8.3's "about 1 ms per tick" is a derived estimate, and nothing reads a
  clock.
- **No `hash()` dependence.** `NeedRegistry` is sorted by name, a code-point sort with no hash order. Rows are
  integer keys.
- **`invocation`** stays boundaries §6.2's (§6.2). `LogRecord` still refuses non-null (`not_a_pid`), and a `regulate`
  from an agent changes nothing there.
- **Tier 2.** 5b has no agents, and `regulate` from an NPC is refused `malformed`. The stand-in controller is a body
  law, so tier 1 covers it.
- **The v1 golden** is recorded on CI's Linux image, as O152 (4) and O153 (2) require.
- **The dial-invariance test** of the actor table carries over (§11).
