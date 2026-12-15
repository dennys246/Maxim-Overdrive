# Determinism and replay: delta round 1 on `docs/design/bodies.md`

Reader: Determinism and replay. Subject: `git diff origin/main..HEAD` at `953b0b7`, read against the tree with
O172, O173, `fold.md`, `fold2.md`, `host/intent_log.py` (`TickRule.check`, `WORLD_KEYS`), `core/intents.py`,
`core/tick_digest.py`, `core/refusals.py`, `protocol/messages.py` and checklist "Step 5b".

Last paper round: each new finding is CONTRACT (folds, or the owner overrules) or MECHANISM (moves to its named step).

Counts: status set for all 18 round 1 findings; new findings are 2 BLOCKER, 5 SHOULD-FIX, 4 NIT.

## Status of round 1 findings

| Finding | Status | Read from the tree |
|---|---|---|
| D-B1 | **open** | Four of its five parts are fixed: join lines carry no `seq` or `apply_us` (bnd §6.2); ids are never reused; a refused join consumes its id and makes no item (bd §6.2); `last_actor_id` and `next_item_id` live in `Bodies` and `Items` and are digested and checkpointed (sc §2, §9). Its own failure scenario, two players joining in one tick, still fails, now through the fold's stamping rule. See DD-B1. |
| D-B2 | fixed | bnd §6.3 adds item types, need and coupling files, and each body and need law's version under "Every version". Instance content rides `join` inline (bnd §6.2, bd §6.2), so a cradle-built body needs no file. DD-S4 and DD-N1 are residuals. |
| D-B3 | fixed | bd §6.1, checklist §6.1. |
| D-S1 | fixed | bd §2; sc §9 members 7–9. |
| D-S2 | fixed | bd §2 puts everything that decides a later tick in `Bodies` or `Items`; sc §9 checkpoints members 7–9; the cadence phase is `tick % cadence` (global, so a restore at any tick resumes it); checklist §2 has a mid-walk checkpoint test. The byte layout is DD-S2. |
| D-S3 | fixed | sc §9: a version the window bumps. |
| D-S4 | fixed | bd §8.2. |
| D-S5 | **open** | Bullet 2 is fixed: a test-only need registers into its test's own `NeedRegistry` (bd §8.2, O172 R2), so nothing leaks between tests. Bullets 1 and 3 are not folded (`fold2.md` says so). See the note below the table. CONTRACT. |
| D-S6 | fixed | bnd §6.2 ranks. |
| D-S7 | fixed | bd §5.2 (sequential reads); checklist §5.2 tests both scenarios. |
| D-S8 | fixed | bd §12. |
| D-S9 | fixed | bd §8.2. |
| D-N1 | fixed | sc §9. |
| D-N2 | fixed | bd §5.1. |
| D-N3 | fixed | bd §5.2. |
| D-N4 | fixed | bd §2. |
| D-N5 | fixed | bd §3.2. |
| D-N6 | fixed | bd §4. |

**D-S5, what stays open.** The header's `registry` digest comes from the static `fields.FIELDS`; sc §9 member 8
hashes "each digested `body_points` field, in registry order"; a test-only need's stores can't be in `FIELDS`.
Either (a) member 8 iterates `FIELDS`, the test need's stores are never digested, and checklist §8.4's "tick digest
and replay, bit-identical" can't fail on them; or (b) member 8 also iterates the `NeedRegistry`, and the `registry`
digest doesn't cover what member 8 hashes, so a need's changed field declarations pass the header unless its law
version is bumped. Shipped play is deterministic either way (order fixed in code): a coverage hole and a
can't-fail test, not a bit-for-bit hole. **Missing (unverified):** member 8's order for need stores, and whether the
`registry` digest covers the simulation's actual field set. Contract (sc §9, bnd §6.3).

## New findings

### DD-B1 (BLOCKER, CONTRACT). Stamping from "the world's `last_actor_id + 1`" gives two same-tick joins one id

