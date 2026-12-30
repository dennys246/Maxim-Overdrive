# Narrow check, agent line part 1: Executor lens

- Lens: Executor (does the code do what it claims; can each test fail; were the plants real). Round: delta 2,
  narrow. Tree = fold 2 staged on `5f57d17a` (EXPORT, `<scratchpad>/delta2_export`), the 23-file `fold2.diff`.
- Ran, in `<scratchpad>/d2_exec_copy` (`simcore.__file__` confirmed inside it; single files, no `-n`,
  `PYTHONDONTWRITEBYTECODE=1`): `test_laws` 75 passed, `test_refusals` 36, `test_stimuli_rows` 87, `test_stimuli_wire`
  62, `test_tissue` 22, `test_warmth` 67 passed / 1 skipped / 8 xfailed, and, because `PointsDraft.rows` went private,
  `test_need_laws` 42, `test_need_run` 30, `test_body_spec` 59 (all green). Plants by
  `<scratchpad>/exec_tools/plants2.py`, one at a time, each file restored after its run; `diff -rq` of `src/` and
  `tests/` against EXPORT was empty afterwards. The copy is deleted.

## Status table

| Id | Severity | Status | Evidence |
|---|---|---|---|
| EX-5 | NIT | **deferred** (by this reviewer), trigger part 4's start. **Condition met.** | `checklists.md`, "State (part 1 …)": "Part 4, the log: `RECEIPT_VERSION` and `STIMULUS_SCHEMA_VERSION` get their reader with the header's fields, and an unknown one is refused (EX-5)". This is the part-4 trigger I asked for, written where part 4 reads it. |
| EX-6 | NIT | **fixed**, watched red | `body/store.py::PointsDraft._rows` is private (SLF001 in `src/`). `found()` raises `UndeclaredRead` while narrowed, so a narrowed law has no public path to an undeclared row: `read`/`writable` are gated, and `found` is refused. `Points.commit` takes the rows through `found()` outside any narrowing. Held by `test_laws.py::test_a_narrowed_store_hands_no_law_its_rows_whole`. Two plants, each 1 red: the refusal replaced by `if False:`, and a public alias `self.rows = self._rows` restored. |
| D-EX-1 | NIT | **fixed**, watched red | `test_stimuli_rows.py::test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size` now asserts `(code, field) == (code, None)` and a bounded message. Planting `if not 0 <= observed:` (my delta plant) turns it red, and so does echoing `observed` raw (`10**5000` row). Before this fold the first plant stayed green. |
| D-EX-2 | NIT | **fixed** for the three spellings it named, watched red. A residue is deferred below as D2-EX-1. | `test_stimuli_wire.py::_builds_a_bound_frame` now scans `src/` and `scripts/`. Planted in `adapters/agents/streams.py`, each red: `BoundFrame as _Made; _Made(...)`, `from dataclasses import replace as _r; _r(f, tick=2)`, and `dataclasses.replace(f, tick=2)` in a module that imports `BoundFrame`. |

Counts: fixed 3, deferred 1, open 0, rejected 0.

## The author's claims (`delta_fold.md`) under this lens

| Claim | Holds? |
|---|---|
| Each code fold's plant turned its test red, one failure each | **Holds** for every plant I reran, each with exactly 1 failure. The test each one reddened: the scheme echoed raw → `test_a_refused_digest_echoes_its_scheme_bounded`. The observed bound dropped, or the observed tick echoed raw → `test_the_apply_rule_refuses…`. `L_us` echoed raw → `…past_tick_2_53…[L-10**5000]`. The strays echoed raw → `test_a_binding_naming_many_stray_sites…`. `found` open while narrowed → `test_a_narrowed_store_hands_no_law_its_rows_whole`. `held and HeldFor(...)` → `test_a_falsy_held_store_is_still_handed_through_the_laws_view`. Decoding before counting → the over-long frame test. `_member` echoing raw → the logged-string test. The three scan plants → the scan. |
| "The aliased `replace` first stayed green, and the scan was widened until it went red" | Consistent with the tree: the alias plant is red now. I can't see the history. |
| Count corrections (39 split 31/7/1; `MAX_BINDINGS = 767` reddens 2; 257 bindings valid as a type only) | These match what I measured in delta 1. I did not rerun them; this fold doesn't touch those constants. |
| Deferrals written at their trigger | EX-5: yes (above). TB-6, N4, TB-9, N-WI-1, NEW-1/2 are in the same paragraph. Their statuses are other lenses' to set. |

## New findings

### D2-EX-1 NIT: `tests/test_stimuli_wire.py::_builds_a_bound_frame` misses three spellings; its docstring's "by any name" overstates
**Defect (run).** Each of the following, planted in `adapters/agents/streams.py`, leaves the scan green:
- `_r = dataclasses.replace; _r(f, tick=2)` in a module that imports `BoundFrame`. This is a `replace` called by
  another name, which the docstring says the scan refuses.
- `dataclasses.replace(f, tick=2)` in a module that never names `BoundFrame`, with `f` typed `Any` or reached through
  `wire.BoundFrame`.
- `type(f)(f.tick, f.value, f.receipts)`.

The scan errs the other way too: a module that imports `BoundFrame` and calls `str.replace` turns it red. That fails
safe.

**Failure scenario.** An adapter rebuilds a frame with a changed tick through one of these spellings, and the "only
`core.stimuli` builds one" check stays green. Values stay safe: `__post_init__` refuses a non-frozen array on every
path, so only the frame's provenance leaks, as in D-EX-2.

**Why it doesn't block.** I weighed "by any name" as a false claim under the stop rule. I grade it a wording
overreach instead. The claim holds for every name an import gives, which is what `delta_fold.md` claims. No static
scan can promise every spelling (`type(f)(...)`). The gated property, no writable values, is held at runtime on every
path.

**Deferred by this reviewer.** Reason: provenance only, and a static scan can't close it fully.
Trigger: the first module outside `core.stimuli` that does more with a `BoundFrame` than read it (part 3's codec at the
latest). At that point, either move the provenance check to runtime (a construction token, as `writers.py` does), or
narrow the docstring to "under any import alias". Fix, unverified.

### D2-EX-2 NIT (not my lens; noted): `docs/plans/checklists.md`, the first stimulus row's bullet
The fold's ARCH-6 sentence has lost its full stop: "(3b delta-1 Executor N1) The models allowlist". Cosmetic. Deferred:
fix it at the next edit of the bullet.

Nothing in the fold-2 diff is a false claim, a broken gate or a defect in shipped behaviour under this lens. The
changes I checked:
- `Points.commit` now reads the draft through `found()`. It runs only after the window (`simulation.py`), never
  narrowed, and it builds the same mapping as before. `test_need_run` and `test_tissue` exercise it green.
- The tissue and warmth test rigs now take `held` before narrowing, which matches §4.1's order.
- `check_digest` and `_member` echo through `shown`.
- `read_bound_frame` counts before it decodes.

## Verdict

The fold holds under the Executor lens. EX-6, D-EX-1 and D-EX-2 are fixed, each with a test I turned red by deleting
its mechanism. EX-5's deferral is written at its part-4 trigger, so its condition is met. Every plant the author
claims in my lens is real (1 red each). One new NIT, D2-EX-1 (scan residue), is deferred with a trigger. Nothing
blocks hand-off.
