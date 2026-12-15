# Step 5b design review, round 1: Wire integrity

**Diff:** `git diff 91120b1 e87537639327b9aa76667bcf4e1d69b44b520fe1` (the draft tree; uncommitted). **Read:**
`bodies.md`, the in-place edits, `client_rendering.md` §4.1, `sim_core.md` §9, §12, §14, `boundaries.md` §6.1–§6.3,
`tile_and_client.md` §1.3, §3.3, O171 (`git show phase3/affordance-lifecycle:…`, read only), TP11, and the shipped
code each contract lands on: `protocol/catalogue.py`, `protocol/messages.py`, `host/intent_log.py`,
`core/intents.py`, `core/tick_digest.py`, `core/refusals.py`, `core/schema.py`, `core/limits.py`,
`adapters/sem/bridge.py`, `client/addons/engine/net/*.gd`. **Ran:** `scripts/lint_standards.py` on the draft tree:
PASS, 0 findings (so nothing below is caught by the registered-contract lint).

**Counts:** 2 BLOCKER, 10 SHOULD-FIX, 7 NIT.

## Contracts touched

| Contract (owner) | Producers before → after | Consumers before → after | Version / bump | Fixture |
|---|---|---|---|---|
| Wire dtypes (`client_rendering.md` §4.1; `catalogue.DTYPES`, `wire_catalogue.gd` `DTYPES`) | u8 u16 u32 f16 f32 → + i16, i32 | Python grammar, GDScript decoder (both unedited, unnamed) | protocol 0 → 1 (§7.3) | `client/tests/fixtures/wire/` v0; v1 none named |
| Bodies tables: actors, pilots, items, needs, appearance rows (tile §2.2; `bodies.md` §7.1) | none → 5b's `Frame` | perceivers (adapter), wire: carrier **undefined** (B1) | protocol 1 | checklist §7 asks for goldens at v1 |
| Actor table columns (tile §2.2) | `held_item` u8, `body_temp_mk`, `energy`, `dose` → `gaze`, `posture`, `held` u32, `appearance_version` | client figure (step 8), K1 (`pos_mm`, `posture`) | protocol 1 | none |
| `welcome` (client_rendering §4.1) | archetype and item lists → + acts, consumables, posture names, store list | client | protocol 1 | none named |
| Action vocabulary (tile §3.2, marker `intent.kinds`) | v0: ignite strike douse imagine → v1: 11 kinds | stage 1, applier, log reader, bridge (`ignite`/`extinguish`, S5), gate registry | header `vocabulary` 0 → 1 | v0 golden stays as refusal fixture |
| `kind_rank` (boundaries §6.2, `intents.KIND_RANK`) | v0's four at 30 → new kinds **unranked** | log order, replay | none | none |
| Intent record (boundaries §6.2) | `target` non-null `identity_key` → null for point acts (unstated, S4) | `LogRecord`, replay | `schema_version`: unstated | goldens per line kind |
| `join` / `leave` records (boundaries §6.1, `bodies.md` §6.2) | reserved → network lane | log reader, replay, `Items`, `Bodies` | log 0 → 1 | "a golden per line kind" |
| Intent log format (sim_core §14) | v0 → v1 | `Header.read`, replay | `intent log` 1 | `tests/fixtures/replay/v1/` on CI |
| Tick digest (sim_core §9, `tick_digest.SCHEME`) | `sha256/raw-1`, six members → + actor table, `body_points`, items, "a new scheme name" (unnamed) | log `tick_digest` lines, replay, checkpoint | scheme: unnamed | v1 golden |
| Log header (boundaries §6.3, `intent_log.HEADER`) | world part → + need files, item types | replay refusal | `content` entries | none |
| Scene format (tile §1.3, `scene.SCENE`) | v1 → v2 with item placements (keys unstated) | scene loader, construction's item ids | scene 1 → 2 | `alley_box.yaml` must move |
| `actions.yaml` (tile §3.2, `limits.ACTION_LIMITS`) | v0 `ignite`, `strike` → v1 `kindle`, `strike`, `regulate`, `gaze` | `ActionLimits`, stage 1/2, header digest | 0 → 1 | refusal test for v0 |
| Item type, archetype, body instance, need, coupling files (`bodies.md` §3.1, §5.1, §8.2) | none → new strict loaders | `Items`, `Bodies`, `NeedRegistry`, header | each v0 (implied) | gate rows per checklist |
| Refusal codes (`refusals.py`, `generated/refusals.md`) | → + `hands_full`, `no_item`, `empty_handed`, `act_not_offered`, `item_spent` | `intent_result`, SEM receipts | append-only | generated table |
| Import contracts (sem_stimuli §7.3) | body layers → + `needs`, `items` | import-linter | n/a | toy rerun (checklist) |
| Fire acts (fire_model §5.4) | `carry`, `drop` Phase 4 → `grab`, `drop` 5b | bridge builders | n/a | n/a |

