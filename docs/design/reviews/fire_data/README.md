# Step 6.0a's review: fire's data files, loaders and catalogue

The step's brief is `docs/plans/next_steps/6_0a_fire_data.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/fire-data` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity, Trust boundary (every loader is a gate) and Physics and resolution (the
chemistry's units). Each reads independently; their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## The owner's rulings before code (2026-12-07)

- **`chemistry.yaml` ships empty.** Every candidate value is tagged "from memory" (tile §5.1); a value enters `data/`
  only with a primary source read. The format, loader and refusals are tested on synthetic Apache fixtures
  (`tests/fixtures/fire/`).
- **Chemistry carries the provenance.** `schema.Field` gains `units` and `provenance`; `core.yaml` stays v0 with
  none (fire_solid §5.1 keeps it unchanged).
- **The closure checks split off.** fire_model §9.1's atom balance, Hess solve, net-heat cycles, transitions and the
  RAMP schema go to chemistry v1, before 6.1; v0 reserves their keys.

## What the author flags for the reviewers

- **Deviations from the brief and the design, each a choice to check:**
  - **Two modules, not one.** fire_solid §7 places the chemistry types, recipes and `FuelCatalogue` in
    `core/chemistry.py`; the brief allows "a new chemistry and recipe types module". They are `core/chemistry.py` (the
    chemistry file) and `core/fuel_catalogue.py` (recipes and the cross-file catalogue), because one module would pass
    the 500-line limit and the two change for different reasons. fire_solid §7 still names one module: it is outside
    the files this step may touch, so it is an open item.
  - **Thermal properties deferred with the RAMPs.** Components carry id, density and composition only; `conductivity_w_mk`,
    `specific_heat_j_kgk`, `emissivity` and `absorption_coefficient_per_m` are reserved keys for chemistry v1, since k(T)
    and c(T) are RAMPs (fire_solid §4.1). The owner's split named the RAMP schema, not the thermal properties.
  - **Admitted kinds are the kinds with ranges.** The design lists "admitted kinds" and "geometry ranges" apart; the
    recipe has one `kinds:` mapping, and a kind is admitted when it has ranges, so the two can't disagree.
  - **Retention caps wait for v1.** `joint_loading` checks loadings against the void and the bulk density at every
    corner; a melt's retention cap needs the liquid density that transitions bring.
  - **A non-finite variant bound** is refused by its field's own rule (`not_finite`) before the catalogue's
    `variant_bounds` sees it; the design listed it under `variant_bounds`.
  - **Retired ids** (components, species and recipes) are listed in `chemistry.yaml` under `retired:`, by the name they
    had: a retired recipe has no file to list itself in.
- **One file outside the brief's list:** `pyproject.toml`, whose membrane contract must name every core module outside
  the membrane's surface (`tests/test_tooling_config.py` holds it to that), so the two new modules join it. The
  skip-layer contract leaves them out: the file gates build them, as they build `materials` and `limits`.
- **Guards proved by deletion** (each check removed in turn, `PYTHONDONTWRITEBYTECODE=1`, the file restored): all six
  catalogue checks, chemistry's three, the yields sum, the provenance field, the void below 1, the slab floor and the
  walk's next-float probe each turned a test red.
