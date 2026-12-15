# Bodies, held things and needs (step 5b): the composition and its contract

**Status:** step 5b's composition note, on paper (O115), 2026-12-12, round 1 of its review folded
(`reviews/bodies/fold.md`). It holds only what other modules and tests depend on; mechanisms that only running can check
are tests in `docs/plans/checklists.md` ("Step 5b"), each citing its section here. It adds no second body:
`tile_and_client.md` §2–§4 and `sem_stimuli.md` §3.1, §4.5, §7.1 and §7.3 stay the owners of what they state, edited in
place where this step changes them, and linked, never restated. Rulings it rests on: O91–O96 (the body standard), O137
(the creator is a `body_key`), O143–O146 (needs), O152–O153 (the log and its golden) and O171 (held things; recorded on
PR #133, not yet merged). **This branch merges after #133.** Lines marked **open (§14 Qn)** wait on the author's
questions below; lines marked **open (review Qn)** wait on the owner's answer to question n of
`reviews/bodies/README.md`.

**Numbers** are *measured*, *derived*, *from memory, to verify*, or `[engineering]`, as in `tile_and_client.md`.

## 1. What 5b builds, and what it doesn't

**Builds:** the actor table, body motion, the walk grids and A\* (tile §2.3); body archetypes and items as data
with their loaders (roadmap row 3b); postures with their own sites (§3); gaze (§3.3); appearance as server state
(§4); one held thing per body, grabbed and dropped, and the acts a held thing offers (§5, O171 R1); action
vocabulary v1 with `actions.yaml` v1 and the `join` and `leave` records (§6); the `Frame`'s bodies part (§7); the
need registry, with warmth (the core node) as its first need and a test-only need (§8); the SEM contract's 5b half
(`sem_stimuli.md` §3.1, §4.5, §7.1, §7.3); the efference-copy fields (tile §3.1).

**Doesn't build:** the client's figure, its gait and the key bindings (step 8, O92, O171 R3); NPCs and their
agents (`phase1/agents`); the inventory, the 1–0 bar and the sense key (declined, O171 R1); any non-thermal need
store (§8.4); cues, which come with their first consumer (§8.2); a posture with no producer (`fallen`, §3.2); a water
or agent sink for `douse` (fire's 6.2, §10); moving regions (K1, after 5b, §9); the content store (its own step
after 5b's code, O137); the save (step 9). Whether 5b builds the client's wire decoders: **open (review Q4).**

## 2. Composition

`Simulation` gains three parts, each its own type with one job; `Simulation.step` stays a short list of named
steps (`sim_core.md` §2, §3).

| Part | Holds | Changes through |
|---|---|---|
| `Bodies` (`core/body/store.py`) | the actor table, each body's motion state (held direction, path and waypoints), `last_actor_id`, and every per-body field of the `body_points` container (`sem_stimuli.md` §7.1): pose, need stores, plant inputs, effectors, accumulators, tissue | the store's writer allowlist (`sem_stimuli.md` §7.1), inside the window |
| `Items` (`core/items.py`, beside `world.py`) | the item table (§5.1), the one record of who holds what, and `next_item_id` | the applier (grab, drop, held acts), the motion step (rest, §5.2), `join` and `leave`, construction |
| `NeedRegistry` (`core/body/needs/registry.py`) | the registered needs, in **need order** (sorted by name) | construction only; frozen at the clock's start |

- **Tick placement** is `sem_stimuli.md` §4.1's: records apply (step 1); bodies move and items rest (step 2); body
  laws run (step 3): contact, tissue, then the need laws, each on ticks where `tick % cadence == 0`, in need order.
  A need law reads body laws' fields as step 3 left them this tick, and other needs' fields as held at the tick's
  start, so need order changes no result. Naming the need laws in §4.1's step 3 is §13's edit.
- **Walk grids:** one per distinct posture height among the scene's archetypes, rebuilt when topology changes them.
  `move_to` plans on its body's current posture's grid; a posture change replans a live path once, bumping
  `path_version`, else `path_state` is blocked (tile §2.3's replanning rule).
- **Layers:** `needs/` sits in `core/body` (`sem_stimuli.md` §7.3's `body-layers`), imports nothing from `stimuli`, and
  its stimulus models read its stores through the `FieldReader`, as tissue's row does. `Items` sits outside `core/body`
  and `body-protected`, so K1's law and fire's may read resting items.
- **Identity:** `actor_id` is §6.2's; a `body_key` is persistent (tile §2.1). An `item_id` is a u32 from
  `next_item_id`, starting at 1 (0 means none), assigned in the scene's item list order at construction and then in
  log order, never reused. Nothing here draws randomness.
- **Rows and state:** every table and `body_points` array is in ascending `actor_id` (bodies) or `item_id` (items)
  order, points in site-set order, and the digest, the checkpoint and the save write that order. Everything that
  decides a later tick is in `Bodies` or `Items`, so it is checkpointed and digested (§12). Each new digest member
  rehashes on a version its store's write window bumps on close, never one a writer bumps (`sim_core.md` §9's
  `field_version` pattern).

## 3. The body: archetypes, postures, sites and gaze (input 1)

### 3.1 The part-level spec is the base

The base is the part-level body spec, and a skeleton is one view of it (O91). An archetype (`content/bodies/
<name>.yaml`, an engine format with a strict loader, tile §2.1) declares its parts, each part's site sets in
body-local metres (`sem_stimuli.md` §3.1's grammar), its postures (§3.2) and its gaze range (§3.3). **Body-local
frame:** origin at the centre of the feet, x along `facing`, y to its left, z up; integer micrometres after load,
by `subcell_solids.md` §2.1's one quantum. No joint angle, bone or animation state is world state (R2 of
`body_standard_note.md`: joints live in a controller beneath the agent, never in Maxim).

### 3.2 Postures

- **A posture is world state, chosen from a closed per-archetype vocabulary.** Each posture declares its collision
  cylinder's height (the radius is the archetype's), its walking step in mm per tick, strictly less than the radius
  (the loader refuses any other, so sliding can't tunnel, tile §2.3), and every site set's positions and normals. **Every
  posture has the same site sets with the same points** (ids, count, depths, areas), so tissue's columns carry across
  a change; the loader refuses otherwise. Reach is measured from the posture's axis segment, so a body reaches the
  floor as easily as its chest: ANALOG, a Known gap entered with 5b's code.
- **v1's postures** for `human` are `stand` (tile §2.1's cylinder, 140 mm per tick) and `crouch` (height and step
  `[engineering]`, in data). **Open (§14 Q2).** Walking is motion, not a posture, and reaching is an act's moment;
  `fallen` joins with the first law that fells a body, since a posture with no producer has no caller.
- **A posture change** is `posture {name}`, applied in step 1 of its apply tick, so step 2's motion that tick uses
  the new step and height. A change to a taller cylinder that the blocked predicate refuses at the new height is
  refused `space_taken`. The actor table's `posture` is 1-based into its archetype's posture list in `welcome`.
- **The gait cycle stays visual.** The drawn limb and the felt site differ; that difference is a Known gap with its
  measured number in the commit that draws the gait (step 8, R3).
- **Grid-dependent posture outcomes get cross-tier tests** with an outcome margin (`world_model.md` §3; checklist).

### 3.3 Gaze

Gaze comes first among the drawn behaviours (O96). It is a body state: yaw and pitch from `facing`, in integer
milliradians, the actor table's `gaze` column; (0, 0) looks along `facing`. `gaze {yaw_mrad, pitch_mrad}` sets it:
stage 1 checks integers within `actions.yaml`'s gaze ceiling, stage 2 the archetype's range (`out_of_range`, never a
clamp). Held relative to `facing`, it turns with the body and never leaves the range. The `eyes` site set turns with
it, so a later sight row reads the gaze the client draws. Being egocentric, an NPC's adapter passes it unreduced.
A player's gaze is sent on change and coalesced (tile §3.4), never at frame rate (`client_rendering.md`
§3.1), with its first client message (step 8).

## 4. Appearance (input 1)

- **Appearance is body-instance world state that NPCs can perceive, owned by the server** (O93): a skin colour and
  a clothing colour, each CIELAB (D65) in integer hundredths, and a scar list. The client draws what it is sent.
- **Perceivable only through a physical channel:** appearance fields are registered not perceivable, so no stimulus
  model reads them; an NPC sees them only through sight (O159, OD-C18). Until Maxim's visual receptor exists, NPCs
  perceive no appearance (O162). The leak scan (`sem_stimuli.md` §7.4) holds this.
- **Skin tone** is drawn per NPC from a distribution the owner or the writers set for Maxim Prime's population
  (O95). It is drawn when the body is authored and stored in the body instance;
  the world never samples it, so it costs no draw from the world's generator.
- **Scars come only from damage the body lived through** (O94). The scar list has one declared writer, the first
  body damage law, and none in 5b: the body-instance format declares `scars` reserved (`schema.py`'s `reserved`),
  so an authored scar is refused and the damage law's arrival is a declared version bump, which also adds scars to
  the appearance row. A cradle's past adds scars only through that law's record (Phase 4).
- **Height and build are the archetype's in 5b;** a per-instance height waits for a body-scaling rule with its own
  cross-tier test.
- **On the wire:** `appearance_version` starts at 1 at `join` and wraps at 2¹⁶ (a client compares for inequality).
  An appearance row is sent when it moves, and for every actor in a session's first delivery after `welcome` and in
  every resync, so state carries what an event would announce (tile §4). Bodies of one archetype differ on screen
  only by colour in 5b; telling them apart some other way is step 8's (CLAUDE.md, never colour alone).

## 5. Held things (input 2, O171)

### 5.1 Items

- **An item type** is data (`content/items/<name>.yaml`, a strict loader, tile §3.2's torch among them): its
  `radius_m` (converted once at load to integer mm, rounded half to even), its mass, its **acts** (one to three held
  acts of §6.1, each with its item maximum, refused `over_item_max` past it, tile §3.2) and at most one
  **consumable**: a name, a unit from the closed unit vocabulary, a capacity and the amount each act spends. That the
  order binds to M1, M2 and shift+M1 is the author's reading of O171 R3, step 8's to settle.
- **An item instance** is a row of the item table: `item_id`, its type, `holder` (an `actor_id`, 0 when resting),
  `pos_mm` (its rest point; while held, its holder's `pos_mm`) and `charge` (its consumable's remainder, integer, in
  the type's unit; 0 with none). Instances come from the scene's items (scene v2, §13) and from an applied `join`
  whose spawn has `holding` (tile §1.3), never otherwise in 5b.
- **Items are not cells:** a resting item occupies no cell, blocks no body, conducts and burns nothing, and no NPC
  sense perceives it, since sight and touch read cells until OD-C18's renderer also reads the item table (§7.2). A
  structure object thinner than two cells (`subcell_solids.md` §2.2) doesn't hold one up. **ANALOG**, a Known gap
  entered with 5b's code, until items become objects (`kinematics.md` §7.2).

### 5.2 One held thing per body

- **The item table's `holder` is the one record of a hold;** the actor table's `held` is derived from it when the
  `Frame` is built. One writer decides who holds what, the applier, at stage 2 of a logged `grab` or `drop` (the
  lesson on holding, on PR #133; OD-C19 L2). No entity the SEM bridge builds is marked `acquirable`, so Maxim's
  acquisition path (D86, unreachable in production, OD-I14) can never decide a hold. Its release half emits
  `entity_released` for any `target` or `object` keyword on an affordance named `drop`, or `use` with a drop action,
  acquirable or not (pymaxim 1.3.5 `tool_bridge.py`, read), so no bridge affordance named `pick_up` or `drop`, and no
  `use`, carries a `target` or `object` parameter.
- **Within a tick,** `grab`, `drop` and held acts read the item table as the records before them in key order left
  it: of two `grab`s on one item, the first takes it and the second is `no_item`. Tile §2.3's tick-start rule covers
  position.
- **`grab {point_mm}`.** Stage 2, in order: the actor has a body (`no_body`); its hands are empty (`hands_full`);
  the point is within reach (`out_of_reach`); exactly one resting item has its centre within its radius plus 50 mm of
  the point, in integer mm (`no_item`; two are `ambiguous_point`).
- **`drop {point_mm}`.** Stage 2: a body; something held (`empty_handed`); the point within reach; the point not in
  a solid truth cell (`space_taken`). The applier records the drop point. The motion step (step 2) rests the item on
  the top face of the first solid truth cell below it, in integer mm rounded half to even, and re-rests every resting
  item when `topology_version` moves, so the applier writes no outcome (`sim_core.md` §5.1). A point on a cell face
  belongs to the cell on its positive side (half-open cells).
- **`leave`** drops the held item at the body's feet, to rest in step 2.
- **Neither act has a wire message yet:** each joins as a versioned addition with its first client caller (tile
  §3.3).

### 5.3 A held thing's acts

- **Every act a held thing offers is open to whoever holds it.** The world keeps no record of which acts an actor
  knows (O171 R2). Refusals are capability only: nothing held (`empty_handed`); the held item doesn't offer the act
  (`act_not_offered`); its consumable can't pay the act (`item_spent`); then the act's own checks. `kindle` keeps
  tile §3.2's `no_igniter` for both of the first two, as tile §6.2's exit variant asserts. **Open (§14 Q1):** O171
  marks "refuses no act as unknown" as the author's reading.
- **An act aimed at the world carries its point,** `point_mm`, and stage 2 derives the target as `kindle` does (tile
  §3.2). **Open (§14 Q1).** An NPC aims by percept id, egocentric, and its adapter reduces that to `point_mm`, as for
  `move` (tile §2.3; OD-C11).
- **The held acts in 5b:** the torch offers `kindle`; an extinguisher offers `douse`, its consumable the agent's
  mass. `strike` keeps v0's record until fire makes it a held act for the NPC builder (`fire_model.md` §5.4).
- **The NPC side is the agent line's:** its NPC builder (`fire_model.md` §5.4) owns each held act's tool name and
  whether it shows only while held, checking names against Maxim's drive-affinity words (lesson 62; a `douse` named
  after `fire` would steer a cold NPC to it).
- **An item's limits** are the ceiling intersected with the item's maximum (`boundaries.md` §6.1 rule 3).

## 6. Intents and records

### 6.1 Action vocabulary v1

**The list is tile §3.2's** (one owner, its marker). Over the shipped v0, v1 retires `ignite` and adds the moves,
`kindle` and the body and held kinds below. **Classes** (every kind is "any actor", `boundaries.md` §6.1; capability
is checked at stage 2): **body acts** need a body (`no_body`): the moves and the kinds §3, §5.2 and §8.2 add; **held
acts** need a body holding an item that offers them (§5.3): `kindle`, `douse`; **unconditional:** `strike`,
`imagine`.

**Params** of the kinds 5b adds, each with `target: null`, so `LogRecord`'s target becomes nullable and the record's
`schema_version` goes to 1: `posture {name}`, `gaze {yaw_mrad, pitch_mrad}`, `grab {point_mm}`, `drop {point_mm}`,
`douse {point_mm}` and `regulate {need, effector, value}`, `value` an integer at the effector's declared scale (§8.2).
The moves and the kindle keep tile §3.3's; the strike and imagine records keep v0's.

- **A kind joins when its world effect exists,** so step 8 and `phase1/agents` add callers with no vocabulary bump. In
  5b, tests are the only callers of the body kinds. `breathe` has no world effect until the air need (§8.3), and
  `fallen` no producer. **Said plainly:** each intake act (`drink`, `eat`) is a new kind: a vocabulary bump that
  refuses every older log by version, a rank and a gate row.
- **`regulate`** is refused `no_regulation` at stage 2 until a body declares agent regulation; no 5b body does, so
  warmth's stand-in controller sets the effectors. What an NPC's receipt says of it: **open (review Q3).**
- **The bridge:** 5b removes the shipped bridge's `ignite` and `extinguish` affordances (`fire_model.md` §5.4: both
  leave), with their tests; NPCs reach v1's kinds through `phase1/agents`.
- **A v0 log is refused by its vocabulary**, never migrated (DC-S5). The test reads a fixture at `intent log` v1
  whose only difference from a valid header is `vocabulary: 0`, and asserts the refusal names `vocabulary` (plant:
  delete the check, and it goes red); `Header.read` checks the format version first, so the v0 golden stays as the
  format-version refusal fixture. K1's `shift` is v2 (`kinematics.md` §3.4).
- **Ranks** (`boundaries.md` §6.2, §13): posture and gaze 20 with the moves; grab, drop and regulate 30 with the
  acts. So a crouch and a step in one tick step crouched, and an actor's own act in its `leave` tick is `no_body`.
- **Stage 1** checks types, canonical forms and the ceiling; every new kind gets a gate-registry row, every rejection
  path a test and a Hypothesis "never crashes" property (checklist).

### 6.2 `join` and `leave`

- **Neither is an intent record.** They are `boundaries.md` §6.1's network-lane kinds, ranked 0, with no `seq` and
  no `apply_us`: a line sits in the ordering key at `(apply_tick, 0, 0, actor_id, 0)`, so a tick's joins and leaves
  apply in `actor_id` order.
- **A `join` line** carries `apply_tick`, `actor_id`, the `body_key`, the archetype's name, the spawn's name, the
  body instance's typed content inline (appearance, initial stores, the regulation flag), so replay needs no instance
  file and a cradle-built body needs none, and the binding table or null (`sem_stimuli.md` §3.2). The held item comes
  from the spawn's `holding` in the digested scene, not from the line.
- **`actor_id`:** the host stamps `last_actor_id + 1` at the door, in its network lane's arrival order, before the
  line is logged. Replay reads the id and never assigns one, so nothing is circular. Ids start at 1 (0 means none)
  and are never reused in a log's lineage, segments included: a rejoin is a new `actor_id` with the same `body_key`,
  so its `seq` restarts with no `(actor_id, seq)` collision. Stage 2 refuses an id not above the world's
  `last_actor_id` (`duplicate_id`).
- **A refused join** (no spawn for its archetype, or its spawn's clearance fails, tile §1.3) is logged with its code,
  consumes its `actor_id`, and creates no body and no item.
- **A `leave` line** carries `apply_tick` and `actor_id`; it frees the body, drops its held thing (§5.2) and frees
  what `sem_stimuli.md` §4.5's table says. A `leave` for an actor with no body is `no_body`.
- Provenance's creator is the `join`'s `body_key` (O137).
- **Efference copy:** bodies-part events and pilot rows carry `cause = (actor_id, seq)`; `invocation` stays
  `boundaries.md` §6.2's (tile §3.1).

### 6.3 Refusal codes 5b appends

`hands_full`, `no_item`, `empty_handed`, `act_not_offered`, `item_spent` and `no_regulation`, appended to
`refusals.py` with their stages; their check order is §5's and §6.1's. 5b is also the first producer of every
reserved code tile §3.4 gives the moves, `kindle`, `grab` and `drop`, whose class strings move from step 6 to 5b where
they name step 6. The generated table (`generated/refusals.md`) is the vocabulary's owner.

### 6.4 `data/world/actions.yaml` v1

Tile §3.2 owns its keys. `regulate`'s ceilings are its effectors' ranges, declared in each need file (§8.2) and read
into `ActionLimits` at construction, so a new effector edits no `actions.yaml`; each is intersected at stage 2 with
the body's capability (`boundaries.md` §6.1 rule 3). A posture is a name, and `grab` and `drop` are bounded by
reach, so they take no ceiling.

## 7. The `Frame`'s bodies part and the wire

### 7.1 Tables

The bodies part (tile §4) holds four per-tick tables, column-major, integer keys, no strings: the actor and pilots
tables (tile §2.2, their owner) and two this design owns:
- **items:** `item_id` (u32), `item` (u8, 1-based into `welcome`'s item list), `pos_mm` (3 × i32), `holder` (u32),
  `charge` (i32): 25 B a row;
- **needs:** `actor_id` (u32), `store` (u16, 1-based into `welcome`'s store list), `value` (i32, at the store's wire
  scale): 10 B a row.

An appearance row (`actor_id`, skin and clothing colour as 3 × i16 each, 16 B) is sent by §4's rule. Which message
carries the tables, at what cadence, in which encoding: **open (review Q4).**

### 7.2 Leak rules

- **Perceivers read the `Frame`, never the wire** (tile §4), and none reads the needs table, `charge` or appearance
  directly: an NPC's adapter reads its own body only through bound rows, and others' only through physical channels
  (sight, O159). A held thing's state reaches an NPC only through a row at a receptor, such as its weight at the
  hand's skin points (§10). A leak scan plants each read (checklist).
- **A session receives needs rows and `charge` for its own actor and its held item only.** Another body's hunger or
  extinguisher is not on the client's wire; if a game shows it, it comes from what that client's body could perceive.
  How a shared encoding carries per-session rows: **open (review Q4).**
- **The item table is an input** OD-C18's server-side renderer must read, so items are seen once sight exists.

### 7.3 Versions

- **Protocol:** the bodies tables' dtypes (`i16`, `i32`, TP11) and the bump: **open (review Q4).**
- **A tick past 2³² − 1:** `Simulation.step` refuses to advance past it (TP11; about 13.6 years of ticks), so no u32
  tick field overflows.
- `welcome` gains, all 1-based: per archetype its parts' names and its postures (name and cylinder height); per item
  type its acts by kind name, each act's item maximum, and its consumable's unit and capacity; the store list, each
  store with its unit and wire scale.

## 8. Needs: one registry, each need added, never edited (input 6)

### 8.1 What a need is

A need is a **physical store in the body**, never a feeling: glycogen in grams, a water deficit in litres, the core
node's temperature. Feeling it is Maxim's transduction (`sem_stimuli.md` §1's leak tests); the world owns the store,
its sources and sinks, and every plant coupling between needs (lesson 62). Each need is one file,
`data/needs/<name>.yaml`, with its own format version, registered by name. The registry holds body stores: a store
that is not a need (a toxic `dose`) registers the same way. **Warmth is the first need:** its store is
`sem_stimuli.md` §3.1's core node, a temperature in kelvin (float64), and its row `core_temperature`. Bounds are
physical impossibility only, so the core is free: it rises beside a fire and falls in the cold until shivering
saturates, and viability (hypothermia, death) is a later law's outcome, never a bound.

### 8.2 The interface a need plugs into

A need file declares:
- **stores**, one or more: a name, a unit from the closed unit vocabulary, a site set (`body` for a whole-body store,
  or a declared one), physical bounds, an initial value per archetype that a body instance may override (its
  cradle's past), and a wire scale as an integer rational, or none (never sent). A law owns what happens at a bound
  (a sink stops at an empty store); a value outside the bounds after a law step is an engine error and fails loudly;
- **a law**, by registered name and version: a module in `core/body/needs/` with a cadence in ticks. **Reads**, each
  declared: its own stores; registered fields of body laws (tissue's skin temperatures) and of other needs (held at
  the tick's start, §2); cell fields at its sites as reductions over a declared volume in metres through the
  `FieldReader`, never a cell; effector fields. A law at cadence N reads a per-tick input as its integral over the N
  ticks, from a declared accumulator its writer adds to each tick and the law reads and resets. **Writes:** its own
  stores, and declared exchange fields, each with one writer and one reader that resets it, ledgered
  antisymmetrically and booked when it lands (`sim_core.md` §5.1's `contact_exchange`). An exchange into cells is
  deposited over a declared volume in metres by overlap, summed over bodies in `(actor_id, point)` order
  (`boundaries.md` §6.2). The `linear` law (a constant rate per store, from data) needs no module. Each law ships a
  closed-form test, and a cross-grid test when it reads or writes cells;
- **effectors**: the commands an agent sets (a name, unit, range and wire scale), carried by `regulate` keyed by
  registered need and effector names (§6.1), their ranges the ceiling (§6.4). Until an agent drives them, the need's
  ANALOG stand-in controller sets them (`sem_stimuli.md` §3.1). Adding an effector edits no vocabulary;
- **plant inputs**: named per-body fields its law reads, default 1, written only by couplings;
- **bands**: named ranges over a store, each with a hysteresis margin, for the player's cues only (slice 3 §3.5); an
  NPC gets none, its thresholds being Maxim's. Cues are built with their first consumer (step 8's display or slice 3),
  with their wire column, decided each tick in the simulation lane, their state world state (tile §4's dial rule).

**A coupling** is its own file, `data/needs/couplings/<name>.yaml`, naming its law, the stores it reads and the plant
input it writes. **It writes plant inputs only, never an effector or anything that scales one:** shivering and the
metabolic draw are the controller's `metabolic_rate` (`sem_stimuli.md` §3.1), and the energy a body burns follows
from that effector, which the energy law reads, so cold raises hunger through the controller's output with no
coupling. A coupling is plant physics, such as dehydration capping the sweat the plant can deliver below what
`sweat_rate` commands. Adding a need, or a coupling into an existing plant input, edits no other need. **Said
plainly:** a coupling into a plant input a law doesn't yet read is an edit to that law, versioned, which moves its
lanes (`sem_stimuli.md` §5).

**Warmth through the interface:** one store, the core; effectors `skin_blood_flow`, `sweat_rate` and
`metabolic_rate`; its module holds the stand-in controller. Its law adds the metabolic source, reads tissue's skin
temperatures and its own core, applies perfusion to the core, and writes it per skin point to `perfusion_exchange`,
which tissue reads and resets on its next step. So each store has one writer, and perfusion is computed once.

**Every consumer iterates the registry and names no need:** the body law step (§2), the needs table and `welcome`'s
store list (§7), the header (one entry per need and coupling file by name, version and digest, §13), the tick
digest (§12), the checkpoint and save, and the stimulus models (each declares the stores it reads, the one
statement of that relation). A literal need, store or effector name outside its file, its module and tests is a
lint failure (`sem_stimuli.md` §7.4's "no central switch"). How stores enter the field registry: **open (review
Q2).**

### 8.3 Checked against the two cut needs

- **Nutrients** (several stores, deficits over weeks): one need with several stores, each its own unit and bounds;
  a law at a long cadence whose draw is `metabolic_rate`'s accumulator, so the watts warmth gains and the grams lost
  share one ledger; float64 stores, wire-scaled to i32. It fits. **What doesn't fit is time:** stepping a week at
  slice 1's about 1 ms per tick takes about 100 minutes (*derived*), and O146's rests step every tick. So a
  weeks-long deficit enters play mostly as a body instance's initial stores. Eating is an intake act (§6.1).
- **Air** (gas exchange with a lag): stores for lung and blood gas; a per-tick law reading the air at `nostrils` and
  `mouth` as reductions over a declared volume, and writing a declared exchange deposited over a declared volume, so
  an exhalation doesn't scale with 1/dx³ (20 mL of CO₂ in one cell is 0.25% at 0.2 m and 16% at 0.05 m, *derived*);
  the lag is a store. Breathing is autonomic: a default rhythm for every body that an agent's command only overrides,
  ANALOG until Maxim has a respiratory drive, so `breathe` joins with this law. It fits, given gas fields (Phase 2).

### 8.4 What 5b builds

The registry, warmth through it, the `linear` law and a test-only need from a fixture file. **No game need beyond
warmth:** slice 3 is parked (O144), its server is its own copy, and an engine store with no consumer has no caller.
Its test: a test-only need registered from data reaches the needs table and `welcome`, the header, the tick digest
and replay, bit-identical, runs past its store's depletion, and planting its name in a consumer turns the lint red
(checklist).

## 9. What K1 reads from 5b (input 4)

K1 (`kinematics.md` §7.1) reads: the actor table's `pos_mm` and `posture`; each posture's cylinder in micrometres
(§3.2), for "a body inside the swept box or standing on the region's top face" (`kinematics.md` §3.3); reach from
the posture's axis segment (`kinematics.md` §3.2); `no_body` for a bodiless actor; vocabulary v1 as v2's base and
its ranks (§6.1); and the item table, outside `body-protected` (§2). Resting items are not cells (§5.1), so a slid
door passes through one, and the motion step re-rests them when K1 changes topology (§5.2); K1 states anything
further it does with items in its swept box.

## 10. Slice 1's four findings (input 3)

- **A player `douse`:** engine contract here: an extinguisher is an item type whose act is `douse` with a
  consumable (§5.3). Its key is step 8's (O171 R3). **Said plainly:** `douse` today removes a heat source; at 6.1b the
  sources go, and until 6.2's water sink a `douse` is applied and fruitless (`torch_pilot.md` §9.4, a Known gap). So
  the player can put out a 5b-era sphere fire, then, from 6.1b to 6.2, nothing. **Open (§14 Q5).**
- **A voice that sees its affordances and its last action's result (lesson 46):** the agent line's. The world's half
  for a player is here: a refusal names its cause (`item_spent`, §6.3) in `intent_result`, and an act's result is
  state. For an NPC, whether self-state refusals reach it: **open (review Q3).**
- **Hysteresis on the vendor's flee:** declined for 5b. Flight is a decision, and its threshold is Maxim's
  (`sem_stimuli.md` §1); for slice 2's scripted actors it is slice 2's. The world's own banded outputs, the player's
  cues, carry hysteresis (§8.2).
- **More than one extinguisher charge:** game data, the extinguisher's capacity; the engine contract is the
  per-instance consumable (§5.1).

## 11. Bars, by kind

- **Verification** (now, never waiting on Maxim):
  - **The core node's transient:** a test body with one skin node, fixed ambient and fixed effectors, against the
    two-node system's closed form (a sum of two exponentials), with the law's step refined apart from the 0.1 s tick
    through `simcore.verify`, and a cadence-N law integrating N ticks. The bar is the scheme's error: for a
    first-order step Δt, |error| ≤ (Δt/2)·∫|T″| dt, with T″ from the closed form, and observed order 1 under
    refinement; a higher-order scheme states its own term before measuring. *Derived* for an illustrative body (core
    231.7 kJ/K, skin 13.3 kJ/K, perfusion 20 W/K, surface 30 W/K; time constants 264 s and 19,500 s) over 600 s:
    backward Euler at 0.1 s errs 6.3 × 10⁻⁴ K against a bound of 1.5 × 10⁻³ K, order 1 from 0.4 s to 0.05 s, while a
    10× capacity error moves the core 2.2 K and a cadence-5 law stepping one tick 5.0 K; neither moves the
    steady state.
  - Body radiation against a fixed point source and a clamped two-capacity box (DPH-S4); each posture's
    grid-dependent outcomes across grids with an outcome margin (checklist); a dropped item's rest height across
    grids within the cell it rests on (§5.2); each need law's closed form (§8.2). Bars are derived from each
    scheme's error at the spacing, written before measuring (CLAUDE.md, B30).
- **Property tests** (invariants, not a bar kind): every per-tick step passes the blocked predicate; stage 1 never
  crashes.
- **Validation** (a miss ships as a Known gap): tile §2.1's walk speed, emissivity and heat store, the last as the
  body's total capacity (the core plus its skin columns), and `sem_stimuli.md` §3.1's per-point convection and basal
  80 W, each against cited data at build.
- **Perception and learning:** none in 5b, which has no NPC; the agent line carries them.
- **Determinism** (not a bar kind): replay from construction equals every tick with bodies, items and needs; need
  order forward and reversed is bit-identical; the `Frame`'s actor table at tick T is identical at 1×, at 20× and
  under a wire stall (tile §4).
- **Performance:** bodies, A\* and need laws per tick, and the bodies tables' bytes, as B5 meters on the alley
  fixture, measured at 5b's code.

## 12. What 5b breaks in the replay golden

- **The vocabulary:** 6c's golden (`tests/fixtures/replay/v0/`) is in v0 and stays committed as the format-version
  refusal fixture (§6.1); 5b records `v1/` on CI's Linux image (O152, O153).
- **The record:** `schema_version` 1, with a nullable `target` (§6.1).
- **The log format:** `join` and `leave` lines are new line kinds, so `intent log` bumps to v1, refusing v0 by
  version.
- **The tick digest,** scheme `sha256/raw-2`: after `sim_core.md` §9's members come the actor table with each
  body's motion state and `last_actor_id`, the `body_points` fields in field-registry order, and the item table with
  `next_item_id`, rows as §2 orders them.
- **The header's world part:** the scene format (v2, items), `actions.yaml` v1, the protocol (review Q4), the
  `registry` digest (new `body_points` fields), the content list (item types, need and coupling files) and the laws
  (body and need laws by name and version).
- More ticks publish a `Frame` (tile §4), which breaks no digest: the digest is taken every tick.
5b's commit names each break, as `sim_core.md` §12 asks; goldens change only on a recorded change.

## 13. Revisions this design requires, in their owner sections

Edited on this branch: `tile_and_client.md` §2.2, §2.3, §3.1–§3.3, §4; `sem_stimuli.md` §3.1, §4.5, §7.1 (the
need laws as store writers) and §7.3 (`body-layers` gains `needs`); `checklists.md` "Step 5b"; `roadmap.md` row 5b.
The rest are outside this design's files, and whether they move on this branch is **open (review Q1)**:
- `boundaries.md` §6.2: §6.1's ranks and the nullable `target`; §6.3: the item types, the need and coupling files,
  and the body and need laws by name and version in the refused world part; §6.4: rows for the need laws, `Items`'
  writers and the motion step's rest.
- `sim_core.md` §2: the composition row for `Bodies`, `Items` and `NeedRegistry`; §9: §12's members, scheme, row
  order and checkpoint; §14: vocabulary v1, record v1 and `intent log` v1.
- `tile_and_client.md` §1.3: scene v2's item placements (type, `at_m`, in list order), so an extinguisher can lie in
  the alley; v1 is refused by version, as v0 was.
- `client_rendering.md` §4.1: the carrier, dtypes and `welcome`'s additions (§7.3; review Q4).
- `sem_stimuli.md` §4.1: step 3 names the need laws after contact and tissue; §11.1's 5b row drops breath.
- `refusals.py`'s class strings (§6.3), in 5b's code.

## 14. Open questions for the owner

These are the author's from the draft; the review's four are `reviews/bodies/README.md`'s.
- **Q1. O171's author's readings.** (a) An act aimed at the world carries `point_mm`: recommend yes, since no client
  message may name a region or actor. (b) The world refuses no act as unknown: recommend yes; refusals stay
  capability. (c) NPCs and `move_to`: recommend that no NPC body declares `move_to` until it plans over places the NPC
  knows (OD-C17, O163); NPCs walk with `move` (OD-C11).
- **Q2. Postures.** Recommend v1 = `stand` and `crouch`; `fallen` with its first producer.
- **Q3. `breathe` out of v1.** Recommend yes (§6.1, §8.3).
- **Q4.** Folded into review Q4.
- **Q5. A player who can't put fires out from 6.1b to Phase 2.** Recommend accepting it as the Known gap it is,
  unless slice 2 or step 8's exit script needs a working `douse`; then 6.2's water sink is pulled forward, a fire
  step's decision.