**Anchor:** `boundaries.md::§6.2` ("The host stamps `actor_id` = the world's `last_actor_id + 1` at the door, before
logging"), `bodies.md::§6.2`.

**Defect.** The door is on the network lane, and the world's `last_actor_id` moves only when a join is *applied*, in
step 1 of its tick. So two joins that reach the door before their tick applies both read the same value and are
both stamped `n + 1`. Both lines then have the key `(t, 0, 0, n+1, 0)`. `TickRule.check` refuses a batch whose key
doesn't strictly increase (`record.key <= records[i-1].key`, `BAD_SHAPE`), and the writer and reader share it, so
the recorder refuses the whole tick. Even if the keys were allowed to tie, stage 2 would refuse the second join as
`duplicate_id`.

The checklist expects the opposite: "two joins in one tick apply in `actor_id` order" presumes distinct ids. Which id
a joiner gets also depends on whether the previous tick's joins have been applied when it arrives, which is
wall-clock scheduling. Replay reads the stamped ids, so a log that was written replays the same way. The live run,
though, breaks or refuses by timing.

The network lane reading `World` also breaks the Concurrency lens's rule.

**Failure scenario.** Two players connect within one tick's window. Both are stamped `actor_id` 1, and the recorder
refuses the tick for out-of-order keys. If the batch got through, player 2's join would be refused `duplicate_id` and
player 2 would have no body.

**What's missing (unverified):** the host keeps its own counter, starting at the world's `last_actor_id` at
construction and at restore, and stamps last-stamped + 1. The world's `last_actor_id` then follows from the applied
lines, and stage 2's `duplicate_id` check stays as the guard.

### DD-B2 (BLOCKER, CONTRACT). A `join` and a `leave` for one actor in one tick have equal keys

**Anchor:** `boundaries.md::§6.2` (both line kinds are keyed `(apply_tick, 0, 0, actor_id, 0)`).

**Defect.** Join and leave share rank 0, and nothing in the key tells them apart. A client that connects and
drops before its join's tick applies gives two lines with the same key. `TickRule` refuses the batch. Neither the design nor the checklist says
whether the host defers a leave to a later tick, or which of the two goes first.

**Failure scenario.** Actor 3 is stamped for tick `t` and its socket closes in `t`: `leave(3)` ties `join(3)`, and the
recorder refuses tick `t` with every record in it.

**What's missing (unverified):** distinct ranks for join and leave (say join 0, leave 1), or a rule that a leave
applies no earlier than the tick after its join, plus a checklist test for a join and a leave in one tick.

### DD-S1 (SHOULD-FIX, MECHANISM; trigger: step 5b's code). Join lines and the `(actor_id, seq)` intent space

**Anchor:** `boundaries.md::§6.2`; `TickRule.check` (`record.intent` into `_intents`); tile §3.3 (`seq` starts at 0).

**Defect.** A join's key puts 0 in the `seq` slot. A client's first message may carry `seq` 0 (`SEQ_LIMIT`, range
`[0, 2^31)`). If the code puts a join line's `(actor_id, 0)` into `TickRule`'s set of seen intents, or uses it as a
`cause` for the spawn's bodies-part events, then the player's first intent is refused `duplicate_key`, or two causes
collide. The text says "no `seq`". The checklist tests this only for a rejoin. **Trigger:** 5b's code. Keep join and
leave lines out of the intent-id set, and extend the checklist row to a first join whose first intent has `seq` 0.

### DD-S2 (SHOULD-FIX, CONTRACT). The bytes of raw-2's members 7 and 9 are unstated

**Anchor:** `sim_core.md::§9` (members 7–9).

**Defect.** §9 defines members 1–5 to the byte: what each member hashes, a string as its u64 length plus its UTF-8
bytes, and so on. Members 7 and 9 are "the actor table with motion state, then `last_actor_id`" and "the item table
by `item_id`, then `next_item_id`". Each mixes column dtypes, motion state holds variable-length waypoint lists, and
a counter is appended to a table. The member header (name, `dtype.str`, ndim, shape) assumes one array. Nothing says:
- how the columns are laid out (a structured dtype, or columns in a stated order);
- how a path's length is framed;
- whether a refused join or a leave is a row of member 5 (`records`). bnd §6.2 says refusal reasons are derived and
  digest-checked, so a refused join's code must land in some member.

**Failure scenario.** Step 9's save or a refactor hashes the actor table column-major where 5b hashed it
row-major, or frames waypoints differently. Same state, different digests: the `v1/` golden fails at the first tick
with a body, under an unchanged scheme name.

### DD-S3 (SHOULD-FIX, CONTRACT). Body and need laws' cadences aren't in the header

**Anchor:** `boundaries.md::§6.3` ("each body and need law's" version); `sim_core.md::§5` (the physics tuple is
recorded "with each law's `name`, `version` and cadence").

**Defect.** A need law's cadence is in its code module (bd §8.2: "a module … with a cadence in ticks"). The header
records a version for it but not its cadence, unlike the physics laws. If the cadence changes without a version bump,
the world part still matches, and replay diverges at the first need tick. That is D-B2's failure in miniature: a
content change that looks like engine nondeterminism.

**What's missing (unverified):** body and need laws are recorded with name, version and cadence, as the physics
tuple is.

### DD-S4 (SHOULD-FIX, CONTRACT). Where couplings run in the tick is unstated, and need-order invariance depends on it

**Anchor:** `bodies.md::§2` ("need order changes no result"), `§8.2` (couplings write plant inputs);
`sem_stimuli.md::§4.1` step 3.

**Defect.** A need law reads other needs' fields "as held at the tick's start". A plant input, though, is the *reading
need's own* field, written by a coupling. §4.1's step 3 lists contact, tissue and then need laws, and puts couplings
nowhere. If a coupling runs as part of its source need's law, in need order, then need B reads a plant input that
need A's coupling wrote this tick or last tick, depending on whether A sorts before B. That breaks the checklist's
"need order forward and reversed is bit-identical" the moment a coupling ships.

No coupling ships in 5b; one clause fixes it (couplings run after all need laws, or plant inputs are read as held
at the tick's start).

### DD-S5 (SHOULD-FIX, CONTRACT). `sim_core.md` §14 still states `intent log` v0

**Anchor:** `sim_core.md::§14`, first bullet ("a declared `Format` (`intent log` v0, …)").

**Defect.** The second bullet, added by the fold, says 5b's logs are `intent log` v1 with `join` and `leave` lines. The
first, the format's owning statement, still says v0, and its line list (header, records, `tick_digest`) doesn't name
the new line kinds. The owner's two bullets contradict each other.

### NITs

- **DD-N1** (CONTRACT) `boundaries.md::§6.3`, the "Header v0 (O123)" bullet still describes the v0 header and
  `WORLD_KEYS`. It doesn't say which world key carries the body and need law versions, or that they are refused
  rather than reported. The SEM slots' "each law's version" is reported (O152 (2)), so a reader can reasonably put
  them there.
- **DD-N2** (MECHANISM; trigger: step 5b's code) `bodies.md::§6.2`: stage 2 refuses a stale id as `duplicate_id`,
  whose stage class in `refusals.py` is `load`. bd §6.3's list of appended codes and class moves doesn't include it.
- **DD-N3** (CONTRACT, wording) `bodies.md::§6.2`: "a refused join … is logged with its code" can be read as putting
  the refusal code in the line. bnd §6.2 says refusal reasons are "derived, never input". Say the line is logged and
  its code is derived. Separately, `sem_stimuli.md` §3.2 refuses a join with an invalid binding table "as a logged
  `agent_failed(build)`". bd §6.2's parenthesis lists only spawn and clearance, so state that a binding refusal also
  consumes the id and makes no body.
- **DD-N4** (no action) Cut text: bnd's "What changed from v1" was history restating later sections' contracts, so
  contract-free, though its pointer overstates (`reviews/boundaries/` doesn't hold that summary). sc §3's cut "not a
  host-side offset to add here" was a prohibition, still implied by "tick 0 is 0 s". Neither file grew.

## Checked and found sound

- **raw-1 → raw-2:** raw-1 isn't kept readable, consistently: the v0 golden is refused by format version first and
  stays committed (bd §12); the bump meets the format rule.
- **Cadence phase** `tick % cadence` is global and stateless; accumulators are in `Bodies`, so checkpointed.
- **Rejoin:** a new `actor_id`, so `(actor_id, seq)` stays unique across a lineage. No new clock, randomness or `hash()`.
