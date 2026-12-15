# Step 5b design review, delta round 1: Wire integrity

**Subject:** `git diff origin/main..HEAD` at `953b0b7` (fold 2, O172, O173), read with fold 1's text already on main
(#140). **Read:** `bodies.md`; the owner sections the diff edits (`client_rendering.md` §4.1, `tile_and_client.md`
§1.3, §2.2, §3.3, §4, `boundaries.md` §6.2–§6.4, `sim_core.md` §2, §9, §14, `sem_stimuli.md` §4.1, §6.2, §11.1);
`contracts.md`; O172, O173; `fold.md`, `fold2.md`; checklists 5b, 7, 9; shipped `messages.py`,
`frame_decoder.gd`, `refusals.py`, `server.py`, the wire fixtures' manifest. **Ran:** `scripts/lint_standards.py --base origin/main`: PASS, 0 findings.

**Counts (new):** 2 BLOCKER, 6 SHOULD-FIX, 5 NIT. Both BLOCKERs are CONTRACT.

## Status of round 1's Wire integrity findings (set by this reviewer, read from the tree)

| Id | Status | Read from the tree |
|---|---|---|
| B1 | fixed | `client_rendering.md` §4.1 has a `bodies` row (binary, per session), protocol 1 names `i16`, `i32` and `kind: bodies`; `bodies.md` §7.1 links to it. Its new defects are S4, S5 below |
| B2 | open (one part) | Ranks, scheme, members, checkpoint, §14 and scene keys are now in their owners, and `bodies.md` links. Open: member 8 is "in registry order", and where need stores sit in that order is the half of D-S5 that `fold2.md` says it didn't fold. The v1 golden's bytes depend on it |
| S1 | fixed | The instance rides `join` inline (`boundaries.md` §6.2), so editing an instance file can't change a replay; need and coupling files are digested and body and need law versions are in "Every version" (§6.3). New gap on the inline instance: S3 |
| S2 | fixed | `bodies.md` §6.1: a fixture at `intent log` v1 with `vocabulary: 0` and a plant; v0 golden kept as the format-version refusal fixture |
| S3 | open | The circularity is gone (the id is stamped at the door) and the held item comes from the spawn. But the scenario S3 named, two joins in one tick, still fails, now through the stamping rule: new B1 |
| S4 | fixed | `bodies.md` §6.1 gives every new kind's params, `target: null` under record v1 (`boundaries.md` §6.2), `douse {point_mm}`, `strike` keeping v0's record |
| S5 | fixed | `bodies.md` §6.1: 5b removes the bridge's `ignite` and `extinguish` with their tests |
| S6 | fixed | `no_regulation` is appended (§6.3), the first-producer class strings move to 5b, `drop` into a solid is `space_taken` |
| S7 | fixed | Gaze is `{yaw_mrad, pitch_mrad}`, 2 × i16 in tile §2.2, (0, 0) along `facing` |
| S8 | fixed | `charge` and needs rows go per session (§7.2), appearance rows on first delivery and every resync (§4), cues wait for their consumer. How a withheld `charge` is encoded is new S4 |
| S9 | fixed / deferred | Fixed: tile §3.3 retitled, `hello` carries `protocol: 1`. Deferred: the five kinds' callers. Reason: §6.1 states tests are the only 5b callers and callers arrive with no vocabulary bump. Trigger: step 8 (player messages) and `phase1/agents` (NPC tools) |
| S10 | fixed | `sem_stimuli.md` §11.1's 5b row says `regulate`, §4.1 step 3 names need laws, §4.5 was edited in fold 1 |
| N1 | fixed | Ids from 1, held `pos_mm` is the holder's, counters in members 7, 9 (bytes: new N1) |
| N2 | fixed | §6.1 now says v1 adds the moves |
| N3 | fixed | `welcome`'s store list carries unit and wire scale (§4.1) |
| N4 | fixed | The status line says "This branch merges after #133" |
| N5 | fixed | `scars` reserved through `schema.py` (§4) |
| N6 | fixed | §6.4 names `grab` and `drop` |
| N7 | fixed | `Simulation.step` refuses past 2³² − 1 (§7.3) |

## BLOCKER

