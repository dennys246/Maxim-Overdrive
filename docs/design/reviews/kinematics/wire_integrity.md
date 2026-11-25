# Kinematics design review: Wire integrity (round 1, `kinematics.md` at b5cf8e0)

## Summary

I traced every value the design adds, from the code that produces it to every reader: the scene, the limits, stage 1,
stage 2, the log, the digest, the save, the snapshot, the refusal codes, the membrane and the slice. Three contract
gaps block the build:

- **W1:** `shift` lands on a log vocabulary and versions the design doesn't name.
- **W2:** the movable data has no carrier from the scene to the applier. The slice skips `from_scene` entirely.
- **W3:** a move as specified heals craters and loses per-cell state that other readers depend on (`original_material`,
  destroyed cells, the masks of named air regions).

There are also several SHOULD-FIX gaps:

- The snapshot's "pose in mm" has no carrier, no version and no reader.
- The quantization of `by_m` is left open, and a refusal at stage 2 would then disagree with stage 1.
- The new refusal codes have no class row in tile §3.4.
- The membrane takes in `shift` even though §8 says it doesn't change.
- The slice's own fire code reads positions that a move never updates.

## Values: producer → readers → gap

| Value | Producer | Readers | Gap |
|---|---|---|---|
| `movable` block (`poses`, `travel_m`, `max_step_m`) | scene schema (`scene.py:273-285`) | applier stage 2, scene-build overlap check, save | no path from `Scene.build` to `World` (W2); where the block sits in the schema and how its version works are unresolved (W11) |
| `pose_um` | applier/Topology `Shift` | digest, save, snapshot | the digest position is unassigned (W9); the snapshot has no carrier (W4); the save silently defaults it (W12) |
| `by_m` → `by_um` | stage 1 `parse_action` | log `params`, applier `check` (re-run), `Outcome.params` echo | rounding rule, sign and where the ceiling is checked are unspecified (W5) |
| `to` (pose name) | stage 1 | applier, log | no name schema; it is the first string param (W14); `max_step_m` interaction unspecified (W17) |
| `shift_max_m` | `data/world/actions.yaml` | stage 1, stage 2 re-check | format v0 → ? collides with 5b's planned v1 (W11) |
| record kind `shift`, `kind_rank` 30 | `RECORD_KIND_OF`, `KIND_RANK` | log reader, ordering key | vocabulary v0 vs v1, log version, owner sections not amended (W1) |
| `not_movable`, `out_of_travel`, stage-2 `out_of_range`, `space_taken` | applier | `intent_result`, log, agent text | no tile §3.4 class rows; `out_of_range` changes class (W6) |
| moved footprint and centroid | `Shift` | applier reach/centroid, imagination overlap, digest member 4, slice strike reach | "authored" semantics change silently (W9, W16) |
| moved cells (material, original_material, integrity, temperature, masks) | `Shift` | reductions, frames, snapshot, slice body collision | only temperature and integrity are carried (W3) |
| `fire:<region>` `point_m` | applier | deposit cache, digest member 2 | carried; the slice's own fire model does not follow it (W8) |
| pilot `centre_m` | 6.1b | deposit | not moved (W15) |
| `shift` as an affordance | `AFFORDANCE_OF` (required by `applier.py:71-72`) | `bridge.execute` label and `parse_action` | reachable through the membrane despite §8 (W7) |

## BLOCKER

**W1 (§3.2, §7, §6.1): `shift` lands on a log vocabulary and a log version that the design doesn't name.**
- **Defect:** §3.2 says `shift` "joins vocabulary v1's closed list". But K1 lands after 5a's PR 4b (§6.1), and 4b's logs
  carry vocabulary **v0** (`sim_core.md` §14: `ignite`, `strike`, `douse`; `intents.py:122`). v1 ships with 5b
  (`tile_and_client.md` §3.2), whose trigger is also 4b merged (`roadmap.md:86`). So K1 may land before or after 5b, and
  the design says neither.
- **Format:** the intent log is held by others (`sim_core.md` §14, version 0), and adding a kind to a closed list is a
  format change. The §7 table has no row for the log's version or the header's vocabulary version (`boundaries.md` §6.3,
  "Every version: vocabulary").
- **Owners not amended:** `intent.kinds` is owned by tile §3.2 (marker at `tile_and_client.md:194`), and `kind_rank` by
  `boundaries.md` §6.2 (`:443-447`, which lists the 30-rank kinds by name). The design says these sections own the
  values, but never says they change. `KIND_RANK`'s comment (`intents.py:126-128`) has a kind join "with its payload
  type". The `Shift` payload type isn't specified as a member of `Action`, `RECORD_KIND_OF` and `AFFORDANCE_OF`.
