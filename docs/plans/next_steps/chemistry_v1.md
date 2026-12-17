# Chemistry v1 (`phase1/chemistry-v1`)

6.0a shipped fire's chemistry at v0, structural and empty, and split the rest off to "chemistry v1, before 6.1"
(O125; `fire_solid.md` §5.1's chemistry row; `checklists.md` "Step 6", 6.0a's paragraph). **Start only when the
owner has ruled Physics D2** (planning_3 question 1): v1 writes the cutoff rule, and `fire_solid.md` §4.2's claim
that "a cooled profile is exactly quiescent" is false for real data under today's 10⁻⁹ s⁻¹ floor (`PMMA1`: T_cut
at most 252 K, 1.15e-7 /s at room temperature). If D2 isn't ruled, stop and tell the owner. You may run beside the
planning sweep, the budget step and the SEM 5a half; you must merge before 6.1 starts. Follow [`rules.md`](rules.md).

**Your one job:** the chemistry format's v1 can hold what 6.1's solid reads, and its loader refuses every set whose
balances don't close, so 6.1 never meets a set that can't be right.

## Scope

1. **D2, as ruled, in its owner:** `fire_solid.md` §4.2, in place and without growth, as planning_3 question 1 states
   the options. Under (c): the declared ambient cap T∞,max and margin δ, each T_cut ≥ T∞,max + δ held by the loader, the
   bound k(T_cut)·t as a fraction of the reacting component's own initial mass, with t written explicitly (§4.6's graded
   windows for the verification bar; 6.2's sleep cap for the game) and ε derived from a named source error, per reaction
   if the ruling weights it. Under (c), §4.2's 10⁻⁹ s⁻¹ definition and the v0 loader's "no hotter than its definition"
   check (`RATE_FLOOR_PER_S`) are replaced by the bound k(T_cut)·t ≤ ε, weighted per reaction, and the existing refusal
   test is rewritten to the new rule: a `CHEMISTRY` format rule change, carried by the v1 bump (left in place, the two
   checks are disjoint for `PMMA1`: T_cut ≤ 252.25 K and, at a 20 °C cap and δ 5 K, ≥ 298.15 K). Under (b) or (c), the
   scene's refusal of an ambient above the cap lands with the second of you and 6.0b to merge: if 6.0b merged first, you
   take `scene.py` and the scene's next version (the older refused by version, with a test); otherwise 6.0b's scene bump
   carries it. Under (a) the claim goes and 6.1 runs every node. Under (b) the floor moves, its error is k_floor·t, the
   same closed form, and only the constant changes, not the check's shape; each T_cut so derived must still clear T∞,max
   + δ, or the set is refused, so (b) declares the same cap. Whichever: a test that a cooled profile does exactly what
   §4.2 then says, a deletion that turns it red, `fire_solid.md` §6's "ambient rates exactly zero" and "delta-form
   equilibrium" rows restated for the ruling (under (a), drift measured with the closed-form loss subtracted; under (b)
   and (c), at an ambient at or below T_cut − δ), and the validation line: cite a room-temperature stability figure for
   the truncated component, or record a Known gap with k(T∞,max)·t.
2. **The format, `CHEMISTRY` v1** (`simcore/core/chemistry.py`), filling the keys v0 reserves: transitions (melt,
   evaporation; fire_model §9.1), RAMPs for k(T) and c(T) where a set has them (`fire_solid.md` §4.1), thermal
   properties per component, and retention caps (fire_model's melt rule: a recipe whose melt would exceed its cap is
   refused at authoring). v0 files migrate or are refused by version, as the format's declaration says
   (`schema.py`'s rule: a repo-only format bumps, updates its files and refuses the old version); the shipped file
   moves to v1. Golden fixtures for v1 and the v0 refusal or
   migration under `tests/fixtures/formats/`.
3. **The closure checks, fire_model §9.1's list, each a refusal with its own test** and the gate's one exception type:
   yields summing to 1 by `math.fsum` in key order (both orders), recipe fractions, dangling references, bad kinetics,
   bad densities, loadings past the void, atom balance and solved formulas, the Hess cycle with its conditioning
   bound, a reaction or transition cycle with net heat, and a threshold without its provenance. Each with a
   gate-registry row, and Hypothesis's "never crashes" over the loader.
4. **The node-count check:** a recipe's node rule covers its thickest admitted part (`fire_solid.md` §1.2), in
   `FuelCatalogue`, refused with a code of its own.
5. **6.0a's deferrals that land here:** N3 and N4 (range maxima in micrometres; the fuel nodes' K in the registry) if
   they touch chemistry, and D-N1's `PROVENANCE` module only if materials v1 rides with you (it needn't).
6. **The data stays empty until cited** (O125): a value enters `data/materials/chemistry.yaml` only with a primary
   source read. The validation sets (PMMA, pine) are test fixtures under `tests/fixtures/fire/`, listed with source
   and licence (B8, fire_solid §5.1's last bullet).
7. **The header:** chemistry is a header document, so the replay golden's header changes. Re-record it on CI's Linux
   image (O152 (4)), and name the break in the commit.

**Not yours:** the solid that reads these values (6.1); fuel objects and spec v1 (6.0b); FDS runs (6.1's §4.6).

## Files you may touch

`src/simcore/core/chemistry.py`, `src/simcore/core/fuel_catalogue.py`, `src/simcore/core/scene.py` and every repository
scene (the ambient refusal and the scene's next version, only if 6.0b merged first), `src/simcore/core/refusals.py` (new
codes, append-only), `docs/generated/refusals.md`, `src/simcore/adapters/loaders.py`, `data/materials/chemistry.yaml`,
`scripts/lint_gates.py`, `scripts/gate_rows.py`, `tests/`, `tests/fixtures/fire/`, `tests/fixtures/formats/`,
`tests/fixtures/replay/`'s live golden (the re-record; its newest directory, `v1/` once 5a merges (O191)), `docs/design/fire_solid.md` §4.2 and §5.1's chemistry row and
`docs/design/fire_model.md` §9.1 and `fire_solid.md` §6's cutoff and equilibrium rows (in place), `docs/known_gaps/`
(the validation line), `docs/plans/checklists.md` ("Step 6", as state), `docs/roadmap.md` (this step's rows),
`docs/design/reviews/chemistry_v1/`, and D2's ruling's record in `docs/design/decisions/boundaries/` (where O125 is).

## Review

Executor, Architecture, Wire integrity, Trust boundary (a loader is a gate) and Physics and resolution. One round,
one delta, then stop ([`rules.md`](rules.md)).

## Ids

The owner's D2 ruling needs a decision id: ask the owner for it, as `rules.md` ("Records") says, until planning_3
question 9 is ruled; if it is ruled as recommended, take the next free id at writing time, checked against `main` and
every open branch. Nothing else is expected.

## Exit test

```bash
set -e
grep -qE '^version: 1' data/materials/chemistry.yaml
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.chemistry import CHEMISTRY as C; assert C.version == 1'
.venv/bin/pytest -q tests/test_fuel_catalogue.py tests/test_validation.py tests/test_formats.py tests/test_replay.py
test -f tests/test_chemistry.py; git cat-file -e origin/main:tests/test_chemistry.py 2>/dev/null && exit 1   # new
.venv/bin/pytest -q tests/test_chemistry.py   # items 1 to 4, at least one test each, by name in the PR
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then
`prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