- **New tolerances, with their derivations in the code:** `SUM_TOLERANCE` (1e-12, fire_model §9.1's own number) and
  the bulk density's (round 1 had a flat 1e-6; the folds replaced it with `bulk_tolerance`, below).
- **A generator fix in the format walk.** `Real.bad` probed `hi + 1.0`, which is `hi` itself past 2⁵³: a 1e40 bound
  (the Arrhenius `a_per_s`) was never probed past its edge. It now probes the next float past each bound, which
  tightens the probe for every existing format too. Found by the walk failing on the new chemistry format.
- **The fuel tables are reserved in the registry** (`fields.py`): container `fuel table`, no writers, `reserved=True`.
  Every reader takes `cell_fields()`, so none allocates, publishes or digests them.
- **No shipped caller beyond the data tests.** `data.fuel_catalogue()` builds the shipped (empty) catalogue; 6.0b is
  its first engine caller. The brief scopes 6.0a to data and gates.
- **Stage 1b.** Its scorer pins `data_sha256` over `core.yaml` and `actions.yaml` only, which this step doesn't touch,
  but the `src/` changes move its `src_tree` (`spikes/specgen1b/provenance.py`), so from this merge it scores from its
  recorded commit. Its session and the owner are told before the first push.

## Round 1 (a22a9fe): 0 BLOCKER, 21 SHOULD-FIX, 30 NIT

Reports: `round1_executor.md`, `round1_architecture.md`, `round1_wire_integrity.md`, `round1_trust_boundary.md`,
`round1_physics.md`. The author's fold is below; the delta round's reviewers set each status (O25).

**The owner's rulings on round 1 (2026-12-07):** A-S4 rejected: retired recipe ids stay in `chemistry.yaml`, since
retiring a recipe deletes its file, which already moves the recipe-set digest 6c's header records. A-S7: fire_solid
§7's placement cell is corrected here, outside the brief's list.

| Finding | Author's fold |
|---|---|
| E-S1, P1 | a loading a variant sets must be written at its default (`variant_bounds`, field `loadings`); test |
| E-S2 | the 1.01 m rod test: 51 segments refused at 50 |
| E-S3, W-S2 | fire's v0 goldens are standalone and non-empty, with the never-edit header, held to values written in `test_the_committed_fire_v0_files_still_load`, not to shipped files |
| A-S1 | `schema._with_provenance` is idempotent: a schema rebuilt from a cited schema's fields is equal; test |
| A-S2 | the provenance record (`Citation`, the tags) moves to `chemistry.PROVENANCE`, built with `converters.Choice`; `Field.provenance` is that record's schema, so `schema.py` holds no fire vocabulary and `_Tag` is gone |
| A-S3 | yields are cited; fire_solid §5.1 now lists exactly which fields are cited, and says composition is cited from v1 |
| A-S4 | rejected by the owner (above) |
| A-S5 | `Chemistry._names_once` compares under `entity_key`, within and across components and species; test |
| A-S6 | `Variant`, and `Recipe.variant_specs`, `strip_length_m`, `max_nodes_per_part`: the one place each mapping is read |
| A-S7 | §7's cell names both modules (owner) |
| W-S1 | `retired:` left out, `{}` and three empty maps read, build and digest alike; test |
| T-S1 | hand-built `Component`, `Species`, `Reaction` check their name (`shown` echo); `Chemistry` checks table keys against names and reads `retired` through its schema; tests |
| T-S2 | tables 256 rows, inner maps 32 (a product bound per table); a recipe directory is listed with a running count and held to one data file's bytes in total before any file is read; tests |
| T-S3 | listing and stat errors are coded refusals (NUL, unlistable, broken link); tests |
| P2 | `bulk_tolerance(void)`: 5e-7 × (3 + void/(1 − void)) by first-order propagation; tests at void 0.9 |
| P3 | T_cut no hotter than where the rate reaches 1e-9 /s, in log space; five cases tested |
| P4 | n ≤ 10, past every published set; the law's own guard at small remaining fractions is 6.1's |
| P5 | heat per kg of reactant, positive endothermic (FDS's sign), in the schema's units and §5.1 |
| P6 | proposed deferred to chemistry v1 (it needs the thermal properties v1 brings): roadmap and checklist list it |

**NITs.** Fixed: E-N1, W-N1 and T's "two recipes" message (one name rule, true messages); E-N4, E-N5, W-N2 (keys,
retired ids validated, never live, never shared); A-N1 (a table's key is its dtype); A-N3 (the helpers' home is
documented); A-N5 (variant rules are the recipe's); W-N4 (§5.1 says file name order); W-N5 (the replay rule cites
realtime_lanes_coop §2.2); W-N7 (the tags' comment); T's unbounded messages, `.yaml` alone, and listing before
counting; P's "per m³ of bulk". Left, each with its trigger: E-N2 (corners equal the all-max corner while the check
is linear; v1's retention caps), E-N3 (no test of fsum's key order; v1's closure sums), E-N6 and P's lower-bound
micrometres (6.0b, the first reader of a range's minimum), A-N2 (units beside a name's suffix; a B row if a second
format repeats it), A-N4 (the test's file map; the next shipped data file), W-N3 (no engine caller; 6.0b), W-N6
(the new codes aren't in tile §3.4; 6c, which moves the refusal-class table into `refusals.py`), W-N8 and the
recipe set's digest order (6c's header), W-N9 and the unread `reserved` flag (6.0b builds `FuelStore`), T's symlink
out of the recipe directory (step 8's `content/`), P's rod floor (6.1b's `kindle`) and §4.2's normalisation (6.1).

## Delta round (ad1d093..7c1345a): 0 BLOCKER; the stop rule ends review here

Reports: `delta_executor.md`, `delta_architecture.md`, `delta_wire_integrity.md`, `delta_trust_boundary.md`,
`delta_physics.md`, each with its lens's round-1 statuses, set by its reviewer. No BLOCKER, so nothing goes to the
owner as a ruling; the SHOULD-FIXes below are folded with no further round, and each fold is proved by deletion.

| Finding | Author's fold (after the delta, unreviewed by rule) |
|---|---|
| A-S1 (open), D-S1 | the made field is a `schema._Cited`, dropped and made anew on any rebuild: narrowed, reordered and flattened schemas tested |
| D-S2, Wire D-N1, Executor N1 | one name rule, `chemistry.names_once`, which chemistry and the catalogue both call: one namespace is `name_taken`, two are `name_in_two_namespaces` |
| Physics D1 (P2 open) | `AUTHORED_RELATIVE_ERROR` is 5e-6 (a leading 1 in six figures); the reviewer's 1086.21 case is a test |
| W-S2 (open in part) | every value of each fire golden is written out in the test and compared whole; a rod golden (`recipe_rod.yaml`); six single-value edits each turn it red |
| Executor S1 | a live retired name on a free id is a case of its own |
| Executor S2, Trust D1 | `retired` is read through `RETIRED.read`: a misspelt table is `unknown_field`, a non-mapping `bad_shape` |
| Executor S3 | the order test patches `os.scandir`, which the loader uses |
| Trust D5 | `Variant` holds its own min <= default <= max |
| Wire D-N2 | a retired name is compared to live ones under Maxim's rule |
| Executor N4 | the stale tolerance line above |

**For the owner (Physics D2, a design question, not folded):** holding T_cut to its definition is right, but then the
design's own NIST-StMU-FSRI `PMMA1` set can cut off only at 252 K or below, so at room temperature its rate is 1.15e-7
/s, and fire_solid §4.2's "a cooled profile is exactly quiescent" is false for real data. §4.2 is outside this step.

**Left, with triggers:** the delta NITs not above: Architecture D-N1 (`PROVENANCE`'s own module; materials v1),
D-N2 (§5.1 "densities" means component densities), D-N3 (the accessors ignore `kind`; 6.2's second kind), D-N4
(a variant on an unwritten loading is the catalogue's; 6.0b); Physics D3 (dependent rounding of a complement fraction
at density spans past real fuels), D4 (the T_cut message's advice), D5 (n's citation), N3/N4 (range maxima in
micrometres, the fuel nodes' K in the registry; 6.0b); Trust D2 (worst-case load times, a Known gap if a real file
nears them), D3 (an unbounded directory echo; paths come from code), D4 (a file growing after its stat), D6 (`No`
reads as false in YAML); Executor N2 (the listing's early break), N3 (the A = 1e40 case); Wire W-N5's other half
(boundaries §8.2's licence table omits the two files; outside this step's files, the third planning session).

**After review, from the gate:** `docs/generated/protocol.md` prints each wire field's `repr`, so `Field`'s two new
attributes (`units`, `provenance`, both `None` on the wire) changed its text and failed
`test_wire.py::test_the_protocol_artifact_is_what_the_registry_renders`. The artifact is regenerated; no wire byte
moved (`tests/test_wire.py`, golden wire fixtures included: 321 passed). The local runs had left `test_wire.py` out.
