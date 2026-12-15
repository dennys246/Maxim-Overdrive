# Bodies design, round 1: Client and rendering

**Reader:** Client and rendering lens (`docs/code_review.md`), one independent reader. **Under review:** the draft
tree `e87537639327b9aa76667bcf4e1d69b44b520fe1` against `91120b1` (`docs/design/bodies.md` new; in-place edits to
`tile_and_client.md`, `sem_stimuli.md`, `fire_model.md`, `checklists.md`, `roadmap.md`). **Checked against:**
`client_rendering.md` §3, §3.1, §4.1–§4.3, §7; `client/addons/engine/net/` (`frame_decoder.gd`, `wire_catalogue.gd`,
`net_session.gd`, `wire_fields.gd`); `client/tests/fixtures/wire/` and its manifest; `src/simcore/protocol/`
(`grammar.py`, `catalogue.py`, `messages.py`); checklist "Step 7"; TP11; O171 read from
`phase3/affordance-lifecycle` (read-only).

**Counts:** 2 BLOCKER, 7 SHOULD-FIX, 5 NIT.

What holds up: the client computes nothing that feeds back. Posture, gaze, grab, drop and the held acts all enter as
intents with stage-2 checks on the server; cues are decided by the server with hysteresis (§8.2); the gait stays
visual with its divergence named as a Known gap (§3.2); O171 R3's binding change is left to step 8, as O171 asks. The
byte counts check out: the actor table is still 38 B (4+1+12+4+6+1+2+2+4+2; the old one was also 38), items 25 B,
needs 10 B, an appearance row 16 B. CIELAB in hundredths fits i16 (L* 0..10000, a*/b* about ±12800).

---

## BLOCKER

### C-B1. Protocol v1 is a 5b deliverable, but the client's half of it is unassigned, so 5b leaves the shipped client unable to connect

**Anchor:** `bodies.md::§7.3 Versions`, `bodies.md::§13`, `checklists.md::Step 5b` (the §7 item).

**Defect.** §7.3 commits 5b to protocol v1 (new dtypes `i16`, `i32`; TP11's bump), §7.1 to four new typed tables
whose column descriptions join the catalogue, and `welcome` to new lists. The client mirrors every one of these by
hand: `NetSession.PROTOCOL` = `FrameDecoder.PROTOCOL` = 0; `WireCatalogue.DTYPES` and `DTYPE_BYTES` list only
`u8 u16 u32 f16 f32`; `NetSession._on_welcome` refuses any `catalogue_hash` other than
`WireCatalogue.catalogue_hash(WireCatalogue.v0())` with `bad_version`; `test_wire_fixtures.gd` reads the same
manifest as `tests/test_wire.py`. The design names no client change. §13 lists `client_rendering.md` §4.1's edit,
but only as a document edit, and the checklist's §7 item says "round-trip with golden fixtures at protocol v1"
without saying the Godot decoder is held to them. The brief scopes the client's *figure* to step 8, not its
decoders, and the design's "Doesn't build" line ("the client's figure, its gait and the key bindings") leaves the
decoders in neither list.

**Failure scenario.** 5b's code session bumps `messages.PROTOCOL` to 1 and adds `i32` to `catalogue.DTYPES`. Either
(a) it regenerates the manifest (`scripts/wire_fixtures.py`), and `test_wire_fixtures.gd` goes red in the gate's
Godot step on work its brief never scoped; or (b) it doesn't, and the shared-fixture guarantee ("both decoders read
one manifest", checklist Step 7) silently stops covering the bodies tables. Either way, once 5b merges, the shipped
Godot client meets a v1 `welcome` and ends the session `bad_version` (`test_net_session.gd` already pins
`{"protocol": 1}` → `bad_version`). The client can't reach any world from 5b's merge until some later step updates
it, and no step is named. That is a broken shipped path, and nothing tracks it.

**Fix (unverified).** Name the decoder twin's v1 work as a 5b deliverable (`PROTOCOL`, the dtypes, the catalogue
copy, fixtures for each new table and for `i16` and `i32` edge values, refused by both decoders in one order), or
name the step that does it and accept, as a recorded decision, that the client can't connect until then.

