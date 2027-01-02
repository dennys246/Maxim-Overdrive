# 6.0b PR (4a), the composed window: delta 3, Wire integrity

Reader: Wire integrity. I read `FOLD3_CODE.diff` and `FOLD3_DIFF.diff` and checked them against the post-fold tree in my
own export. I did not read or search anything under `spikes/specgen1b`. Every file I wrote, the mutation backups and a
probe script included, is inside `exp_wire/` (`bak/`, `probe_records.py`).

## Status of delta 2's findings (read from the tree)

| ID | Status | Evidence |
|---|---|---|
| N4 | fixed | The checklist entry "PR (4b), the world window's first writer" now cites `reviews/fuel_objects/window_4a_delta1_determinism.md`, "The probe, for 4b". That heading exists at line 106 of that report, and the entry says the probe ran "on 4a's folded code". This also closes Architecture N2-A2 part 1. |
| N5 | fixed (its scope) | All three citations I named now give the round and the lens. `fuel.py::FuelStore` cites "4a's delta 1, Concurrency N1", which is the finding about the inherited `writing`/`holding` (`window_4a_delta1_concurrency.md:59`). `test_ownership.py` cites "4a's delta 1, Executor N2" (`window_4a_delta1_executor.md:35`) and "4a's delta 1, Architecture N-A2, Executor N3" (lines 63 and 51). No bare "delta 1, Nn" or "delta 2, Nn" remains in src/, tests/ or the checklist. The author's wider claim, that every citation names its round and lens, is not true. See W3-2. |
| N6 | fixed | `_state_writes` now records an `ast.keyword` whose `arg` is in `_STORE_STATE`. My delta-2 mutation M4 (`self.__dict__.update(_tables=t)` in a `FuelStore` method) now turns `test_the_stores_tables_and_version_change_only_in_its_commit` red. It was green before. |

## Citations in the fold

Every citation the brief listed resolves.

- **O301.**
  - It names three exact files: `window_4a_wire.md` W4 (line 92), `window_4a_concurrency.md` C1 and `window_4a_architecture.md` A2. All three headings exist. This also closes N2-A2 part 2 (the glob that matched later reports).
  - Its test node `tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit` exists at line 470 and passes.
  - Its section "Mid-tick fuel" exists at `checklists.md:482`.
- **New finding ids.** Each one exists in the named lens's delta-2 report:
  - "4a's delta 2, Executor E5" is `window_4a_delta2_executor.md:47`, and its plant 2 is the `_draft` write.
  - "4a's delta 2, Concurrency N5" is `window_4a_delta2_concurrency.md:66`, the keyword spelling.
  - "4a's delta 2, Concurrency N4" is line 54, `__all__`'s non-string nodes.
  - "4a's delta 2, Architecture N2-A1" is `window_4a_delta2_architecture.md:56`, which covers the keyword, a computed name and a subclass.
- **The decision index.** `fire_model.md` regenerates: `check_records(base=None)` raised no `generated` finding and no O301 finding.

## The copied delta-2 reports

- **Word counts** (`records.words`), all under 3,000: architecture 1,503, concurrency 824, executor 1,023, wire 1,330.
- **Paths.** `lint_paths.check_paths` over the four reports, O301, the index, the checklist, `fuel.py` and both test files returns `[]`.
- **Private details.** A grep for account names, `/Users/`, `/private/`, `/tmp/`, the session id, machine names and private addresses finds nothing. The only hits are the session folder name `w4a_d2/` in three slip notes, which is not private.
- `window_4a_delta2_wire.md` is byte-identical to `DELTA2_WIRE.md`.

## O301's frontmatter

`records.read_record` parses it: id O301, `amends: ('O290',)`, owner section `docs/design/fire_solid.md` §1.1 in
`fire_model`, date and who as before.

`tests/test_records.py` gave 111 passed and 1 failed. The failure is `test_lint_records_runs_alone_on_this_repository`, which
runs `git ls-files` and cannot run in a git-less export. It is not about O301.

`check_records(base=None)` over `docs/` raised four findings, all about files I didn't load (`CLAUDE.md`, `AGENTS.md`)
in older records. None of them is about this fold.

## New findings

### W3-1 NIT: `tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit`: the docstring's "Other modules are held off them by ruff's SLF001, and no class extends the store" is broader than what holds

