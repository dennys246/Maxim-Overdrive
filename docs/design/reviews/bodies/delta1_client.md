# Bodies design, delta round 1: Client and rendering

**Reader:** Client and rendering lens (`docs/code_review.md`), one independent reader. **Under review:**
`git diff origin/main..HEAD` at `953b0b7` (folds 1 and 2, O172, O173), read from the tree, not from `fold.md` or
`fold2.md`. **Checked against:** `client/addons/engine/net/` (`frame_decoder.gd`, `wire_catalogue.gd`, `wire_json.gd`,
`wire_frame.gd`), `client/tests/fixtures/wire/`, checklist "Step 5b" and "Step 8", `client_objects.md` §3.2.
**Ran:** two Godot 4.7.2 headless probes in a scratch project outside the repo (below). Per the stop rule this is the
last paper round.

**Counts (new):** 1 BLOCKER, 3 SHOULD-FIX, 4 NIT. **Round 1 statuses:** 11 fixed, 2 deferred (C-S4, C-N4), 1 open (C-N3).

## Can a typed GDScript decoder read the i16 and i32 columns? Yes (ran)

On 4.7.2, `PackedByteArray.decode_s16` / `decode_s32` read little-endian and sign-extend: bytes `00 80` → −32768,
`FF 7F` → 32767; `00 00 00 80` → −2147483648; `FF FF FF 7F` → 2147483647; `decode_u32` of `01 00 00 00` → 1. Each
returns a typed `int`, so typed GDScript needs no cast, and u32 keys fit GDScript's 64-bit `int`.
`slice().to_int32_array()` gives the same values (host order, little-endian on every target). An out-of-range offset
returns 0 with an engine error, not a refusal, so the decoder must keep `_layout`'s size check before any decode, as it
does for v0 (`size = rows × DTYPE_BYTES[dtype]`, so `DTYPE_BYTES` gains `i16: 2`, `i32: 4`). The column-major,
one-column-per-component layout fits the established pattern: `FrameDecoder` already holds each channel as a byte
slice, and consumers decode by index.

## Round 1 statuses (set by this reader, from the tree)

| Finding | Status | Evidence in the tree |
|---|---|---|
| C-B1 | fixed | bd §1 "Builds" names the `bodies` message at protocol 1 "with its Godot decoder and wire goldens"; cr §4.1's bump bullet; O172 R4. The checklist's line is weak (D1-C-S3) |
| C-B2 | fixed | cr §4.1 `bodies` row: message, `kind: bodies`, no grids, per-component columns. Its cadence is a new defect (D1-C-B1) |
| C-S1 | fixed | cr §4.1 "built per session"; bd §7.2 states the filter; cell frames stay encode-once |
| C-S2 | fixed | bd §7.2: `charge` only for the session's own held item. How the others' cells are filled is new (D1-C-S1) |
| C-S3 | fixed | cr §4.1 `welcome`: store list with unit and wire scale |
| C-S4 | deferred | reason: no cue consumer in 5b; trigger: step 8's display or slice 3, which bring the wire column (bd §1, §8.2) |
| C-S5 | fixed | bd §4: `appearance_version` starts at 1; rows sent in a session's first delivery after `welcome` and in every resync |
| C-S6 | fixed | bd §3.3: yaw and pitch in mrad relative to `facing`, held relative, so it turns with the body; tile §2.2 `gaze` 2 × i16 |
| C-S7 | fixed | cr §4.1 `welcome`: part names, postures, cylinder heights; the "sent by name" sentence is gone. The radius is still missing (D1-C-S2) |
| C-N1 | fixed | bd §3.2: 1-based into its archetype's posture list in `welcome` |
| C-N2 | fixed | bd §5.1: held `pos_mm` is the holder's; bd §5.2: `holder` is the one record, `held` derived |
| C-N3 | open | fold 1 wrote "acts by kind name" in bd §7.3; fold 2 moved the list to cr §4.1 as "item (acts, …)" and lost "by kind name" (D1-C-N1) |
| C-N4 | deferred | reason: identity, not changing state; trigger: step 8's figure (bd §4). Checklist "Step 8" has no line for it, so the trigger lives only in bd §4 |
| C-N5 | fixed | (a) bd §4: the damage law's bump adds scars to the row; (b) bd §3.3: sent on change, coalesced, never at frame rate |

---

## New findings

