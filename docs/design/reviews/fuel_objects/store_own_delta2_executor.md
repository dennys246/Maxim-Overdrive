# Executor, delta round on 6a4d9cac

Lens: Executor (E). Diff `2a46e74a..6a4d9cac` (`<scratchpad>/review_own_d2/diff.patch`), read, run and mutated in
`<scratchpad>/review_own_d2/executor` with `<venv>/bin/python`. I confirmed that `simcore.__file__` resolves inside the
copy. Probes are in `<scratchpad>/review_own_d2/ex_probe/`, outside the copy. Every plant was restored, and `diff -r` of
`src`, `tests` and `scripts` against `tree` is clean.

## Statuses

The round has two readers, so this table covers every finding of the delta round on 2a46e74a, in all lenses. The
Executor delta had no findings.

| id | status | evidence |
|---|---|---|
| Wd1 (NIT, stale `Checkpoint.fuel` comment) | fixed | `src/simcore/core/checkpoint.py::Checkpoint.fuel`, comment: "Restore given documents checks its shape against them; until the digest commit ... no member digest covers its tables or version, so restore adopts those unchecked". This matches `_check_documents`/`_fuel_fits` and `checklists.md:364–365`. |
| Wd2 (NIT, `named` set and `fuel=None` adopted without documents) | deferred | `docs/plans/checklists.md:370–371`, the loader item: "a checkpoint without a fuel store, from a run its documents give one, is refused even when restored without documents (Wd2)". Reason (from the commit): only tests reach the path. Trigger: the loader of stored fuel tables (checkpoint, save). The wording is garbled (Ee2). |
| Ad1 (NIT, the limit named the wrong path) | fixed | `world.py` module docstring, O290's "The limit" and `checklists.md:372–375` now say SLF001 keeps other code off `World._fuel`, and that the open path is a store kept after it is handed to a world. Reproduced: planting `world._fuel.commit(world._fuel.draft())` in `applier.py` gives 2 SLF001 errors, and planting `World(grid, ..., fuel=store); store.commit(store.draft())` gives none. O290 is amended in place, and its source line says by whom, when and why. |
| Ad2 (NIT, `_fuel_fits` restated `FuelStore.of`) | fixed | `simulation.py::_fuel_fits` compares with `FuelStore.of(catalogue).snapshot()`. `component_order` is no longer imported into `simulation.py`. Mutation: with `FuelStore.of`'s components reversed, the fold's restore still agrees (113 passed), so the check follows the one builder. |
| Ad3 (NIT, same comment as Wd1) | fixed | as Wd1 |
| Td1 (NIT, forged wrong-typed snapshot crashes restore) | fixed, with one clause unproven (Ee1) | `simulation.py::_fuel_fits` checks the exact types `FuelSnapshot`, `WorldLimits`, `tuple` and `str` before any `==`. `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_of_the_wrong_type_and_never_crashes` has 8 cases. Td1 offered two options, and the author took (b), so (a), naming the types in the loader item, is no longer needed. A field forged past `WorldLimits.__post_init__` (which validates through `FUEL_LIMITS.check`) can only come from `object.__setattr__`, which a loader building through the constructor can't produce. |
| Dd1 (NIT, built-twice claimed to catch `id` orders) | fixed | The `tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables` docstring and the `tests/_fuel.py` `SIX_STICKS` comment now say an unseeded draw is caught all but surely (1 in 720) and an `id` order only by chance (17 of 30). |

## Findings

**Ee1, NIT, `src/simcore/core/simulation.py::_fuel_fits` (the `type(fuel.components) is tuple` clause).** No test
can see this clause. Replacing it with `True` leaves all 11 restore cases in `test_inputs.py` green, and also
`test_inputs`, `test_replay` and `test_checkpoint` (113 passed). The reason is that the test's two "components" forgeries
are caught by something else. The `<U` dtype array (`np.array(s.components)`) has `np.str_` elements, so the
`all(type(c) is str ...)` clause refuses it. The list never equals the tuple, as the commit says. The clause does
guard real inputs. I probed with the clause dropped (`ex_probe/p.py`):
- components as an object-dtype array of Python `str` crashes `ValueError` (ambiguous truth);
- a sequence of `str` whose `__eq__` raises crashes `RuntimeError`;
- a `tuple` subclass is *adopted*.