- **Failure scenario:** K1 lands after 5b. Logs written before K1 and after it both say vocabulary v1, but the closed
  lists differ. A build from before K1 then refuses a bug report carrying `shift` as `unknown_kind`, never by version,
  and the header's vocabulary version no longer identifies the vocabulary. If K1 lands before 5b, `shift` silently
  widens v0, which 4b's golden fixtures pin.

**W2 (§2.1, §4.1, §7): the movable data has no carrier from the scene to the applier.**
- **Defect:** §4.1 paints the new pose "from its authored primitives translated by the pose", and stage 2 checks
  `travel_m`, named poses and `max_step_m`. None of these reaches the applier today:
  - `Scene.build` returns only a `MaterialGrid` (`scene.py:343-359`).
  - `World` is built from the grid and the limits (`simulation.py:125`).
  - A `Region` holds `cells`, `footprint` and `solid` only (`grid.py:55-62`), and the primitives are dropped after
    construction.
- **Not specified:** which module holds the movable table at runtime (`World`? `Region`? a keyed table in the field
  registry?), its type, and how a load rebuilds it (step 9).
- **Failure scenario:** the slice builds `World(scene.build(...))` and then `Simulation(world, ...)` directly
  (`spikes/slice/slice_server/sim.py:52-53`), never `Simulation.from_scene`. An implementation that threads the
  movable block through `from_scene` gives the slice a world with no movable regions. Every `use` on the door is then
  refused `not_movable`, which the slice turns into a crash (W8). This is a contract between modules, so by CLAUDE.md
  ("A design document holds the contract") it belongs in the design.

**W3 (§4, §4.2): what a move carries leaves out per-cell state that other code produces and reads.**
- **Defect:** §4 lists cells, temperature, integrity, heat sources, footprint and centroid. It leaves out:
  - **Destroyed cells.** `destroy` sets `material` to air and integrity to 0, but leaves `original_material` solid
    (`grid.py:430-438`). Repainting "from its authored primitives" sets material, `original_material` and integrity 1 on
    every cell (`grid.py:399-403`), so every crater is healed. The remapped integrity is then a number on a solid cell
    that used to be air.
  - **`original_material`.** It isn't stated whether the vacated cells keep it solid (as `destroy` would leave them) or
    become air.
  - **Named air regions.** A paint takes cells from every earlier region (`_take_cells`, `grid.py:266-284`). A door
    sliding into a named doorway or room permanently removes those cells from that air region's mask, and the vacated
    cells rejoin no region.
  - **`region_id`.** Its future u16 array (`sim_core.md` §7; the `region` channel, `client_rendering.md` §4.2) has no
    rule for a move.
- **Failure scenario:** an NPC shoots a hole through the sliding door, so `breached` = 1 (`reductions.py:20-35` reads
  `original_material` and `material`). The player opens the door. The door's cells are repainted whole: `breached`
  reads 0, the `crack` channel shows only the remapped integrity, and the hole is gone in the client and to every
  sensor. Meanwhile the `doorway` air region's `temperature_mean` is now taken over fewer cells, and a replay agrees,
  so no test notices.

## SHOULD-FIX

**W4 (§7, the Snapshot row): "the region's pose in mm" has no carrier, no version and no reader.**
- **Defect:** the client draws cells. The channels are `material region crack temperature_c` (marker
  `client_rendering.md:111`; `catalogue.py:86`), and a moved region already appears as moved cells in the next cell
  frame. The design doesn't say where a pose would travel: a new `tick` field, a cell-frame table (§4.1: an optional one
  bumps the registry, a required one bumps the protocol), or the `regions` message. It doesn't give the version bump
  either, or say whether the client draws cells or the pose.
- **Failure scenario:** a client that applies the pose to the cells of the region it is drawing shows the door
  translated twice. A client that ignores the pose sees the door jump at the cell-frame cadence (cells change only on a
  version change, at most `snapshot_hz`), and the pose has no reader.
- **Also:** "as it gets every position" (§2.2) is false: the frame header's geometry is in µm (`cell_size_um`,
  `origin_um`, `client_rendering.md:83`).

**W5 (§3.1, §7): the quantization of `by_m` is left open, so stage 1 and stage 2 can disagree.**
- **Defect:** "stage 1 quantizes once", but the design doesn't say how. The two existing rules differ:
  - `whole_micrometres` refuses any value that isn't a whole micrometre, and refuses negatives and zero
    (`geometry.py:18-28`). A translation is signed, so it can't be used.
  - `to_mm` rounds half to even (`scene.py:217-221`).
- **Defect:** the design doesn't say whether the `shift_max_m` length check reads the float `by_m` or the integer
  `by_um`. The applier re-runs `action.check(limits)` at stage 2 on the typed action (`applier.py:73`), and the typed
  action carries `by_um`.
