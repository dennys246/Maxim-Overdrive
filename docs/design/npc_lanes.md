# Per-NPC lanes: what replay checks of what each body was fed (design, 2026-12-30)

This document is the one owner of the per-NPC lanes: each joined body's **bound lane** and **events lane**, their
names and keys, what they digest each tick, the producer that supplies their values, and what a replay does when they
differ. Row lanes, the replay rules every lane shares, and the header's SEM slots stay `sem_stimuli.md` §5's; the
chains, the standing set and `lane_chains` stay `sim_core.md` §14's; the `join` line is `boundaries.md` §6.2's.

It was split out of `sem_stimuli.md` §5 by the owner's ruling on agent line part 4's paper round
(`reviews/agents_log/`, O271), because the contract the round asked for did not fit a document that may not grow.
Reviewed before code (`docs/code_review.md`, "Design reviews"), Bio-faithful among its lenses.

## 1. What a per-NPC lane certifies

Replay reproduces the world, never the agents (`boundaries.md` §6.2). A per-NPC lane is how a replay says that a body
was **fed the same stimuli**: the same reduced value per binding, the same receipts of its logged intents and the same
events, tick by tick, independent of delivery. It certifies them **to half a quantum**: each value is counted in its
row's quantum (§3), while the NPC is pushed the float64 value (`sem_stimuli.md` §4.2). Equal lanes put each value
within half a quantum of the same count, so two runs' values may differ by up to one quantum (0.2 K for skin), and a
difference of any size can move a count when it crosses a half-quantum edge. The algorithm behind the values is certified by the producer's identity and
versions in the header's world part (§4), which a replay must match before tick 1.

What a lane does not cover is §7's.

## 2. Names and keys

- **Every joined body has both lanes,** for as long as `sim_core.md` §14's standing set holds it, whether or not its
  `join` carries a binding table. A body with no table has an empty bound value list, so its bound lane digests its
  receipts alone. A `join` stage 2 refuses opens no lanes, and replay compares its `lanes`
  with none. A `join` read from a log before v3 (`sim_core.md` §14 migrates it with null `lanes`) opens its lanes in
  the replaying world, which replay compares with nothing (O297).
- **Names:** `<body_key>:bound` and `<body_key>:events`. A per-NPC lane's `body_key` is a `WireName` (printable ASCII,
  no `:`); a `join` whose `body_key` is not one is refused `bad_identity_key` at stage 1, from a log before v3 too
  (O297). A row's name is a `WireName` too, so no row lane's name holds a `:` and the two never collide. Lanes sort
  by their names' bytes.
- **The bound lane's key** is the document
  `{lane: "bound", npc_key, bound_frame_version, receipt_version, bindings_digest, producer, reduce_version, rows}`:
  `receipt_version` is the receipt vocabulary's (`sem_stimuli.md` §6.2); `bindings_digest` the binding table's
  (`stimuli.wire.bindings_digest`), null without a table; `producer` and `reduce_version` the world's producer (§4),
  null without one; `rows` each distinct row the table binds that the world has (a `join` naming another is refused
  at stage 2) as its row-lane key document (`sem_stimuli.md` §5: name, `derivation_version`, producers), by name,
  empty without a table.
- **The events lane's key** is `{lane: "events", npc_key, bound_frame_version, producer, events_version, producers}`,
  `producers` being the sorted `(law, version)` closure upstream of the fields the events read (none in v1).
- **A `join` carries** `lanes`, `{name, key}` per lane in name order, each `key` the `sha256/c14n-1` digest of its key
  document (`core.digest`). A restored segment's header lists each standing per-NPC lane
  alike, in `sem.standing` (`boundaries.md` §6.3), and an agent home records its bound lane's key (`sem_stimuli.md` §5, D13).
- **A key changes** when any member does: a law upstream of a bound row, the table, a version, or the producer.

## 3. What each lane digests

Each tick, at step 4 (`sem_stimuli.md` §4.1), inside the tick's window, each lane's digest is SHA-256 over its
members in this order, encoded as `sim_core.md` §9's members (little-endian, a count before each list, a string as a
u64 byte length and its bytes):

- **The bound lane:** a u64 count of bindings, then each binding's reduced value as an int64 count of its row's
  quantum (`stimuli.schema`'s `quantum`), after pooling, ties to even, in binding order; then a u64 count of receipts,
  then each as its record's `seq` (u64, within the lane's actor), its `pid` as a string (a zero length for null, which no pid has), and its
  kind's wire string, in `seq` order.
