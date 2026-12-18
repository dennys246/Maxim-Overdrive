## Architecture: fold status of round 1 at a1b591d (read from the tree, not from fold.md)

Reader: an independent Architecture reader, 2026-12-18, neither fire_solid's author nor 6.0b's builder. I read the 18
A rows in `reviews/fire_solid/architecture.md` (verbatim round 1) and checked each against `fire_solid.md` as it
stands at a1b591d (revised since the fold by chemistry v1, the validity floor and S0), `subcell_solids.md` §2.3, §4.3,
§7, §12, `torch_pilot.md` §3, `client_objects.md` §3, `boundaries.md` §2.2, `generation_harness.md` §6, the plans
`6_0b_fuel_objects.md`, `6_1_solid.md`, `6_1b_torch_pilot.md`, `9_save_v0.md`, `checklists.md` ("Step 6", "Step 9"),
`roadmap.md` (Phase 1 step rows, Phase 2), `known_gaps/`, and the code: `core/applier.py`, `core/damage/strike.py`,
`core/grid.py`, `core/imagination.py`, `core/intents.py`, `core/fields.py`, `core/schema.py`, `core/chemistry.py`,
`host/intent_log.py`. For chemistry I also read draft PR #175 (`origin/phase1/validity-floor`, 291f337) with
`git show`. O208 is cited as CS-S6, a660b28 (the text read as a draft, unchanged). I ran `scripts/lint_contracts.py` (exit 0), a delta-1 id
sweep of `fire_solid.md` §7 against every id in `reviews/fire_model/delta1_*.md` (every id present, ranges included),
and an AST count of `grid.CellStore`'s public methods (12). The fold's "Where answered" column was used only as a
pointer; one of its claims (A-B1's) is false of the tree.

### Status table

| Id | Status | Evidence |
|---|---|---|
| A-B1 | open | **The fold's claim is false:** no document refuses acts on a `fuel_only_region`. `subcell_solids.md` §12 (S0, applied) dropped that code: "acts reach a region's cell parts only until S3 … so `fuel_only_region` never ships". The readings half is fixed (`fire_solid.md` §2: `Frame.reading` and `region_parts` refuse an object-only region, never 0.0; §6 pins `QUANTITIES` and the affordances). The act half is not. §2's `_check_region` row now *widens* the gate ("a region with a live object isn't gone", `subcell_solids.md` §4.3). `Region.solid` is "True when imagined" (`imagination.requests` names the region with `solid=True`). "Reaches only a region's cell parts, with no new code" is not what the code does: `damage/strike.py::loss` masks by `grid.solid` alone, not by region, and `applier._ignite` places a source at the footprint centroid. The failure scenario is below. |
| A-B2 | fixed | §0 gives the order: 6.0a before 6c's first golden (#114 merged 2026-12-07, 6c #120 on 2026-12-11), 6.0b after 5b, 6.1 after 6.0b. Everything 6.0 leaned on now exists: the registry (`core/fields.py`, the reserved `fuel_*` tables), the tick, the header naming the data files (`host/intent_log.py` `content`), and the digest. §5.5 hands the save to step 9 and tests rebuild digest against running digest instead. The roadmap's step 6 row is revised (`roadmap.md` step 6 and the next-steps rows). The step-9 hand-off has a gap (N1 below). |
| A-S1 | open | The design text answers the finding. §3.1 cites tile 6a and `open_air_loss`, corrects the plume (a new law 6.2 may design), says the rule is permanent for Phase 1 with three costs and numbers, and specifies the air-cell guard. 6.0b's plan carries the guard (item 2). **Left:** §3.1 says the Known gap is "recorded … in 6.0b's commit", but `6_0b_fuel_objects.md` "Files you may touch" allows only "the known gap named in item 3" under `docs/known_gaps/`. No gap file exists today (`no-convection-or-radiation.md` names neither objects nor these costs). As planned, 6.0b ships the ambient rule without its Known gap, or breaks its brief to write it. |
| A-S2 | open | The contact half is fixed. §3.2 couples contact through a 25 mm skin sized in metres, with §6's closed form and straddle rows, and 6.0b item 2 carries it. **Left:** the cell 6a and the skin on structural faces are given to "step 6 under the 6.2 design" (§3.2; §7 row "D-S3 (every structural face)"). The 6.2 design has no plan, and the roadmap moved rungs 6.2–6.4 to Phase 2 (`roadmap.md` "Moved from Phase 1 by the fire fallback"). That Phase 2 text, the checklists and `known_gaps/` don't name D-S3 or 6a on structural faces. The only trace is the superseded step-6 list (`checklists.md` "6a open-air loss, 6b a 1 mm surface skin"). Structural cells stay insulated (`heat.py`) and no carried row owns the fix. |
| A-S3 | fixed | §1.1: a separate `FuelStore`, a world-level window composing both stores with one owner and one rollback, and each table copied on its first write in a window (costs measured). §7 Placement: `core/fuel.py` (layer 3), the composed window in `world.py`/`applier.py` (layer 6). The premise has grown stronger: `CellStore` now has 12 public methods (AST count), at the tripwire. |
| A-S4 | deferred | §7 Placement now gives every container and law a layer and module, among them: `fuel_catalogue.py`/`chemistry.py`/`limits.py` (layer 1), `fuel_geometry.py` (2), `fuel.py` (3), `solid.py` and `coupling.py` (4), scene and spec (5a), the composed window and `FuelFrame` (6), loaders (7a), and the cone harness in `tests/fire/`. Migration registry: `schema.Format.migrations`. Save split: no save in 6.0–6.1 (§5.5). `holds_fuel` is built with its first consumer (§1.3). **Only the ledger (§5.4) has no module.** That is a mechanism. 6.0b's plan item 7 carries "the digest and ledger (§5.4)". Trigger: 6.0b's review, which must find the ledger's home named. |
| A-S5 | fixed | §7 now lists every delta-1 id. I checked each id in `reviews/fire_model/delta1_*.md` against §7's table and found all present, ranges included: D-S1 (§0, §5.1), D-S2 (torch §9), D-S3 (6.2), D-S8/S9/S10 (6.2), D-S11 (§5.2), D-N2/N3 (fire_model's next revision), D-N5 (§0), NS6 (§6), N-S3–N-S7, NB2, NS3–NS5, NS7. Whether the named owners are carried is a separate matter (A-S2, N2). |
| A-S6 | fixed | Spec v1 now has callers on `main`. The `imagine` intent's stage 2 is `applier._imagine` (6b, #112), under the imagination budget (#158), as a logged record. `generation_harness.md` §2 enters generated specs "only as `imagine` records", and content identity needs spec v1's `Format` (`checklists.md` "Content identity", line 524). §5.2 states that the caller is thin. Variant joint checks: `FuelCatalogue` `joint_loading` (`fuel_catalogue.py`). |
| A-S7 | fixed | The snapshot is out of 6.0–6.1 (§5.6: step 7 builds the fuel view with the encoder; f64 in the core). The wire form is owned by `client_objects.md` §3, accepted 2026-11-22: f16/f32 dtypes, per-kind tables and a residue-fraction column for char. The u8 °C defect is gone. |
| A-S8 | fixed | One mass truth: §1.1 says node densities hold the mass and inventories are a `bincount`, never stored. §5.5 replaces "sums to the recipe's mass" with conservation (initial = Σ node mass + `removed_kg`). `contact` is "rebuilt on load, never read". Name maps for `recipe_id` and `region_id` are remapped by name, and recipe ids come from the files (§5.1). The contract is fixed. Its carriage into step 9 is not (N1). |
| A-S9 | fixed | §1.1 `segments` holds per-part area, `ignited` and node offset, with no front column. §1.2: a segment flips whole at flash; partial transfer is 6.2's. |
| A-S10 | fixed | §4.2: one rate law (n-step Arrhenius); law (a) dropped. The format carries the form and the RAMP schema: `core/chemistry.py` (Arrhenius `A`, `E`, `n` fields; `ramps` as `MapOf(Nested(RAMP))`). This holds on main a1b591d (chemistry v1) and on #175 291f337 (chemistry v2). |
| A-N1 | fixed | §5.1: "the log header records these files as boundaries §6.3 says". The header exists (`host/intent_log.py`, the `content` entries). |
| A-N2 | fixed | The registry exists: `schema.Format.migrations` ("the registry the checklist names"). §5.1: no migration for `core.yaml`. §5.2: the scene gets a bump and refusal (repo-only), and spec v0 is migrated. |
| A-N3 | fixed | §4.2 drops law (a). No threshold law exists in `chemistry.py` on main or on #175. |
| A-N4 | fixed | §3.2 "Frequency": §6 checks it on the floor scene; §6's coupling-frequency row is a slab on the floor. |
| A-N5 | fixed | §1.1 "Geometry per kind" (rod, slab; `bed` adds its own columns); `client_objects.md` §3.2 has a table per kind. |
| A-N6 | fixed | §5.1: FDS outputs and MaCFP data are listed with source and licence first. `6_1_solid.md` item 5 carries it for FDS outputs (B8). MaCFP validation data falls under the same §5.1 line and CLAUDE.md's asset rule; item 6 doesn't repeat it. |