**B1. `boundaries.md::§6.2` ("`join` and `leave` lines"): stamping `actor_id` from the world's `last_actor_id`
gives two joins in one tick the same id, and the second is refused.** CONTRACT.
Defect: the host stamps "`actor_id` = the world's `last_actor_id + 1` at the door, before logging". The world's
counter moves only when stage 2 applies (or refuses) a join, at the next tick's step 1. Every join that reaches the
door between two ticks reads the same value. `bodies.md` §6.2 then refuses "an id not above the world's
`last_actor_id`" (`duplicate_id`), which is exactly the second of them. It also has the network lane read `Bodies`
while the simulation lane writes it.
Failure scenario: a scene spawns three NPCs, or two players connect within one 100 ms tick. All joins are stamped
`last_actor_id + 1 = 1`. The first applies, the rest are logged `duplicate_id` and consume nothing new, so the next
round of joins collides again. Checklist 5b's "two joins in one tick apply in `actor_id` order" can't pass. The rule is fold 2's text.

**B2. `sem_stimuli.md::§6.2` (marker `receipt.kinds`), with `bodies.md::§5.2`, `§5.3`: the four self-state
receipts turn `grab`'s hidden outcome into an item existence, type and charge oracle, which D15 forbids.** CONTRACT.
O172 R3 narrows D15 to targets, and the author's reading (O172, marked) is that "a code is self-state only if its
outcome depends on nothing the actor has not already sensed". Checked against stage-2 order:
- `grab`'s target refusals (`out_of_reach`, `no_item`, `ambiguous_point`) reach an NPC as `accepted`, so an NPC
  never learns whether a grab took anything.
- In 5b nothing senses a hold. Items are perceived by no NPC sense (§5.1). The "weight at the hand's skin points"
  of §7.2 is an example with no row behind it (no stimulus row or law in `sem_stimuli.md` or `bodies.md` produces
  it).
- So `hands_full` and `empty_handed` report whether the earlier grab succeeded, which depends on a target. That is a
  fact the actor hasn't sensed.
- `act_not_offered` is checked against the held item, as the reading requires. But the NPC doesn't know which item
  it holds, so the code reveals the item's type.
- `item_spent` reveals the held item's `charge`, which §7.2 withholds even from other clients. For an item someone
  else emptied, the NPC learns its charge without ever having sensed anything about it.
Failure scenario: an NPC sends `grab {P}` (receipt `accepted`), then `douse {any}`. `empty_handed` means no item
within reach of P. `act_not_offered` means a non-extinguisher is there. `item_spent` means an empty extinguisher.
`accepted` means a charged one. That is a two-bit probe of an unperceivable object at any reachable point, and a
probe sweep maps every item the NPC can reach. D15 exists to stop exactly this kind of footprint oracle.
The owner ruled R3, so the owner decides: overrule with a recorded reason, or narrow the receipt kinds until a
receptor row senses a hold. Latent until `phase1/agents`, but the vocabulary is contract now.

## SHOULD-FIX

**S1. `sem_stimuli.md::§6.2` against `bodies.md::§5.3`: `kindle` answers an empty hand differently from every
other held act.** CONTRACT. §5.3 has `kindle` keep `no_igniter` for both `empty_handed` and `act_not_offered`, and
`no_igniter` isn't a receipt kind, so an NPC gets `accepted`. Scenario: an empty-handed NPC sends `douse` and gets
`empty_handed`, then sends `kindle` and gets `accepted`. One body state gives two receipts depending on the act's
name. Either it's an oracle for `douse` (B2) or a missed self-state for `kindle`. (A-N2's wire consequence.)

**S2. `boundaries.md::§6.2` (ordering key): a `join` and a `leave` for one actor in one tick have the same key.**
CONTRACT. Both are `(apply_tick, 0, 0, actor_id, 0)`. Scenario: a client connects and drops within one tick. The
host logs `join 7` and `leave 7` at tick T with identical keys. The "one ordering key" no longer orders totally:
the log's line order decides, and §6.2 says the key does.

**S3. `boundaries.md::§6.2`, `bodies.md::§4`, `§6.2`: the inline body instance in a `join` has no format version.**
CONTRACT. The body-instance format is versioned (`scars` is reserved for a declared bump), but the line carries "the
body instance's content inline" with nothing saying it is read through that `Format` with its version. Scenario:
the damage law bumps the body-instance format to add scars. A v1 log's inline instances either get read by the new
schema (an old instance misread) or need an `intent log` bump nobody scheduled. Every format is versioned, and
this one, embedded in the log, isn't.

