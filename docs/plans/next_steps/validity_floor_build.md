# The validity floor's build (`phase1/validity-floor`)

O197 turned the cutoff into a cited **validity floor** and wrote its contract in `docs/design/validity_floor.md`,
reviewed on paper (`docs/design/reviews/deferred_extent/`). This step builds it: chemistry v2, the rate's floor, and
the retirement of the load-time truncation bounds O197 R6 dropped. **Start when #164 (the floor's design) has merged.**
You must merge before 6.1's code starts (O197 R3); 6.1's brief waits on you. You may run beside 6.0b and the Store.
Follow [`rules.md`](rules.md).

**Your one job:** every reaction's kinetics stop at its cited floor, the chemistry file says so in v2, and nothing in
the catalogue still bounds what the floor leaves out, so 6.1 meets the floor exactly as `validity_floor.md` writes it.

## Scope

1. **Chemistry v2** (`simcore/core/chemistry.py`, `validity_floor.md` §4): each reaction's `t_cut_k` becomes
   `t_valid_k`, with the same bounds and the same refusal below T∞,max + δ, its provenance record unchanged in shape
   (any closed tag loads; `validity_floor.md` §1). The `cutoff:` block keeps its name and fields;
   `Cutoff.lowest_cut_k` becomes `lowest_floor_k`, its gate row in `scripts/gate_rows.py` with it. Every refusal whose
   `field` named `t_cut_k` names `t_valid_k`. v1 is refused by version with a stated reason, as v1 refused v0
   (`schema.py`'s repo-only rule), and `tests/fixtures/formats/v1/chemistry.yaml` stays committed with a test that it is
   refused; a v2 golden joins it under `tests/fixtures/formats/v2/`, held to every value it holds. The shipped
   `data/materials/chemistry.yaml` and `tests/fixtures/fire/chemistry.yaml` move to v2 (the fixtures' floors stay
   `engineering`, cited as synthetic). `tests/fixtures/formats/schemas.txt` is regenerated.
2. **The floor in the rate** (`validity_floor.md` §1): `Reaction.rate_per_s` is exactly zero below `t_valid_k` and the
   fitted law at and above it. Tests at `nextafter(t_valid_k, 0)` and at `t_valid_k`, each proved by moving the
   comparison. The "a node with every rate zero keeps its densities bit for bit" rule is the solid's and 6.1's to
   build and test; say so in your PR, don't build a solid here.
3. **The bounds retire** (`validity_floor.md` §4): `fuel_catalogue._cuts_negligible`, `_truncated`, `_Cut`,
   `TRUNCATION_WINDOW_S`, `MASS_LOST_AT_300_S`, `MAX_TRUNCATED_MASS` and `MAX_TRUNCATED_TEMPERATURE_K` go, with the
   tests that held them; `fuel_feeds.Feeds.largest` goes if nothing else calls it (check), with its tests. The
   retention cap and `Feeds.liquids_reached` stay. `fuel_fields.SURFACE_T_HALF_DIGIT_K` stays (the Hess tolerance
   reads it); its comment stops naming §4.2's truncation bound. Gate rows for removed symbols go.
4. **`cutoff_truncates` retires, not deleted** (`simcore/core/refusals.py`, append-only): a new `retired` class, a code
   kept in the enum that nothing produces, with `tests/test_refusals.py` holding it (a retired code has no producer in
   `src/`; a built one has one). `docs/generated/refusals.md` is regenerated, and its `refusal.codes` contract
   (`docs/design/contracts.md`) checked.
5. **The header goldens.** Chemistry is a header document, so its v2 changes the chemistry entry every log header
   pins. Since #165, the live goldens are `tests/fixtures/replay/v1/alley.log` and
   `tests/fixtures/formats/v1/intent_log_header.json`; `v0/` is a frozen migration fixture. Re-record only the live
   ones: the header by `encode_line`, as its test says, and `alley.log` in CI's Linux image (ubuntu:26.04, linux/amd64)
   on the locked stack (O152 (4), O153 (2)), twice, byte-identical, with `tests/test_replay.py` passing there under
   `GITHUB_ACTIONS=true`. Every tick line must equal the old golden's: a moved digest means the build changed the
   physics, and is a stop-and-report. Check that `git diff origin/main -- tests/fixtures/replay/v0
   tests/fixtures/formats/v0` is empty, and that the v0 migration tests still pass; if the migrated v0 log's chemistry
   entry no longer matches a world built from v2, say how the migration test handles it before changing anything.
6. **The records it leaves true:** `fire_solid.md` §5.1's chemistry row already says v2; `docs/plans/checklists.md`
   ("Step 6") records the build; the roadmap's Floor row is marked done with the PR and commit. Of the two known gaps,
   neither closes here (`validity_floor.md` §3): rewrite `cutoff-heat-bound-is-per-kilogram-of-the-object`'s `gate:`,
   which names the bound this step removes, to "none until 6.1's §4.6 runs".

**Not yours:** the solid and its zero-rate rule (6.1); §4.6's runs with cited floors (6.1); citing a real floor for
any shipped reaction (data, with a primary or secondhand source, when one is read); the scene's refusal of an
ambient above the cap (6.0b, O179 R1).

## Files you may touch

`src/simcore/core/chemistry.py`, `src/simcore/core/fuel_catalogue.py`, `src/simcore/core/fuel_feeds.py`,
`src/simcore/core/fuel_fields.py` (the comment), `src/simcore/core/refusals.py`, `docs/generated/refusals.md`,
`scripts/gate_rows.py`, `data/materials/chemistry.yaml`, `tests/` (the chemistry, catalogue, refusal, validation,
formats and replay tests), `tests/fixtures/fire/chemistry.yaml`, `tests/fixtures/formats/v2/`,
`tests/fixtures/formats/schemas.txt`, `tests/fixtures/formats/v1/intent_log_header.json`,
`tests/fixtures/replay/v1/alley.log`, `docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md` (its gate),
`docs/plans/checklists.md` ("Step 6"), `docs/roadmap.md` (the Floor row) and
`docs/design/reviews/validity_floor_build/`.
Never `tests/fixtures/replay/v0/` or `tests/fixtures/formats/v0/`. A design change found along the way goes to the
owner, not into `validity_floor.md` silently.

## Review

Executor, Architecture, Wire integrity, Trust boundary (the chemistry loader is a gate) and Determinism and replay (the
goldens). One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

None expected. If a ruling is needed, mint at writing time after a fetch and a check of every branch (O177), and tell
the coordinating session.

## Exit test

```bash
set -e
grep -qE '^version: 2' data/materials/chemistry.yaml
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.chemistry import CHEMISTRY as C; assert C.version == 2'
! grep -rn "t_cut_k\|lowest_cut_k\|TRUNCATION_WINDOW_S\|MAX_TRUNCATED" src scripts
test -f tests/fixtures/formats/v2/chemistry.yaml; test -f tests/fixtures/formats/v1/chemistry.yaml
git diff --quiet origin/main -- tests/fixtures/replay/v0 tests/fixtures/formats/v0
.venv/bin/pytest -q tests/test_chemistry.py tests/test_fuel_catalogue.py tests/test_refusals.py tests/test_validation.py tests/test_formats.py tests/test_replay.py tests/test_intent_log.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169), the golden job included.