**Counts:** fixed 13 (A-B2, A-S3, A-S5–A-S10, A-N1–A-N6), deferred 1 (A-S4), open 3 (A-B1, A-S1, A-S2), rejected 0.

### A-B1's failure scenario (the open BLOCKER)

A scene holds a concrete floor. A spec v1 `imagine` (or a scene `fuel:` entry whose region is named solid) places a
slab, region `plank`, on it. Under §2 as written, `strike plank` passes `_check_region`, because the region has a live
object and so is not gone. `_on_region` accepts the plank's centroid. `damage.strike.loss` then spends the strike's
energy on every solid cell in the Gaussian, which is the floor under the plank. The floor craters, the plank is
untouched, and the outcome is `success`. Until 6.1b retires `ignite`, `ignite plank` puts a source at the centroid, and
`Deposit` heats the floor or falls back to air (`fires-don-t-consume-fuel…`).

These acts reach the applier through logged intents, tests and, from step 7, the client. NPCs can't send them,
because `region_parts` refuses the region. The plan doesn't catch it: 6.0b's plan lists "acts on objects" as not
its own and has no item to refuse or mask acts on object-only regions.

### New findings

**N1. SHOULD-FIX. `docs/plans/next_steps/9_save_v0.md` (scope) and `checklists.md` "Step 9" don't carry
`fire_solid.md` §5.5.** §5.5 says "6.0–6.1 builds no save. Step 9 takes" and lists: the `FuelStore` tables and
`pending`, the counter, name maps for `recipe_id`/`region_id`, offset and node-rule checks, and the conservation rule.
Step 9's brief and checklist name the pilots, the actor table and "every index column (`archetype`, `posture`,
`material`)". They never name fire_solid §5.5. Item 1's "every member `sim_core.md` §9 lists at your base" catches the
tables only if 6.0b adds them to §9, which 6.0b's brief permits but doesn't require.

Failure: step 9 ships a save with no `recipe_id` name map. A later added recipe file then renumbers recipes in an old
save, which is A-S8's original scenario, now with the contract written and unread. Or step 9 ships without §5.5's
conservation and offset checks, so a forged save's node table is accepted. Proposed fix (unverified): step 9's brief
cites fire_solid §5.5 as a scope item.

**N2. NIT. `fire_solid.md` §3.2 and §7 say "step 6 under the 6.2 design".** The roadmap has moved rungs 6.2–6.4 to
Phase 2. "Step 6" in §3.2 tells a reader the owner is in Phase 1. This is the text half of A-S2's open status.

**Note (not a finding):** `fire_solid.md` §4.2 and §5.1 already describe chemistry v2 and the validity floor (O197).
`main`'s `data/materials/chemistry.yaml` is `version: 1` with `t_cut_k` cutoffs. The design is ahead of the code
until #175 merges; every row above holds either way.