- **Defect:** `Outcome.params` is `asdict(action)` (`applier.py:71`), so a caller that sent `by_m` gets back `by_um` in
  another unit.
- **Failure scenario:** a `by_m` whose float length equals `shift_max_m` passes stage 1. Rounding each component up by
  half a micrometre puts the integer length over the ceiling, so stage 2 refuses it `out_of_range` and logs a refusal
  that tile §3.4 classes as stage 1 and unlogged (W6). A replay that re-quantizes from metres can't exist, because the
  log carries only `by_um`, but a reader that re-checks in metres would disagree with the live run.

**W6 (§3.1, §7, the refusal codes row): codes are added and re-classed without amending their owner.**
- **Defect:** `refusal.codes` is owned by tile §3.4 (marker `tile_and_client.md:246`), which classes each code by
  stage, reply and logging. The design:
  - appends `not_movable` and `out_of_travel` with no row;
  - produces `out_of_range` at stage 2 for `max_step_m`, where tile §3.4 has it at stage 1 and unlogged;
  - produces `space_taken`, which isn't among tile §3.4's codes at all, at stage 2 of an intent.
- **Failure scenario:** step 7's writer follows tile §3.4 and doesn't log `out_of_range`. A stage-2 refusal depends on
  world state, and `boundaries.md` §6.2 logs refused intents for exactly that reason. A replay then differs from the
  live run at the first door refused for its step size.

**W7 (§8): the membrane does change, and `shift` reaches it.**
- **Defect:** `Applier.apply` raises `TypeError` for any type not in `AFFORDANCE_OF` (`applier.py:71-72`), so `Shift`
  must join that table, whose docstring says it names "each action's affordance, as Maxim's tool and a client's intent
  name it" (`intents.py:89`).
- **Defect:** `StructureModulator.execute` labels any `AFFORDANCE_OF` value as its own and parses any name
  `parse_action` knows (`bridge.py:176-178`). Nothing in the membrane checks that the affordance is advertised
  (`bridge.py:137-157`). The advertised-affordance gate belongs to Maxim, on its orchestrator path (pymaxim 1.3.3
  `maxim/simulation/tools.py:817-829`, read). Any other path that calls `execute` directly bypasses it.
- **Defect:** "every reading built from a region in metres follows it (`frames.Frame.reading`)" is not a claim about
  any existing reading. `QUANTITIES` holds integrity, the two temperatures and breached, all of them cell reductions
  (`frames.py:33-35`, `146-158`). No footprint or centroid reaches an NPC.
- **Failure scenario:** an NPC tool path that calls `execute("shift", {"by_m": [0, 1, 0]})` opens the door, though K1
  ships "no NPC affordance", and the bridge's tests, which enumerate `AFFORDANCE_OF`, now count `shift` as one of the
  structure's affordances.

**W8 (§9): on the slice's shipped path, two of its readers don't see a move.**
- **Defect:** `Sim._run_engine_tick` raises `RuntimeError` on any refusal ("a refusal is a bug",
  `sim.py:112-124`). `shift` has refusals that depend on the world (`space_taken`, `out_of_travel`), which the slice
  can't pre-check unless it copies the stage-2 rules.
- **Defect:** the slice's `Fire` takes each fuel's bounds and centroid from `scene.primitives` at construction
  (`sim.py:277-292`). Its spread uses `fuel.centroid` and `fuel.bounds` (`fire.py:107-112`, `175-182`).
- **Defect:** `Sim.digest` hashes the sources' `power_w` only, not `point_m` (`sim.py:267`).
- **Failure scenario:** the player drags the burning dumpster off the wall. The engine moves `fire:dumpster`, but the
  slice's spread model keeps radiating from the old centroid and lights the crate by the wall. The move that was meant
  to prove "tested in the slice" proves the opposite. A blocked door crashes the server tick.

**W9 (§7, the digest row; §4.1): the digest member and footprint semantics change without the owner's edit.**
- **Defect:** `sim_core.md` §9 owns the member order. The design adds "each movable region's `pose_um`" without saying
  where it goes. An empty member still hashes its name, dtype and shape (`torch_pilot.md` §2 states this for pilots),
  so every tick digest changes, even for scenes with no movable region. That is a recorded break under `sim_core.md`
  §12, which the design doesn't record.
- **Defect:** member 4 hashes "the footprint's scene digest", and §7 says "`Region` keeps its authored footprint". After
  a shift the footprint is the present one (§4.1). Hashing both the moved footprint and `pose_um` double-counts, and
  hashing the authored footprint makes `Region.footprint` disagree with its digest.
- **Failure scenario:** K1's PR regenerates the 4b goldens as a side effect, with no recorded break, and the next
  digest mismatch can't be told apart from a real divergence.