### C-B2. The bodies tables have no message to travel in: the frame grammar can't carry them at tick rate, and `tick` is JSON, built after 5b

**Anchor:** `bodies.md::§7.1 Tables`, `bodies.md::§7.3 Versions` (and §14 Q4), `tile_and_client.md::§4`.

**Defect.** §7.3 says "the bodies tables travel as typed tables (`client_rendering.md` §4.1, 'Tables have typed
columns')", and Q4 recommends "typed binary tables per TP11", but neither names the message that carries them. The
only typed-table carrier is the binary cell frame, and it can't do the job:
- **cadence:** cell frames go "only when the cells' version or `fuel_version` changes, at most `snapshot_hz`"
  (§4.1), so at most 2 Hz, while bodies move every tick (20 Hz at 1×, more at a higher dial);
- **grammar:** a frame with no `cells` grid is refused (`grammar.py` check 5; `FrameDecoder._containers`, "frame: no
  cells grid"; fixture `no_cells_grid.bin`), and `kind` is closed to `full` (`delta_kind.bin` is refused), so a
  bodies-only binary message is a new `kind`. That is a protocol change the design doesn't state;
- **vector columns:** a channel is one dtype per row (`size = rows × DTYPE_BYTES[dtype]`, `_layout`), and there is
  no component count, so `pos_mm` (3 × i32), `facing` (2 × i16), `gaze` (3 × i16) and the appearance colours have to
  become one channel per component. The fuel tables' precedent presumably does this, but §7.1 states the columns as
  vectors, and the names a client reads are contract.

The other carrier, `tick`, is "JSON with integer columns only" (§4.1). The Step 7 checklist still lists "`tick` as
JSON with integer columns (DC-S9)" as remaining work, and step 7's trigger is "6c and 5b", so step 7 comes after
5b. §7.3 sees the contradiction and defers it ("one of them is edited at step 7"). But 5b is the step that ships the
tables, the dtypes and the bump (TP11; checklist "The pilots table brings the wire's `i32` dtype, a protocol bump").

**Failure scenario.** 5b's code session must encode the actor, pilots, items and needs tables plus appearance rows
for the client, and the design gives it three shapes, none of them stated: (1) put them in the cell frame, where
bodies then update at 2 Hz and interpolation (`client_rendering.md` §3.1, 100 ms buffer keyed on tick) has nothing
to interpolate between; (2) invent a binary `kind` with no `cells` grid, a grammar change nobody reviewed, which
both decoders refuse today; (3) wait for step 7's JSON `tick`, in which case TP11's `i32` dtype and the bump do
nothing in 5b, and §7.3 is wrong. Step 7 then builds `tick` from a checklist row that still says JSON. The client
decoder, step 7 and the B5 byte meter (§11) all depend on this choice, so it is contract (CLAUDE.md, "A design
document holds the contract"), and here it is open with no owner ruling scheduled before code.

**Fix (unverified).** State the carrier (message, `kind`, cadence, per-component column names) in the owner section
(`client_rendering.md` §4.1, through §13's list) before 5b's code. Q4 should ask the owner about the carrier, not only
about the encoding.

---

## SHOULD-FIX

### C-S1. The needs table is per session, but §4.1 encodes a frame once and shares it across sessions

**Anchor:** `bodies.md::§7.2 Leak rules` ("A session receives needs rows for its own actor only").

**Defect.** `client_rendering.md` §4.1 says "each frame is encoded once per published tick, shared across sessions,
arrays read-only". If the needs table rides the shared message (C-B2's carrier), §7.2's filter can't hold; if it
rides a per-session message, the design doesn't say so, or what that costs in encoding.
**Failure scenario.** The code session puts the needs table in the shared bodies message to keep encode-once. Each
client (O155's multiplayer, or a guest) then receives every body's core temperature. The checklist's planted test
("send another's, and the test goes red") only catches this if it asserts on the bytes a second session receives,
which nothing requires it to do.

### C-S2. `charge` goes to every session, against §7.2's own rule for hidden body state

**Anchor:** `bodies.md::§7.1` (items `charge`), `bodies.md::§7.2`.

**Defect.** §7.2 keeps another body's needs off the client's wire ("if a game shows it, it comes from what that
client's body could perceive"), but the items table sends every item's `charge` to every session, including items
another actor holds. An extinguisher's remaining agent is no more perceivable than another body's hunger.
**Failure scenario.** In a two-player session (O155), player A's client reads player B's extinguisher `charge` = 0,
a fact A's body could only learn by watching B try. A modified client shows it. That is exactly the leak §7.2 rules
out for needs.

### C-S3. A needs row's `value` has no scale the client can read

**Anchor:** `bodies.md::§7.1` (needs `value`, "at the store's declared scale"), `bodies.md::§7.3` (`welcome`'s
store list), `bodies.md::§8.2` (wire scale).

**Defect.** The catalogue gives one `scale` per channel (`WireCatalogue.channel`), but `value` carries a different
scale on each row, chosen by `store`. §7.3 says `welcome` gains "the store list" but not each store's unit and wire
scale (§8.2 declares both in the need file).
**Failure scenario.** The client gets `store` = 1, `value` = 310150 and can't tell whether that is mK, hundredths of
a kelvin or something else. A step 8 HUD then hard-codes warmth's scale, which is exactly the central need name the
§8.2 lint forbids, moved to the client where no lint sees it.

### C-S4. Player cues have no wire column

**Anchor:** `bodies.md::§8.2` ("cues … decided by the server and sent as the cue's index"), `bodies.md::§7.1`.

**Defect.** §8.2 sends cues as an index, but none of §7.1's four tables has a cue column, and `welcome`'s additions
(§7.3) don't include cue names.
**Failure scenario.** Step 8 needs a "cold" cue. With no column it computes bands from `value` on the client, with
or without hysteresis. That isn't feedback, but it contradicts "decided by the server", and two clients can then
disagree about which band a player is in.

### C-S5. An appearance row sent only "when `appearance_version` moves" never reaches a session that joins later

**Anchor:** `bodies.md::§4` (last bullet), `bodies.md::§7.1` (appearance row).

**Defect.** The row is on-change, modelled on `path_mm`, and isn't a per-tick table. Nothing says it is sent for
every actor in the first delivery after `welcome`, on reconnect, or in §4.1's overflow resync ("the server sends a
full `tick` state"). The appearance row isn't in that state. And no initial version is stated, so a body that joins
with version 0 and never changes may never send one at all.
**Failure scenario.** A guest connects after the alley's NPCs have joined. No actor's `appearance_version` moves for
the rest of the session, so the guest draws every body with default colours, while the host draws them correctly.
§4.1's own rule ("state tables carry everything an event announces, so a skipped tick at 20× loses nothing") doesn't
hold for this row.

### C-S6. The gaze vector's wire scale and normalisation contradict each other, and gaze can leave its range without an intent

**Anchor:** `bodies.md::§3.3 Gaze`, `tile_and_client.md::§2.2` (`gaze` row).

**Defect.** (a) §3.3 calls gaze "a unit vector", but stage 1 canonicalises it "as tile §2.3 does `dir`", which
scales to max |component| = 1000 (an L∞ form: (1000, 1000) is canonical), not to unit length. The `gaze` row cites
§3.3 and gives no scale, while `facing` says "unit vector × 1000". (b) Gaze is in world axes and checked against
`facing` only at stage 2 of a `gaze` intent. `facing` then changes with movement, and nothing re-checks gaze or
resets it.
**Failure scenario.** (a) The client gets gaze (1000, 1000, 0) and draws it raw or normalised, depending on which
sentence step 8 believes, and a sight row and the drawn head disagree by 41% in magnitude. (b) A player gazes 80°
left, then walks the other way. `facing` turns 180°, gaze stays put in world axes, and the actor table now carries a
gaze about 100° from facing, past any archetype's range. The client draws a head turned past the neck, from state the
server holds.

### C-S7. The client is told the part tree comes "by name", but nothing sends it, and posture heights aren't sent

**Anchor:** `bodies.md::§3.1` ("The client draws whatever view it likes of a part tree it is sent by name"),
`bodies.md::§7.3` (`welcome`'s additions).

**Defect.** `welcome` gains posture names but no parts and no posture cylinder heights. So "sent by name" can only
mean that the client holds its own copy of `content/bodies/<name>.yaml`'s parts. That is a second statement of an
engine format in client data, and it isn't stated as such.
**Failure scenario.** Step 8 copies the parts and crouch height into client data. Later the archetype's crouch
height changes in `content/bodies/`. The server refuses a stand under a low solid while the drawn figure clears it,
or the drawn crouched head pokes through a ceiling the server says it fits under. §3.2's Known gap covers only the
gait, not posture heights or parts.

---

## NIT

### C-N1. `posture` (u8) doesn't say which list it indexes, or from what base

**Anchor:** `tile_and_client.md::§2.2` (`posture` row), `bodies.md::§7.3`.
Postures are per archetype; §7.3 says `welcome`'s lists are 1-based, but the column cites only §3.2. A client could
index a global list or the actor's archetype's list. **Scenario:** a second archetype with a different posture order
draws the wrong figure.

### C-N2. Item `pos_mm` while held is unstated

**Anchor:** `bodies.md::§7.1` (items).
Items carry `pos_mm` always, and `holder` when held, but the value of `pos_mm` while held (the last rest point, the
body's feet, 0) isn't given. **Scenario:** a client that draws every row at `pos_mm` draws a held torch lying where
it was grabbed. Also, `held` (actor table) and `holder` (items) state one fact twice; say which is authoritative for
drawing.

### C-N3. `welcome` lists an item's acts "by 1-based index" into no stated list

**Anchor:** `bodies.md::§7.3` (last bullet).
Acts are intent kinds (§5.1), and `welcome` has no intent-kind list. **Scenario:** step 8 can't map an item's act 2
to `douse` to send it on M2 (O171 R3). Probably names are meant; say so.

### C-N4. Appearance tells bodies apart by colour alone in 5b

**Anchor:** `bodies.md::§4` ("Height and build are the archetype's in 5b").
Two bodies of one archetype differ on screen only by skin and clothing colour. Appearance is identity, not changing
state, so the "never colour alone" rule may not strictly apply. Still, a player told to find "the vendor in the red
coat" among same-archetype NPCs can't do it without colour vision. Step 8 should know this is its problem.

### C-N5. The appearance row has no room for scars, and the gaze send rule is left entirely to step 8

**Anchor:** `bodies.md::§4`, `bodies.md::§3.3`.
(a) Scars are part of appearance (§4), but the row carries only two colours, so the first scar law needs a format
bump nobody has scheduled. (b) Gaze is world state an NPC will see, and a player's gaze will naturally follow the
mouse. `client_rendering.md` §3.1 forbids intents "at frame rate", so the contract should say gaze is sent on change,
coalesced (`coalesced`, tile §3.4), before step 8 picks a send rate.

---

## Method

I read the draft tree's diff in full, `bodies.md` whole, and `client_rendering.md` §3–§4. I read the Godot net
decoders and `src/simcore/protocol/` for the frame grammar's checks, the dtype set, the `PROTOCOL` constants and the
catalogue-hash refusal in `welcome`. I listed `client/tests/fixtures/wire/` (no server `tick` fixture exists; only
`welcome.json`) and confirmed `test_wire_fixtures.gd` and `tests/test_wire.py` share the manifest. I read checklist
"Step 7" for `tick`'s status, TP11's record, and O171 by `git show`. I recomputed every table's bytes by hand. I ran
no Godot or pytest, since nothing here is built: each scenario is derived from the shipped code named, not run.
