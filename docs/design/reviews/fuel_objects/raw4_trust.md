# Trust boundary, round on 0820a521 + c9228ffe: the fuel store digested (raw-4)

Reader: Trust boundary (T). Copy: `<scratchpad>/review_raw4/trust` (export of 7700091a). Interpreter
`<venv>/bin/python`. No plant was made in the copy: nothing in `src`, `tests` or `scripts` was edited. Two probe
scripts were written to `<scratchpad>/review_raw4/trust-scratch/`. The first (`probe.py`: every forge below, with and
without documents) was queued through box_quiet before the owner paused `--kind check`. It ran after the handback,
and its results are folded in below as **verified (probe.py)**. It did not probe Tr2's string surface. The second (`probe2.py`: tokens and bypasses) was never queued. So every
runtime claim below is read from the code at 7700091a and marked **unverified (box paused)**. Searches stayed in
`src`, `tests`, `scripts`, `docs`, `data` and the named `spikes/slice`, `spikes/slice2`. The sealed-set hook refused
one search that named `spikes`, and I did not repeat it.

## Findings

### Tr1 SHOULD-FIX: the token gates `append`, but the draft's tables can still be replaced without it (`FuelDraft.tables` is a settable public attribute, and `FuelStore.commit` takes any draft). The registry and `fields.py` now say Topology alone writes the tables
`src/simcore/core/fuel.py::FuelDraft` (the public `tables` attribute, set in `__init__`), `::FuelDraft.__init__`,
`::FuelStore.commit`, `src/simcore/core/fields.py` (module docstring: "Topology writes them, holding its token
(`FuelDraft.append`)").

`append` is one of three ways to change what a store commits. The other two need no token:
- `draft.tables = appended(draft.tables, rows)`, or any `Tables`. This skips the token, `admit`, `judge`, the overlap
  test and the stale-rows check.
- `store.commit(FuelDraft(any_tables, limits, components))`. `FuelDraft`'s constructor is public, and `commit` checks
  only `draft.tables is not self._tables`, not that this store made the draft.

Failure scenario (from the code; probe2.py written, **unverified (box paused)**): core code that is handed the draft
appends rows itself without the token. That includes `Scene.build` (it receives `fuel=draft` today) and, from
PR (4), whatever `imagine`'s path hands it to. The store commits the rows and the version bumps. Nothing goes red:
- `tests/test_ownership.py`'s token scan sees only `_TOPOLOGY` and its peers, and no fuel attribute.
- `test_only_topologys_token_appends_to_the_fuel_tables` tests `append` only.
- The deferred PR (4) scan (checklists.md, "PR (4), the composed window", To1) holds `FuelStore.commit`'s callers.
  The commit stays in `world_of_inputs.constructed`, which a write inside `scene.py` doesn't move.

This was To1's option (a) in `store_own_trust.md` ("`FuelDraft.tables` becomes read-only, set only by `append`"),
filed for the digest commit. The fold took option (b), the commit scan, which doesn't cover the attribute. Now that
this commit names Topology the tables' only runtime writer, A2 holds on one path of three.

Fix (unverified): keep the draft's tables in `_tables`, expose them through a read-only `tables` property, and let
only `append` set them. Ruff's SLF001 then keeps other modules off `_tables`, and a scan plant like To1's P2 becomes
the red test. Alternatively, record the attribute and the public `FuelDraft(...)` on the PR (4) checklist line
beside `commit`, and soften `fields.py`'s docstring until then.

### Tr2 NIT: member 10 coerces the fuel surface with `float()`, so a checkpoint whose `area_m2` has the wrong type still matches its digests and is adopted
`src/simcore/core/tick_digest.py::fuel_members` (`store = [(t.next_object_id, float(t.area_m2), fuel.version)]`).

`_value`'s rule is exact types only ("a bool is not an int here, and a numpy scalar is neither"). The counter and the
version are passed raw, so a forged `np.int64` counter or a `True` version raises `TypeError` (no form for that type).
The surface goes through `float()` first, so a value of any type that converts to the same float hashes the same:
the string `"0.0188…"`, a `Decimal`, a `Fraction`, an `np.float64`.

Failure scenario (from the code, **unverified (box paused)**):
`replace(cp, fuel=replace(f, tables=replace(f.tables, area_m2=str(f.tables.area_m2))))` matches its digests and is
restored, with or without documents. The world's store then holds a string surface. The next `FuelDraft.admit`
(`judge`: `tables.area_m2 + rows.area_m2`) raises a bare `TypeError` mid-window, at PR (4)'s first `imagine` into the
restored world.

There is no input today: checkpoints are in-memory, from `take`. That is why this is a NIT. Fix (unverified): hash
`t.area_m2` raw, and let `_value` refuse a non-float. A live store's surface is always a Python float: `Tables.empty`
gives `0.0`, and `appended` adds floats. Alternatively, leave it to the step 9 loader's Td2 line, but name the
surface there.

### Tr3 NIT: a forged derived overlap index (`Tables._built`) is neither compared nor hashed, so a restored store can judge new fuel against shapes it doesn't hold
`src/simcore/core/fuel.py::Tables` (`_built`, `compare=False`; reused by `solids` while
`_built.geometry is objects["geometry"]`).

`Tables(objects, segments, nodes, n, area, _Built(objects["geometry"], OverlapIndex(())))` keeps the real columns, so
member 10 matches. Its broad phase, though, is empty.

Failure scenario (**verified (probe.py)**: "ADOPTED empty overlap index (_built)", with and without documents):
restore adopts it. From PR (4), an `imagine` that
overlaps the restored stick passes `_refuse_overlap` and is admitted. The Tables docstring claims that tables made
with new objects "can't judge by another table's shapes". That holds for `replace` with new columns, but not for a
`_built` built around the same column object.

In-memory only today. Fix (unverified): `FuelStore.restored` (or `Checkpoint.world`) rebuilds `Tables` without
`_built`. Alternatively, the step 9 loader's line states that it constructs `Tables` without it.

### Tr4 NIT: a `FuelSnapshot` whose `tables` is the wrong type crashes restore with `AttributeError`, with documents or without, before member 10 sees it
`src/simcore/core/simulation.py::Simulation.restore`, `src/simcore/core/world_of_inputs.py::_fuel_fits`,
`src/simcore/core/fuel.py::FuelStore.__init__`.

The type check accepts the snapshot: it is exactly `FuelSnapshot`. `_fuel_fits` checks `limits` and `components` but
not `tables`. `Checkpoint.world()` then calls `FuelStore.restored` → `tables.nodes["density"]` and raises:
- `AttributeError` for `tables=None` or a dict;
- `KeyError` for a `Tables` without a `density` column;
- `IndexError` for a 1-D density.

**Verified (probe.py)** for `None` and a dict, with and without documents: `AttributeError: 'NoneType' object has no
attribute 'nodes'`. The `KeyError` and `IndexError` cases are read from the code and are **unverified (box paused)**.

Td1's rule is "refused before anything compares it, never an AttributeError". It covers the other two fields only,
and the new comment "member 10 checks its tables" is true only of a well-typed `Tables`.

In-memory only. Fix (unverified): `type(checkpoint.fuel.tables) is Tables` beside the snapshot's type check (a
`TypeError`), plus one test case. Or state it on the step 9 loader's Td2 line.