**W10 (§2.1, §3.3, §4.2): the shapes §2.1 allows don't match what the scene can produce and the rules can handle.**
- **Defect:** "a union of axis-aligned boxes" has no producer. One primitive is one region, and a second primitive with
  the same name is refused `name_taken` (`grid.py:393-394`). Only imagined objects make multi-primitive regions
  (`imagination.py:157`), and they have no `movable` block.
- **Defect:** "a single primitive" admits a cylinder, but the sweep (§3.3) and the remap (§4.2) are written for boxes
  only.
- **Failure scenario:** an author writes the dumpster as two named boxes and gets `name_taken`. An author marks a
  cylinder bollard `movable`, and stage 2 has no sweep rule for it.

**W11 (§7, the Scene and Action limits rows): format versions.**
- **Defect:** the scene is repo-only. `Format` refuses migrations for it (`schema.py:424-426`) and reads exactly one
  version (`:444-446`). "A version bump; older scenes read unchanged" can't both be true: v1 is refused by version
  unless every scene file is bumped.
- **Defect:** the design doesn't say whether `movable` sits on the primitive or in a top-level map. The primitive schema
  is shared with imagined specs (`primitives_from_data`, `scene.py:207-210`), so putting it on the primitive puts it in
  the `imagine` vocabulary.
- **Defect:** `actions.yaml` is v0 (`limits.py:23`). A `shift` section is a schema change, so the version must go up,
  and tile §3.2 already claims "`actions.yaml` v1" for `kindle`.
- **Defect:** `shift_max_m` doesn't follow the section convention (`SECTIONS`, `limits.py:14-21`).
- **Failure scenario:** K1 and 5b each ship an "actions v1" with different schemas, and whichever merges second has
  fixtures that the other branch's reader refuses for the fields, not the version.

**W17 (§2.1, §3.1): the `to` path and `max_step_m` contradict each other.**
- **Defect:** `to` toggles between named poses. The door's poses are 1.0 m apart, and §2.1 sets `max_step_m` so that
  "nothing teleports". The design doesn't say whether `to` is held to `max_step_m`. Stage 1 can't check `to` against
  `shift_max_m`, because it has no world to resolve the name in.
- **Failure scenario:** with `max_step_m` = 0.2 m the slice's door can never open by `to: open`. With `to` exempt, the
  ceiling is a dead check for every toggle.

## NIT

**W12 (§7, the Save row): a silent default.** "A save without it is at the authored pose" is a default in a format
held by others. A save missing `pose_um` is corrupt or older and should be refused, or migrated by a named migration.
Save v0 isn't built yet, so the field can simply be required.

**W13 (§0, §6.1, §9): cited sources aren't in the tree.** `reviews/slice2/rulings.md` and `plans/slice2.md` aren't on
this branch (`kinematics.md:5-6`). The plan is on another branch (25fae2a). Three claims rest on "its plan says so".

**W14 (§3.1): `to` is the first action parameter that is a string.** `parse_action`'s contract is "names to numbers,
lists or None" (`intents.py:106-108`). The pose name's schema (Identity? `REGION_NAME`? bounded length?) and its echo
in `Outcome.params` are unspecified.

**W15 (§4.5): pilots aren't moved.** `pilot.fields` carries `region_id` and `centre_m` (`torch_pilot.md` §2). §4.5
moves only `fire:<region>`. This is harmless while cell-region pilots take no deposit (face 255), and becomes live
at K2.

**W16 (§4.5): a docstring stops being true.** "At the region's authored centroid (`applier._ignite`)": after a shift,
`_centroid_m` returns the moved centroid, and its docstring ("the authored centroid, so it doesn't move with the grid
spacing", `applier.py:85-87`) and `Region`'s ("the authored shape", `grid.py:56-58`) are no longer true.

## What I checked

- **Code:** `scene.py`, `schema.py`, `geometry.py`, `grid.py`, `topology.py`, `intents.py`, `applier.py`,
  `limits.py`, `refusals.py`, `frames.py`, `reductions.py`, `simulation.py`, `digest.py`, `protocol/encoding.py`,
  `protocol/catalogue.py`, `adapters/sem/bridge.py`, the slice's `sim.py`, `fire.py` and `reach.py`, and
  `data/world/actions.yaml`.
- **Designs:** tile §3.2–§3.4, `client_rendering.md` §4.1–§4.2, `boundaries.md` §6.1–§6.3, `sim_core.md` §5.1, §7,
  §9, §12 and §14, `torch_pilot.md` §2, `contracts.md`, and the roadmap rows for 5a, 5b and 7.
- **Maxim:** pymaxim 1.3.3's `simulation/tools.py`, read for the affordance gate.
- **Verification:** no fixes are proposed, so none was run. Every claim about the code above is a reading of the tree
  at b5cf8e0.