- **The receipts it digests** are those of the tick's **logged records** for that body's actor, as layer 6 maps their
  stage-2 outcomes (`stimuli.receipts`): `accepted` and the stage-2 kinds. A logged record's stage 2 runs at its
  `apply_tick`'s step 1, so its receipt rides that tick's bound lane, the first step 4 after the outcome. A record
  with no receipt (`speak`'s stays host-side, `boundaries.md` §6.2) contributes none.
- **The events lane:** a u64 count of the tick's events as coalesced (`sem_stimuli.md` §4.3), then each event's
  members as `events.py` defines them at its `events_version`. v1 has no event producer, so every v1 events lane
  digests a count of 0.

A failed or inert body's lanes keep digesting (`sem_stimuli.md` §4.5: built and digested, not sent).

## 4. The producer

The values come from the world's **producer**, which the `Simulation` is built with. It is the one contract between
the log's side, built in agent line part 4, and the stimulus-laws step that builds `frame.py`, `reduce.py` and
`events.py` (`checklists.md`, "The SEM stimulus laws"). That step's modules become the producer; the seam is
permanent, not a band-aid.

- **Shape:** at step 4, for each joined body with a table, the producer is handed a reading opened for exactly the
  bound rows' `reads` (`sim_core.md` §5), that body's points and its table. It returns the body's per-site values of
  each bound row, the `BodyFrame` values its row lanes digest, and one value per binding, in binding order, each its
  receptor class's pooling of those same per-site values over the binding's sites (`sem_stimuli.md` §3.2); and the
  tick's events. It writes nothing, and holds no state a save would miss.
- **Identity:** a name (a `WireName`), a `reduce_version` and an `events_version`. They join the header's world part
  as `producer` (null for a world built without one, and in a header before v3), so a replay against another producer, or none, is refused
  `content_mismatch` before tick 1, naming `producer`.
- **Without one,** a `join` carrying a table is refused at stage 2 `bindings_invalid`, then `agent_failed(build)`
  (`sem_stimuli.md` §3.2), so no NPC binds to nothing. A body with no table needs no producer.
- **Shipped worlds build with no producer** until the stimulus-laws step's exists, as they build no rows (O191);
  a test holds it. A producer outside that step's modules is a test's.

## 5. Replay

`sem_stimuli.md` §5's rules apply to per-NPC lanes, with these additions:

- **Both per-NPC lanes are bound,** from their `join` on: any difference in either is refused (`content_mismatch`,
  naming the lane), never merely inexact.
- **Keys are compared at the join:** replay computes each lane's key from its own world as it applies the `join`, and
  a key that differs from the `join`'s, or a lane on one side only, refuses the replay at that tick.
- **A per-NPC lane is its name and its join's `actor_id`.** A `body_key` is free again after its body leaves, so a
  rejoin opens a new lane of the same name: its chain restarts at its entry (`sim_core.md` §14), and replay pairs the
  two by `actor_id`, never by name alone.

## 6. Delivery

T9 holds delivery to the bound lane (`sem_stimuli.md` §6.3): the `BoundFrame` delivered for ticks T..U carries the
values whose counts the lane digested at U, from the one computation at step 4, never a second producer call or a read
after step 6. Its receipts are those the lane digested at T..U, less a logged `agent_down` (never delivered) and
anything from a life before a restart (`sem_stimuli.md` §4.5, §6.2), plus those ticks' receipts no lane digests (§7).

## 7. What the lanes leave unchecked

- **Stage-1 receipts and an unlogged `agent_down`:** `malformed` and `superseded` (stage 1 only), stage-1 `limit`, and
  `agent_down` for an agent that failed before the merge. Their intents are never logged, so replay can't rebuild them:
  2 of the 9 v1 receipt kinds are never checked, and 2 more only in part. Known gap
  `stage-1-receipts-are-outside-replay`.
- **An unpublished tick's receipts:** its window committed and no report came, so no lane digests that tick
  (Determinism D-8).
- **Per-site values:** the pooled values are digested, the per-site values they pool are not. Known gap
  `per-npc-site-values-are-not-digested`.
- **Heard speech** reaches an NPC through `step.heard` (`npcs_and_sem.md` §6.6), outside `BoundFrame`; it gets a lane
  when sound lands.
- **Sub-quantum differences** (§1) and the float64 an NPC is pushed: a tier-2 rerun's bit-identity rests on the
  world's digest and the producer's identity, not on a lane.