### Tr5 NIT: `Simulation.restore` has no gate-registry row. `check_documents` should not get one of its own
`scripts/gate_rows.py`, `scripts/gate_rows_bodies.py` (`Simulation.from_documents` has a row, "meets",
`tests/test_warmth.py`).

**The question asked: should `world_of_inputs.check_documents` become a row? No.**
- It is one step of `Simulation.restore`, in a module that is not a gate module, so `lint_gates` doesn't require it.
- What it compares is already gated: the documents pass `inputs.build` (row: "meets"), and the checkpoint is an
  in-memory value from `take`.
- No test names it: `tests/test_inputs.py` reaches it through `Simulation.restore`. A row on the helper would pin the
  registry to an internal step, and a later move would break the row while the gate stayed where it was.

**The entry point is `Simulation.restore`.** It takes a checkpoint and `WorldDocuments`, and step 9's save loader will
feed it a stored checkpoint (boundaries §5.3: saves are the strictest gate). Today `grep "\.restore(" src scripts`
finds no caller, only tests.

Fix (unverified): add `"src/simcore/core/simulation.py::Simulation.restore": Gate(_V, "tests/test_inputs.py",
"no input")`, with a comment that step 9's loader moves it to "meets" with `FuelStore.restored` (Td2). The test module
already uses `restore` as code, so the lint is satisfied. Its rejection paths there are the documents' mismatch
(CONTENT_MISMATCH), the wrong fuel type (`Refused` with documents, `TypeError` without), and the 14 digest forges
(`ValueError`).

### Tr6 NIT: the ambient cap now holds on `from_scene` but not on a `World` built by hand, which still gets a store
`spikes/slice/slice_server/sim.py::Sim`, `spikes/slice2/slice2_server/sim.py::Sim`, `spikes/specgen/burn.py::lit`,
`tests/_sim.py::no_fuel`.

**On the question asked: the `from_scene` tightening is correct.**
- O179 R1, and review T3 ("held to the cap whether or not it has fuel": `Scene._fuel_requests`), say that a scene
  built with a catalogue is held to its chemistry's cap.
- `from_documents` already applied it twice (`inputs.build` and `Scene.build`). `from_scene` now matches.
- The shipped cap is 20.0 °C (`data/materials/chemistry.yaml`). No scene in `tests`, `data` or the two slices reaches
  `from_scene` above it. The one 25 °C scene, `tests/test_validation.py::test_a_scene_accepts_every_key_it_knows`, is
  only read and never built.