With the clause in place, all three are refused `content_mismatch`. Failure scenario: a later edit drops or weakens the
clause (it looks redundant beside the `all(...)`), the suite stays green, and step 9's loader, which hands over an
object-dtype column (the natural type numpy gives a column of Python strings), crashes restore instead of getting a
coded refusal. That is the Td1 scenario again. The commit's proof ("7 of 8 red") is true but is about the whole
guard. Per clause, the type clause has 3 red cases, the limits clause 2, the `str` clause 1 and the tuple clause 0.
Proposed fix (verified by the probe above, not as a committed test): add a case
`replace(s, components=np.array(list(s.components), dtype=object))`, which is refused with the clause and crashes
without it. The list case could also be dropped or renamed, since it tests the comparison, not the guard.

**Ee2, NIT, `docs/plans/checklists.md:370–371` (the Wd2 deferral).** "a checkpoint without a fuel store, from a run its
documents give one" is missing a word. The commit message has it right ("whose documents give one"). Failure
scenario: the loader's author misreads which checkpoint is to be refused, for example one without documents, which
would wrongly refuse every `from_scene` checkpoint. Proposed fix (unverified): "from a run whose documents give one".

## What I checked

- **The commit's guard proof, reproduced.** I replaced the type guard in `_fuel_fits` with `if fuel is None:`. 7 of 8
  new cases went red: three `AttributeError`, two ambiguous array truth, and one raising `__eq__`. "components a list"
  stayed green, for the reason the commit gives (`list != tuple`). Restored.
- **Each clause dropped alone,** running the 11 restore cases:
  - the `FuelSnapshot` clause: 4 red, the dict, object and int cases, plus "no store", since `None.limits` raises;
  - the `WorldLimits` clause: 2 red;
  - the `tuple` clause: 0 red (Ee1);
  - the `str` clause: 1 red.
- **My own mutations,** run against `test_inputs`, `test_replay` and `test_checkpoint` (113 tests):
  - M1: `_fuel_fits` compares with `catalogue.limits` and `component_order(...)` again, with a module import. 113
    passed. This is an equivalent mutant today. Ad2's change is about the one holder, and a second mutation shows it
    works: with `FuelStore.of` reversed, the fold's restore still agrees.
  - M2: the guard checks only the snapshot's type. 4 red: limits an array, limits whose eq raises, components an
    array, a component an array. The field-type clauses do have tests, but only jointly for the tuple clause.
  - M3: `_fuel_fits` always refuses past the guard. 4 red: the positive restore test and 3 replay-from-checkpoint
    tests. Over-refusal is caught.
  - M4: `type(fuel) is FuelSnapshot` changed to `isinstance`. Green, which is expected, since a frozen subclass can't
    forge anything the comparison misses.
- **The three corrections, against the tree and the delta reports:**
  - Ad1: the SLF001 plant is red with 2 errors (`pyproject.toml:86` selects SLF001, and only `tests/**` and the
    spikes' tests waive it). The aliased-store plant is green. All three texts are updated.
  - Dd1: "17 of 30", "once in 720", "seed-0 child matched the parent, red at seed 3" and "seeds 0, 3 and 4 give three
    different digests" all match `store_own_delta1_determinism.md` word for word. I did not rerun the 30-build count.
- **Additional probes** (`ex_probe/p.py`): an object-dtype array, a raising sequence, a tuple subclass and `np.str_`
  elements. All 4 were refused with the fold's code.
- **Tests:** `test_inputs`, `test_checkpoint`, `test_fuel_objects`, `test_replay`, `test_scene_fuel` and the hash-seed
  test: 241 passed, 2 xfailed. ruff check and format are clean on the changed Python files. mypy is clean on
  `simulation.py` and `test_inputs.py`. `simulation.py` is 493 lines, against the 500 limit.
- **Not verifiable here:** the full-suite count (11,003 passed), the diff-coverage claim and the `lint_records` result
  against origin/main. All need git or the full gate.

## Not findings

- `FuelStore.of(catalogue)` is built on every restore with documents: an empty table, negligible, and restore only.
- O290 was edited in place. It is not on main, the edit is marked in its source line, and the ruling is unchanged.
  The commit names the `--base HEAD` lint failure as an artefact of the dirty or ahead tree, not a defect.
- A `WorldLimits` with array fields would still crash the `==`. It can only be built by bypassing `__post_init__`,
  and the commit and docstring name that as the loader's (Td2).
- `simulation.py` is 493 of 500 lines. That is a tripwire to watch, not a finding.