**S4. `client_rendering.md::§4.1` (`bodies` row), `bodies.md::§7.1`, `§7.2`: a withheld `charge` has no wire
value.** CONTRACT. The items table is column-major with a fixed `charge` (i32) column for every row. §7.2 withholds
it except for the session's held item, and §5.1 already gives 0 two meanings (spent; no consumable). The design
doesn't say whether withheld means 0, a sentinel, or a split column. **Is it a leak?** Not to NPCs: perceivers read
the `Frame`, never the wire, and §7.2's plant test ("send another's") catches the real value being sent. The gap
is that the value is undefined. Scenario: the encoder writes 0 for withheld rows. Step 8's client draws every other
player's charged extinguisher as empty, and its decoder can't tell withheld from spent.

**S5. `client_rendering.md::§4.1` (`bodies` row: "per tick"): the cadence has no sender in 5b and no bound under a
stall.** CONTRACT for the cadence. MECHANISM for the loop, trigger step 7. The shipped host is request and reply
(`host/server.py::_serve` answers messages and pushes nothing). The per-tick push loop is step 7's `tick`. So in 5b
the `bodies` encoder's only caller is its golden test. Under O172 R4 that is the owner's choice, but the design should
say so, as §6.1 does for the kinds. The real defect is "per tick" itself. Events are bounded (256, then resync) and
`tick` carries "events since the last delivery", while `bodies` is one message per simulation tick with no
coalescing rule. `path_mm` stays in `tick` while `path_version` moves to `bodies`, and nothing orders the two.
Scenario: at 20× (200 ticks/s), a client stalled behind a 1.74 MB cell frame (checklist step 7's head-of-line case)
queues an unbounded stream of `bodies` messages. Or the client reads a new `path_version` before the `tick` that
carries its `path_mm`, and draws the old path.

**S6. `client_rendering.md::§4.1` ("wire goldens in 5b's branch"): the v0 wire fixtures' fate and the `bodies`
header aren't named.** MECHANISM, trigger 5b's code branch. `client/tests/fixtures/wire/` is flat and unversioned:
`client/hello.json` is `accepted` at protocol 0 and `client/hello_newer.json` is `refused` as newer. Protocol 1
flips both, and every committed cell frame states `protocol: 0`. §12 keeps the replay v0 golden as a refusal
fixture, but nothing says the same for the wire's. The `bodies` header reuses the cell frame's layout, which requires
`shape` and per-table `required` flags. Appearance rows are partial by design (sent on change), and pilots has no
rows, so which tables are required decides whether a decoder refuses an ordinary message. Scenario: the code session
rewrites the v0 fixtures in place to protocol 1. "Old fixtures stay committed" is broken, and no test still shows a
v1 decoder refusing a v0 frame.

## NIT

- **N1. `sim_core.md::§9` members 7 and 9:** "rows by `actor_id`, then `last_actor_id`" and "then `next_item_id`"
  append a scalar to a record member whose grammar is `dtype.str "rec"`, shape its row count. The trailer has no
  stated bytes. MECHANISM, trigger 5b's code (the v1 golden).
- **N2. `tile_and_client.md::§1.3` (scene v2 `items`):** nothing says how an unknown `type` is refused (which code,
  construction or load), what happens to an `at_m` inside a solid cell (§5.2's rest rule assumes a free point), or
  whether member 9 is seeded at construction before step 2 first rests the item. MECHANISM, 5b's code.
- **N3. `bodies.md::§6.2`, `§6.3`:** `join`'s `duplicate_id` is a `load`-stage code in `refusals.py`. Its new
  stage-2 producer isn't in §6.3's list of class strings to move. MECHANISM, 5b's code.
- **N4. `checklists.md` (outside the diff):** step 5b §7 still says "the carrier's goldens follow
  `reviews/bodies/README.md` Q4", now ruled (O172 R4). Step 9 still names a `held_item` column, which tile §2.2 now
  calls `held` (u32). MECHANISM, 5b's code branch.
- **N5. `contracts.md` (`receipt.kinds` 3 → 5):** raising the restate count to fit `bodies.md` and the checklist
  means a copy of four receipt kinds anywhere else now passes unseen. The cause is four names in two vocabularies. CONTRACT (a guard's
  threshold), owner's call.