**Tested:** `tests/test_scene_fuel.py::test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap[without fuel]`
covers `Scene.build` with a catalogue and no fuel, the only place the check lives. Since `constructed` now always
passes the catalogue, no edit to `from_scene` can skip the check without editing `Scene._fuel_requests`, which that
test holds. No test asserts the refusal at `Simulation.from_scene` itself. A one-line case there would bind the
behaviour to the public API.

**The residual:** the hand-built worlds (the slices, `burn.py`, `no_fuel()` in tests) build their grid without a
catalogue, so the check is skipped. They then attach a store of the shipped catalogue. The stores are empty, so
nothing reaches the cap today. Once PR (4)'s `imagine` inserts fuel, such a world can hold fuel under an ambient above
its chemistry's cap. Worth naming on the PR (4) line (unverified that PR (4) builds through `World(...)`).

0 BLOCKER, 1 SHOULD-FIX, 5 NIT

## Checked and sound (read from the code at 7700091a; runtime **unverified (box paused)** unless a test named here covers it)

- **Forged columns, counter, surface, version:**
  - `fuel_members` hashes every column of all three tables, under the names in their dict order. Each `Member`
    carries its name, `dtype.str` and shape.
  - So a bumped value in any column, a dropped, added or reordered column, a dtype change (`<f4` for `<f8`), a moved
    counter, surface or version, or a version of `1.0` all fail `_state_members() != members` with `ValueError` ("does
    not match its digests"), with or without documents.
  - The committed test covers 7 forges × 2 (`tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold`);
    the other columns follow from the same loop.
  - A big-endian copy of a column hashes the same (it is normalized to `<`). Its values are equal, so this is not a
    forge.
- **Non-`FuelSnapshot` fuel:**
  - `None`, a dict or a subclass: `type(...) is not FuelSnapshot` refuses with a `TypeError` naming the type, and
    `_fuel_fits` refuses the same with documents (CONTENT_MISMATCH). A subclass is refused because the check is `is`,
    not `isinstance`.
  - Tested: `test_a_restore_without_documents_refuses_a_checkpoint_with_no_fuel_store`, and the Td1 cases.
- **Mismatched catalogue:**
  - With documents: other limits or components are refused (CONTENT_MISMATCH, `test_a_restore_refuses_a_fuel_store_its_documents_do_not_build`).
    A different density width is refused there too, and in `FuelStore.__init__` (`TypeError`).
  - Without documents: the limits and component names are not in member 10, and are adopted as the checkpoint gives
    them. That matches the design: the digests hold state, the documents hold inputs, and the cells' `ActionLimits`
    are trusted the same way. The commit claims only columns, counter, surface and version.
- **`append`'s token:**
  - `writers.holds` requires a `WriterToken`, named `topology`, that is the very object `claim` granted. That refuses
    `None`, `object()`, the string `"topology"` and construction's token (all tested). A law's token or the store's
    token fails on the name.
  - A `WriterToken` made with `object.__new__` and `_name="topology"` fails the identity clause. Only `topology.py`
    may name `_TOPOLOGY` (`test_only_each_writers_owner_narrows_claims_or_names_its_token`).
  - The refusal is `UndeclaredWriter` (a RuntimeError, the project's class for programming errors), and its message
    names the token given. The token check runs before the stale-rows check. The paths around `append` are Tr1.
- **Exceptions:** each forge refusal raises the narrowest existing type: `ValueError` for digest disagreement,
  `TypeError` for a wrong fuel type, `Refused`/CONTENT_MISMATCH for document disagreement. Tr2 and Tr4 are the
  exceptions.
- **Header readers:**
  - `SCHEMES` still reads raw-1 to raw-3, and replay refuses them, naming `tick_digest`
    (`test_the_last_raw_3_golden_reads_but_its_world_is_refused`, and 3a's golden extended).
  - `sha256/raw-5` is refused BAD_VERSION (`tests/test_intent_log.py`).
- **Probe results (verified, probe.py):**
  - Every column of all three tables, bumped (22 columns): refused `ValueError`, alone and with documents.
  - So were a dropped, added or reordered column, `t_k` as `<f4`, the counter, the surface, the version, and a version
    of `1.0`.
  - A `np.int64` counter or a `True` version: refused, `TypeError`, "no form for a int64 / bool".
  - Limits and components without documents: adopted (`max_objects` 1000000). With documents they are refused,
    CONTENT_MISMATCH.
  - `None` and a subclass: `TypeError` alone, `Refused` with documents.
  - A big-endian `t_k` with equal values: adopted, as expected.
- **Commands:** `probe.py` was queued as `box_quiet.py wait --kind check -- <venv>/bin/python ../trust-scratch/probe.py`,
  from the copy's root with `PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`. It finished after the handback. Its output
  tail doesn't show the `simcore.__file__` line, which `| tail -80` cut. No pytest, mypy or lint ran for this lens.