### D1-C-B1. BLOCKER, CONTRACT: `bodies` is sent "per tick", which the client can't read at the dial, and its pairing with `tick` is unstated

**Anchor:** `client_rendering.md::§4.1` (`bodies` row; "Events accumulate per session … a skipped tick at 20×").

**Defect.** Fold 2 made the cadence "per tick". The `tick` message beside it carries "events since the last delivery",
and DC-S4's rule assumes a delivery can skip ticks, so `tick` is per delivery and `bodies` per simulation tick: two
cadences, never said to be the same. Interpolation (cr §3.1, keyed on tick) reads positions from `bodies` and scales
and `paused` from `tick`; `path_version` is in `bodies` while `path_mm` is in `tick`. Nothing says one `bodies` goes
with each `tick` delivery at the same stamp, or in which order they go.

**Measured.** Every message carries the cell frame's self-describing header. With bd §7.1's tables at one column per
component (actors 15, pilots 8, appearance 7, items 7, needs 3: 40 arrays) and the alley's four actors, a header is
7,648 B against a 234 B payload (a script building the header as cr §4.1 describes). On 4.7.2 (this Mac, the editor
binary, 50 runs), `WireJson.parse` takes a mean of **4.45 ms** for that header alone, before `_read_header`'s checks.
"Per tick" is 20 messages a second at 1× (89 ms of parse a second, about 9% of the main thread at 60 fps, with a 4.5 ms
hitch in a 16.7 ms frame) and 400 at 20× (**1.78 s of parse per wall second**), and 3.2 MB/s per session on the wire.

**Failure scenario.** 5b's code session reads "per tick" and sends one `bodies` per `Simulation.step`. The player turns
the dial to 20×: the client parses more slowly than messages arrive, the WebSocket queue grows with no bound (events
have a 256 bound, `bodies` has none), interpolation falls further behind each second, and the drawn bodies lag the
world by an ever larger amount, at fast-forward and in the sleep presets (`realtime_lanes_coop.md` §3.4). Separately,
a `bodies` for tick T arrives with a new `path_version` while the `tick` that carries T's `path_mm` is skipped, and the
client draws a path it never received.

**What must fold (contract, not mechanism).** The cadence and the pairing: whether `bodies` is per delivery (as `tick`,
latest state wins), its stamp relative to `tick`, and the order. How to cut the header cost is D1-C-S3's mechanism.

### D1-C-S1. SHOULD-FIX, CONTRACT: a withheld `charge` has no wire value, and 0 already means something

**Anchor:** `bodies.md::§7.2` (second bullet), `bodies.md::§5.1` (`charge`: "0 with none").

**Defect.** The items table is column-major with a row per item, so every row has a `charge` cell. §7.2 withholds it
from every session but the holder's, but doesn't say what fills the cell. 0 already means "no consumable" (§5.1) and,
in practice, "spent".

