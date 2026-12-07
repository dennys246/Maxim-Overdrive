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
  `BULK_TOLERANCE` (1e-6 relative: six significant figures per authored value).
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