The test scans only `fuel.py`. For other modules it relies on ruff and on the subclass scan. I checked both:

- **A keyword write from another module.** `vars(store).update(_tables=t)` in `world.py` (with `store = self._fuel`, or any local name) is clean under ruff, because SLF001 sees only `x._attr`. The test stayed green. This is the same keyword hole that this fold closed inside `fuel.py` (N6, Concurrency N5), still open one module away.
- **A constant `setattr` from another module.** `setattr(self._fuel, "_tables", t)` in `world.py` is caught, by ruff's B010 rather than SLF001. So the docstring names the wrong rule.
- **An aliased base.** `from simcore.core.fuel import FuelStore as _Base` followed by `class _Sneaky(_Base)` in `world.py` leaves `_subclasses_of_the_store` returning `[]`, and the test stayed green (M4b). `ast.unparse(base).endswith("FuelStore")` matches the spelling of the name, not the class. A plain `class _Sneaky(FuelStore)` is caught (M4a, red).

**Failure scenario.** A restore helper in `world.py` written as `vars(self._fuel).update(_tables=t, _version=v)` changes the store outside its window. No check goes red, and a reader of O301 trusts the docstring's "held off".

Each of these needs deliberate, unidiomatic core code, so this is a NIT.

**Fix (unverified).**
- Either run the keyword and string-constant part of `_state_writes` over every module in `src/` and hold the hits to the same allowed set, or narrow the docstring to "attribute and constant-`setattr` spellings (ruff SLF001, B010)".
- For the subclass scan, resolve import aliases, or say the scan matches the name as spelt.

### W3-2 NIT: the 4a round-1 citations name no round, and they collide with the ids of other 6.0b rounds; the author's N5 claim overstates the fold

The author says each citation "names its round and its lens". The ones the fold changed do. The 4a round-1 citations
from fold 1 do not:

- `fuel.py:266`: "review A3"
- `fuel.py:199` and `fuel.py:310`: "review A1, C2" and "reviews Tx1, A1"
- `test_ownership.py:684`: "review E1, D2, W1, A5"
- `test_fuel_objects.py:409` and `:493`: "round 1's E2, W3" and "Reviews A1, C2"

The same directory has other reports with these ids. `store_architecture.md` has A1 (a BLOCKER about the store), A3
and A7. `occupancy_architecture.md` and `split_architecture.md` each have A1 and A3. `occupancy_executor.md` has E1.

`fuel.py:280`, two docstrings below the 4a "review A3", cites "review A7", and that one is `store_architecture.md`'s.
So, in the same file, an unqualified "A" id comes from two different rounds.

**Failure scenario.** A reader follows `FuelStore`'s "review A3" to `store_architecture.md` A3 ("two owners of §1.3's 1
mm tolerance") and finds an unrelated finding. This is the same misdirection N5 described.

**Fix (unverified).** Qualify the 4a round-1 ids the way the delta ids now are ("4a's round 1, Architecture A3"). That
covers the six sites above. Or record that unprefixed ids mean the step's first review, and say so in the charter.

The older, pre-4a citations (`review A7`, `Dd1`, `Ad1`) follow the repository's existing convention and are outside this
PR's scope.

## Checked and clean

- **`_STORE_STATE_WRITERS`.** It is exactly the set of places that write state today. The equality assert makes it non-vacuous. I ran five mutations on it; each was restored, and `cmp` against the backup was clean:
  - M1, a keyword write in a `FuelStore` method: red.
  - M2, E5's plant 2 (`self._draft = FuelDraft(t, …); self._prepare_commit()()`): red, so E5(2) is closed.
  - M5, a module-level `setattr(store, "_tables", t)` in `fuel.py`: red, so E5(4) is closed inside `fuel.py`.
  - M4a, a plain subclass in `world.py`: red.
  - M3 is the one that stayed green. A `FuelStore` method that calls `_open_window`, then `_open_draft`, `_prepare_commit()()` and `_close_window` directly, writing no state itself, opens a draft without the one-owner check. I raise no finding: it can change the tables only through `FuelDraft.append`, which needs Topology's token, and the token scans hold that. It still sits outside what the test's docstring claims to guard, so I am recording it here.