**Failure scenario.** An extinguisher with full charge lies on the floor. Every session gets 0 in its row. Step 8's HUD
or hover text shows it empty; the player walks past the only working extinguisher. A sentinel (or dropping the column
for others' rows) is a value both decoders and the fixtures depend on, so it is contract.

### D1-C-S2. SHOULD-FIX, CONTRACT: `welcome` sends no archetype radius and no item radius, so the client can't draw what `grab` tests

**Anchor:** `client_rendering.md::§4.1` (`welcome` row), `bodies.md::§5.2` (`grab`: "centre within its radius plus 50
mm of the point").

**Defect.** `welcome` gains cylinder heights but not the archetype's radius (bd §3.2: "the radius is the
archetype's"), and the item list carries acts, maxima and the consumable, but not `radius_m`. The client must draw both
at sizes it holds in its own data, which is the second copy of an engine format C-S7 was about.

**Failure scenario.** The torch's `radius_m` changes in `content/items/torch.yaml`. The client still draws it at the
old size; the player clicks the drawn edge (cr §3.1, "pick a point"), the point is outside radius + 50 mm, and `grab`
is refused `no_item` on a torch the screen shows under the cursor. A body drawn narrower than its cylinder shows a gap
where the server refuses `space_taken`. Adding a key to `welcome` later is a protocol change, so it belongs in this
bump.

### D1-C-S3. SHOULD-FIX, MECHANISM (trigger: 5b's code step): the decoder's checks and the fixtures for `kind: bodies` are named nowhere

**Anchor:** `client_rendering.md::§4.1` (bump bullet), `docs/plans/checklists.md::Step 5b` (§7 item: "The carrier's
goldens follow `reviews/bodies/README.md` Q4").

**Defect.** The checklist points at a question, not the ruling (O172 R4), and names no fixture. The decoder change is
not small: `FrameDecoder._containers` refuses a frame with no `cells` grid, `_read_header` closes `kind` to `full`,
`_extension` ignores every table (none is ever "known"), and `WireFrame` has nowhere to hold one. `client_objects.md`
§3.2 lists its tables' decoder refusals; nothing lists the bodies tables'. Every v0 frame fixture carries `protocol: 0`
and is refused once both decoders move to 1.

**Failure scenario.** The code session builds the server half and a Godot decoder that accepts the happy-path golden.
No fixture tests a `posture` past its archetype's list, an `item` or `store` index past `welcome`'s, `actor_id` not
rising, a `holder` naming no row, `kind: bodies` with a grid, `kind: full` with no cells grid still refused, or i16 and
i32 at their extremes. The two decoders then disagree on the first malformed message, and the shared-manifest
guarantee doesn't cover it.

**Test to write (in "Step 5b"):** those fixtures in the shared manifest, read by `tests/test_wire.py` and
`test_wire_fixtures.gd`; the v0 frames kept as protocol-refusal fixtures; a `hello` at `protocol: 0` refused; the
check order stated once, in `grammar.py`'s docstring, as v0 does; the header's parse cost per message a B5 meter
(D1-C-B1's numbers as the baseline).

### D1-C-N1. NIT, CONTRACT: "acts by kind name" was lost in fold 2's move to cr §4.1 (reopens C-N3)

**Anchor:** `client_rendering.md::§4.1` (`welcome`: "item (acts, item maxima, …)"); origin/main's `bodies.md` §7.3.
**Scenario:** a code session sends each act as a 1-based index into no stated list, which is round 1's C-N3 again;
step 8 can't bind M2 to `douse`. One word restores it.

### D1-C-N2. NIT, CONTRACT: component names past `pos_{x,y,z}_mm` are left to analogy

**Anchor:** `client_rendering.md::§4.1` (`bodies` row).
`facing` (x, y), `gaze` (yaw, pitch), pilots' `centre_mm` and the two CIELAB triples have no stated column names, and
their units (mrad, CIELAB hundredths) aren't in the closed unit vocabulary yet. The shared fixtures will catch a
mismatch, so the cost is a red gate, not a shipped bug.

### D1-C-N3. NIT, MECHANISM (trigger: 5b's code step): a `bodies` header's `shape` has no meaning, and whether it is checked is unstated

**Anchor:** `client_rendering.md::§4.1` ("the cell frame's layout … no grids").
"The cell frame's layout" keeps `HEADER_KEYS`, so `shape` must be present. Whether it must equal `welcome`'s is
unstated; `regions_version` does matter (pilots carry `region_id`) and should keep the "ahead of its map" refusal.

### D1-C-N4. NIT: §5.1 and §5.2's cuts lost rationale, not contract

**Anchor:** `client_rendering.md::§5.1`, `§5.2`.
The option table's prose keeps the verdict, the 230,400-cell figure and the marching-cubes reason. It drops greedy
meshing's GDExtension escape and marching cubes' compute-shader route (rejected options, nothing depends on them), and
§5.2 drops the working of "108 cells" (it survives in `reviews/tile_v1/fold.md`). No contract lost.
The status line's pointer to FPH-B1–B3 is also gone; checklist "Step 6" still carries them. Both documents' word
counts fell (3,736 → 3,732; 5,233 → 5,230).

## Checked and holding

- Postures: `stand` and `crouch` differ in cylinder height, sent in `welcome`, so the client can draw them by shape,
  not colour; `fallen` waits for a producer. Held items are drawn at the holder (one record, `holder`).
- Needs reach only their own session, with unit and scale in `welcome`; no need is drawn by colour in 5b.
- The resync sends `bodies` and `tick` state, and appearance rows for every actor (bd §4), so a late guest draws
  correct colours.
- tile §3.3: `hello` at `protocol: 1`; `client.messages` unchanged, consistent with bd §5.2 ("no wire message yet").
  Scene v2's `items` is server-side. tile §2.2 recounts to 36 B (4+1+12+4+4+1+1+1+2+4+2).

- No golden screenshot is needed in 5b: the client draws actors only from snapshot fixtures, and the figure is step 8.