## BLOCKER

**B1. `bodies.md::§7.3` (with §7.1, §7.2, §13; checklist §7): the bodies tables have no defined wire carrier, so
protocol v1 cannot be built or fixtured as written.**
Defect: §7.3 says the tables "travel as typed tables (`client_rendering.md` §4.1, 'Tables have typed columns')" and
then marks the same choice open (Q4). In §4.1 typed tables exist only inside the binary cell frame, which is sent
only when the cells' version or `fuel_version` changes (at most `snapshot_hz`), and is "encoded once per published
tick, shared across sessions". Per-tick bodies state rides `tick`, which §4.1 and checklist step 7 define as "JSON
with integer columns only (DC-S9)", a message step 7 builds, not 5b. So each answer breaks something the design
states:
- typed tables in the cell frame: no per-tick delivery (a body walking between physics steps sends nothing), and
  §7.2's per-session needs filtering contradicts "encoded once, shared across sessions";
- a new binary `kind` for bodies: a protocol bump the design doesn't name, with a frame grammar nobody has specified;
- JSON `tick`: no dtypes at all, so 5b's protocol bump for i16/i32 has no purpose, and TP11 ("an `i32` wire dtype,
  a protocol bump") is contradicted rather than met.
§7.3 says the conflict is settled "at step 7", while §13 lists the `client_rendering.md` §4.1 edit in 5b's code
branch. Meanwhile checklist §7 already demands "the four bodies tables round-trip with golden fixtures at protocol
v1 (`i16`, `i32`)", presupposing one answer.
Also unnamed: the protocol constant has three readers that must move together (`protocol/messages.py::PROTOCOL`,
`frame_decoder.gd::PROTOCOL`, `intent_log.HEADER`'s `protocol` world entry), two dtype lists
(`catalogue.DTYPES`, `wire_catalogue.gd::DTYPES`/`DTYPE_BYTES`), and the committed v0 wire goldens
(`client/tests/fixtures/wire/`), which a v1 reader refuses. And in 5b nothing on the shipped path consumes the
tables: `tick` is step 7's, the client's decoding of bodies is step 8's.
Failure scenario: 5b's code session must pick a carrier to write the checklist's golden. If it puts the tables in
the cell frame, a `move` at tick 3 is invisible to the client until the next physics step at tick 5, and the needs
filter forces a per-session re-encode of a 1.7 MB frame. If it picks JSON, the "i16/i32 at protocol v1" golden is
meaningless and TP11 is silently overruled. Either way the choice is a wire contract made without review.

**B2. `bodies.md::§13`: contract decisions that the v1 replay golden and the wire depend on are deferred to the
code branch, while `bodies.md` restates parts of them against owners that still say otherwise.**
Defect: §13 defers to "5b's code branch": `boundaries.md` §6.2's ranks for `grab`, `drop`, `posture`, `gaze`,
`regulate` (none chosen anywhere); §6.3's header entries; `sim_core.md` §9's new members and scheme ("a new scheme
name", unnamed; member order among actor table, `body_points` and items given only in `bodies.md` §12, and
"registry order" ambiguous between the field registry and the `NeedRegistry`, sorted by name, §2); §9's checkpoint
sentence ("members 1–4's state", which must now carry bodies, items, paths, held directions and the item counter);
§14 (still "5b's v1 adds `kindle`"); tile §1.3's scene v2 item placements (no keys, units or order, yet §2 makes
`item_id` follow "construction order"); `sem_stimuli.md` §4.1 and §11.1. `bodies.md` §8.2 and §12 now state digest
members and header entries that `sim_core.md` §9 and `boundaries.md` §6.3 (the registered owners) contradict on the
branch: a second statement, which the one-owner rule forbids (B36; the lint can't see prose).
The brief limits the files this branch may touch, so part of this is a scope question for the owner. But the
brief's stated purpose is that "5b's code session starts from a reviewed contract", and these are contract.
Failure scenario: the code session ranks `posture` 20 with moves and `grab` 30 with acts, names the scheme
`sha256/raw-2`, orders scene items by name, and records the v1 golden on that. None of it was reviewed; changing
any of it later is a recorded golden break. Meanwhile a reader of `sim_core.md` §9 at merge sees six members and
`raw-1`, the opposite of `bodies.md` §12.

## SHOULD-FIX

**S1. `bodies.md::§6.2`, `§8.2`: the header misses inputs that change world bits, so a changed body is
reported as divergence, not refused as a content mismatch.** `join` names the body instance and says "its content is
digested in the header, `boundaries.md` §6.3". §6.3 digests archetypes, items, spawns and navigation constants, not
instances, and also says "Bodies and bindings ride `join` records", a third reading. The instance holds initial need
stores and appearance. Need laws are body laws, not in the header's `laws` list (the physics tuple), and the SEM
slots, where §6.3 puts "each law's version", are reported, never refused. Scenario: edit `content/bodies/runner.yaml`'s
initial core temperature, then replay a log. The header matches, replay runs, and the first digest after the join
mismatches. The bug report reads as a determinism failure.

**S2. `bodies.md::§6.1`, `§12`; checklist §12: "a v0 log is refused by its vocabulary version" is unreachable
with the v0 golden.** `Format.read` checks a document's own version first (`schema.py::read_version`, "checked before
anything else"), and `Header.read` calls `INTENT_LOG.read` before its vocabulary, scheme and protocol checks. With
`intent log` at v1, `tests/fixtures/replay/v0/alley.log` is refused with `field="version"` (the log format), never
`vocabulary`. The v0 golden also carries `protocol: 0` and `sha256/raw-1`, two more mismatches §12 doesn't list.
Scenario: the checklist test asserts `field == "vocabulary"` and fails. Or it asserts only `bad_version`, and it
stays green if the vocabulary check is deleted, a test that can't fail.

**S3. `bodies.md::§6.2`: the `join` record's fields are undefined, and its actor id is circular with the ordering
key.** "The host assigns `actor_id` in record order", but the key is `(apply_tick, kind_rank, apply_us, actor_id,
seq)`, so record order is decided by `actor_id`. Nothing states a join's `seq`, `apply_us` or `target`, or whether
it is a `LogRecord`, which requires a non-null `identity_key` target and a kind in `KIND_RANK`. The payload names
both a spawn and "the held item type's name or null", while scene v1's spawn already carries `holding`: two sources.
Scenario: two players join in one tick. The host assigns ids 1 and 2 by arrival, writes both records at apply_us 0,
seq 0. Their order is now fixed by the ids derived from that order, so the code session's choice of tie-break becomes
undocumented contract. If spawn `holding: torch` and join `holding: extinguisher` both arrive, which item is
created is unspecified.

**S4. `bodies.md::§5.2`, `§5.3`, `§6.1`: the v1 kinds' record `params` and `target` are unstated.**
`LogRecord.__post_init__` refuses a non-string `target`. `kindle`'s `target: null` (tile §3.2) already needs that
changed, and `grab`, `drop`, `douse`, `posture`, `gaze`, `regulate` follow it implicitly. The design doesn't say
whether the record's `schema_version` bumps. `douse` changes shape: the shipped `Extinguish` has no params and a
region target, and v1's `douse` is an item act with `point_mm` that spends a consumable. No section states its v1
params. `strike` is "unchanged", so it keeps `point_m` as floats in metres against §5.3's "an act aimed at the world
carries its point, `point_mm`". Scenario: the code session keeps `douse` region-targeted for the bridge's sake. The
extinguisher's consumable then has no point to aim at, and §5.3's `item_spent` test checks a different act than the
one shipped.

**S5. `bodies.md::§6.1`: the shipped bridge is a producer of the kinds v1 retires and reshapes, and the design
never names it.** `adapters/sem/bridge.py` offers `ignite` and `extinguish` affordances that build `Ignite` and
`Extinguish` actions, logged as `ignite` and `douse` with a region target. `fire_model.md` §5.4 says both "leave
`parse_action`", with no step. `bodies.md` retires `ignite` in 5b. Scenario: after 5b, an `ignite` tool call reaches
`LogRecord` and is refused `unknown_kind` (a shipped affordance that always fails), or the code session keeps
`ignite` in `KIND_RANK` and v1 isn't the vocabulary tile §3.2 states.

**S6. `bodies.md::§6.1`, `§6.3`: `regulate` is "refused `malformed`", which is not a refusal code, and the refusal
table goes stale.** `refusals.py` has no `malformed`. It is a SEM receipt kind (`sem_stimuli.md` §6.2, marker
`receipt.kinds`) "decided by stage 1 alone", but "until a body declares agent regulation" is body state, a stage-2
fact. §6.3 lists 5b as the new producer of `coalesced`, `no_body`, `no_path` and `unreachable`, but not of
`out_of_reach`, `not_on_surface` and `ambiguous_point`, whose producer in `refusals.py` is "step 6 (fire)" and which
5b's `grab`, `drop` and sphere `kindle` produce first. `drop` also reuses `not_on_surface` for "inside solid", where
`kindle`'s meaning is a surface within 50 mm. Scenario: a player's `regulate` (or a test's) reaches stage 2 with no
code to return. The code session invents one, or returns `bad_shape`, and `intent_result` carries a code the design
never listed.

**S7. `bodies.md::§3.3`; tile `§2.2`: gaze's integer form is ambiguous, so its wire values and digest bytes
are undefined.** §3.3 says gaze is "a unit vector" and that stage 1 canonicalises it "as tile §2.3 does `dir`", which
scales to max-norm 1000, not unit length. Tile §2.2 gives `gaze` as 3 × i16 with no scale, while `facing` says "unit
vector × 1000". The default is "equal to `facing`, horizontal", a 2-to-3-component conversion with no rule. The
`actions.yaml` gaze ceiling's unit (degrees, milliradians, a cosine) is unstated. Scenario: gaze (1000, 1000, 0)
canonicalises to (1000, 1000, 0) under the `dir` rule, or to (707, 707, 0) as a unit × 1000. The golden and the
client's eye direction disagree by whichever the code picks.

**S8. `bodies.md::§7.2`: the leak rule filters one table and leaks the same kind of state in another.**
Needs rows go only to their own session ("another body's hunger is not on the client's wire"). But the items table,
sent to every session, carries every item's `charge` and `holder`: another player's extinguisher's remaining charge,
which §7.2 itself says an NPC may learn only through a receptor. Appearance rows are sent "when `appearance_version`
moves", like `path_mm`, with no rule for a session that connects later or resyncs after an event overflow
(client_rendering §4.1's resync sends "a full `tick` state", which doesn't list appearance). Need cues (§8.2, "sent as
the cue's index") have no table or message. Scenario: a second client joins after the first body's appearance was
set at its join. `appearance_version` never moves again, and that body is drawn with no colours for the session.

**S9. `bodies.md::§5.2`, `§6.1`; tile `§3.3`: five new kinds have no caller on the shipped path, and tile §3.3
is left describing protocol v0 after the bump.** `grab`, `drop`, `posture`, `gaze` and `regulate` have no client
message ("each joins as a versioned addition"), and 5b has no NPCs. `regulate` is refused until a body declares
agent regulation, and no 5b body does. The design applies the no-caller rule to `fallen`, `breathe` and non-thermal
needs, but not to these. (The SEM 5a half's checklist already scheduled posture, gaze and the effectors for 5b, so
part of this is inherited.) Tile §3.3 is still titled "Protocol v0's client messages", `hello` still carries
`protocol: 0`, and the edited line reads "the other v1 kinds have no wire message in v0", mixing the vocabulary
version with the protocol version. Scenario: after 5b the `client.messages` contract (registered at tile §3.3) states
a hello that the v1 server refuses `bad_version`.

**S10. `sem_stimuli.md::§4.5` (edited), `§11.1`: one owner document disagrees with itself on the branch.**
§4.5 drops `breathe` as if Q3 were ruled, but keeps "an inert or failed agent breathes on a default schedule, so a
crashed NPC is still poisoned". §11.1's 5b row still lists "posture, gaze and breath intents". §4.5 still puts
posture's range "in `ActionLimits`", where `bodies.md` §6.4 says "a posture is a name … no ceiling here". Scenario:
the code session reads §11.1 (the step's build list) and ships a `breathe` kind that §4.5 and tile §3.2's marker
don't have. `intent.kinds` would then fail the contract lint only if `breathe` lands in tile §3.2's block, so the
mismatch is caught late or not at all.

## NIT

- **N1. `bodies.md::§5.1`, `§7.1`:** a held item's `pos_mm` is unstated (the hand site? the holder's feet? frozen?),
  and so are its bytes in the digest. `held` uses 0 for none, so `item_id` must start at 1; say so. The next-item
  counter is world state but not a digest member: a divergence in it shows only at the next item creation.
- **N2. `bodies.md::§6.1`:** "over 5a's v0, v1 adds the bounded pilot, the two held-thing acts and three body kinds"
  omits `move` and `move_to`, which v0's `KIND_RANK` doesn't carry either.
- **N3. `bodies.md::§7.3`:** `welcome`'s store list must carry each store's wire scale (an integer rational, §8.2)
  for `value` to be readable. Name it, and add it to step 7's "a `welcome` at the world limits fits 64 KiB" test.
- **N4. `bodies.md` status line:** O171 exists only on the unpushed `phase3/affordance-lifecycle` (PR #133). The
  draft passes `lint_standards`, but if it merges first, main cites a decision main doesn't hold. Name the merge
  order.
- **N5. `bodies.md::§4`:** the body-instance loader refuses a scar "as an unknown field". `schema.Schema` has
  `reserved` for exactly this (a key a later version takes). Use it, so the damage law's arrival is a declared
  version bump rather than a new field.
- **N6. `bodies.md::§6.4`:** "the held-thing acts are bounded by reach, so they take no ceiling". §5.3 calls
  `kindle` and `douse` held-thing acts, and `kindle` has a ceiling. This means `grab` and `drop` (body acts).
- **N7. `bodies.md::§7.3`:** "a tick past 2³² − 1 is refused … wherever a u32 tick is written" doesn't name the
  refuser (`Simulation.step`, the encoder, or the log), so the world could run on while every client is refused.

## Proposed fixes

All unverified, and none designed here. B1: a ruling on Q4 that names the carrier, the message, and per-session
versus shared encoding, before the checklist's golden item. B2: either widen the brief's file list so the owner
sections change on this branch, or hold each deferred value in `bodies.md` as **open** with its owner's section, not
as a stated member list. S2: a fixture that is `intent log` v1 with `vocabulary: 0`, so the named check is the one
that refuses.