- **The `_exported` narrowing** (Concurrency N4). The new `in-all` plant is in the parametrize list, its id is `in-all`, and it passes. The real ownership scan stays green, so the narrowing has not made `world_of_inputs.py`'s `__all__` a reach.
- **Wire surface.** The fold changes no protocol, encoding, refusal text or host path. Only comments, docstrings, tests, the checklist and O301 change, and the one code line in `fuel.py` is a docstring.

## What I ran

- **Import proof.** `simcore.__file__` was `exp_wire/src/simcore/__init__.py`.
- **Tests.** I ran with `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider -n 4`:
  - `test_fuel_objects`, `test_ownership`, `test_scene_fuel` and `test_scene_v1`: 372 passed, 2 xfailed.
  - `test_records.py`: 111 passed, 1 failed (git only, as above).
- **Mutations.** M1 to M6 as above, using backups in `exp_wire/bak/`. Each was followed by `cmp`. M6 was `vars(store).update(...)` and `setattr(self._fuel, "_tables", …)` in `world.py`, checked with the test and with `ruff check --no-cache`.
- **Probe.** `probe_records.py` ran `read_record`, `check_records(base=None)`, `check_paths` and `words`.

## Counts

Delta 2: N4, N5 and N6 are all fixed. N5 is fixed for its three sites, and the author's wider claim is W3-2.

New: BLOCKER 0, SHOULD-FIX 0, NIT 2:

- W3-1: the docstring's SLF001 and subclass claim is broader than what holds.
- W3-2: the unqualified round-1 ids collide with other rounds' ids.

## Status check (fold 4, `_post4/`)

Under the stop rule, this section raises only false claims, broken gates and defects that ship. I ran everything in
`_post4` with `PYTHONPATH=src`, and `simcore` imported from `_post4/src`. Four test files (`test_fuel_objects`,
`test_ownership`, `test_scene_fuel`, `test_scene_v1`) gave 372 passed and 2 xfailed.

| ID | Status | Evidence |
|---|---|---|
| W3-1 | fixed (the reflection half deferred) | The test's docstring now limits itself to `fuel.py`. It says another module's reflection (`vars`, `__dict__`, `object.__setattr__`) is unseen, and it credits SLF001 and B010 with the right spellings. The reflection half is deferred. Reason: nothing in `src/` writes the store that way today. Trigger: PR (4b), when `imagine` becomes the store's first writer; recorded in `checklists.md:452`, "The store's state, beyond its source scan". `FuelStore` is now `@final`. I planted an aliased subclass (`FuelStore as _Base`) in `world.py` and mypy refused it ("Cannot inherit from final class"); the file was restored and `cmp` was clean. O301 now says "except by reflection", which is true. Its record parses (`amends: O290`), `check_records(base=None)` has no O301 or index finding, and `check_paths` is clean. |
| W3-2 | fixed | The six sites now read "4a's round 1, <lens> <id>". Two of them give the round and the letter but not the lens word: `fuel.py:199` ("4a's round 1, A1, C2") and `test_ownership.py:684` ("4a's round 1: E1, D2, W1, A5"). Each of those letters is unique across 4a's round-1 reports, so the citations resolve. |

The route I did not raise, a store method that calls its window's hooks directly, is recorded in the same checklist row
with its reason: it still changes the tables only through `FuelDraft.append` and Topology's token. That is accurate.

### W4-1 BLOCKER (broken gate): `ruff check` fails on six lines the fold lengthened

The fold put the longer citations into existing lines without rewrapping them. `ruff check` on the three files reports
six `E501` errors (line-length is 120):

- `src/simcore/core/fuel.py:12` (126), `:267` (133) and `:311` (140)
- `tests/test_fuel_objects.py:409` (128) and `:494` (145)
- `tests/test_ownership.py:684` (122)

`ruff format --check` passes, because the formatter leaves docstrings and comments as they are. `scripts/prepush.sh`
runs ruff, so the gate cannot print PASS on this tree. The fix is to rewrap those six lines.

### Not checkable here

The checklist row cites findings from the other lenses' delta-3 reports: Executor E7 and E8, and Architecture N3-A1 and
N3-A2. Those reports are not in `_post4/docs/design/reviews/fuel_objects/`, so the citations do not resolve yet. They
will resolve if the reports are committed, as the delta-2 reports were.
