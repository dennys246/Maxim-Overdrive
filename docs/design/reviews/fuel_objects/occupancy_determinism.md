# Determinism and replay lens: step 6.0b PR (3) occupancy

Reviewed: the diff vs b0bea6ac (`occ_review_diff.patch`) in my export `occ_export_determinism`, against AGENTS.md,
docs/code_review.md, sim_core §9 (via `tick_digest.py`), fire_solid §2. No BLOCKER.

## Findings

### SHOULD-FIX D1: `src/simcore/core/fuel.py::object_holds` squares with `**`, which goes through the platform's libm `pow`, not IEEE multiplication

Defect: `sum((p - c / UM_PER_M) ** 2 ...)` and `(shape.radius / UM_PER_M) ** 2` are Python `float.__pow__`, which
CPython hands to C `pow(x, 2.0)` without a fast path for squaring. `pow` is not correctly rounded on every platform.
Measured in this session on this Mac (macOS 26.5 arm64, Python 3.14.6): out of 2,000,000 random doubles, `x ** 2 != x * x`
for 2,685. In 200 of those checked against `fractions.Fraction`, `pow` was the misrounded one all 200 times and `x * x`
never was. So the rod's curved-side ruling depends on which libm the machine has (Apple, glibc, or the Windows UCRT the
O169 job runs on). The box and flat-face rulings don't, because they use only IEEE division and comparison.

Failure scenario: a strike with `point_m` on or within about 1 ULP of a rod's curved side, for example an agent aiming
at the "centre plus radius" of a rod standing against a wall. It is ruled on the rod on one machine and off it on
another. That flips `_on_region`: the strike on the wall either applies or is refused `not_on_region`. The outcome row
(member 5) and the cells then differ between the two machines. On one machine the result is stable, because the same
libm gives the same answer every time, so the one-machine bit-identity promise holds. Across machines the promise is
only the outcome class, but applied-versus-refused is an outcome class, and the project already holds tick digests
bit-equal across CI platforms where the arithmetic allows (`GOLDEN_TICK_1` and `GOLDEN_FUELLED_TICK_1` run on every CI
job). Here the arithmetic does allow it, at no cost.

Fix, verified in my export: square by multiplication. With `gaps = [p - c / UM_PER_M ...]`,
`radius = shape.radius / UM_PER_M`, compare `gaps[0]*gaps[0] + gaps[1]*gaps[1] <= radius*radius`. Each operation is
then IEEE-754 correctly rounded, so the ruling is the same on every platform. I ran `tests/test_object_only.py` in the
export with the fix: 9 passed. I did not run lint; the return line is about 121 characters and needs rewrapping. A
stronger option, unverified: judge exactly with `Fraction(p)` and integer micrometres. That makes "surface included"
exact on the curved side as it is on the flat faces, at some cost on a path that runs once per other solid per strike.
The docstring's "to the float rounding of a squared distance" should then say which rounding. Nothing in the suite can
catch a regression back to `**`, because the platform difference can't be reproduced on one machine. A lint or review
note is the only guard.

### NIT D2: `src/simcore/core/applier.py::_check_region` and `_on_region` read the committed fuel store, not the open window's draft

`self._world.fuel.tables` is `FuelStore.tables`, the store as committed at the start of the tick. The grid regions read
alongside it are the live, in-window table. Today this is harmless and deterministic: the only `InsertFuel` producer is
construction (`scene_fuel.py:148` through `world_of_inputs`), and no record inserts fuel during a tick. Once one does (an
imagined fuel object, 6.1 or later), a batch of "insert a rod" followed by "strike the rod" in the same tick would
refuse the strike as `region_gone` (no cells, no committed row) instead of `object_only_region`. A strike on the wall
next to the new rod would also be judged against the rod's box, not its cylinder (`object_holds` returns None, so
`owns` falls back to `inside`). That is still deterministic and replayable, but the refusal code and the ownership
would depend on whether the object was inserted earlier in the same tick. Trigger: the first tick-time `InsertFuel`
path. Fix at that point: give the applier the draft's tables. No change is needed now, but the checklist should carry
it.

### NIT D3: `src/simcore/core/checkpoint.py::Checkpoint.check` does not check `frame.object_only` against the fuel rows and regions

A checkpoint's frame is republished as it stands, and `object_only` is not digested. A checkpoint whose frame's
`object_only` disagrees with its fuel store and regions would therefore restore. Its first frame would then give the
membrane instruments for a rod (`region_parts`) or refuse readings on a cell region. This gap already exists for the
frame's cells, which `check` also doesn't compare with `fields`, and `take` always builds a consistent checkpoint. It
matters at step 9, when the save serializes a checkpoint (O113) and a file can lie. At that point, either serialize
`object_only` and check `frame.object_only == object_only(fuel.tables, dict(regions))`, or derive it on load and don't
store it. I recommend deriving it. Trigger: step 9's save format.

## The coordinator's questions

**Is leaving `Frame.object_only` out of the digest sound?** Yes.
- It is a pure function of the fuel objects' `region_id` column (member 10, `fuel_objects.region_id`) and the region
  table's names and ids (the `regions` member, which hashes name, id, solid and footprint, sorted by name). Two states
  with equal digests therefore give equal `object_only`.
- Frame 0 (`Simulation.__init__`) and every ticked frame (`_publish`, which runs after the window commits) compute it
  from the committed world. A quiet tick publishes nothing and writes nothing.
- On restore, the republished frame is the one `take` captured. `Simulation.checkpoint` refuses unless the state
  equals its digests, so that frame's `object_only` matches the restored state; D3 covers a forged checkpoint.
- Replay rebuilds the world from its documents and recomputes `object_only`.
- Probe run this session: step the six-stick-style rod and board world, checkpoint, restore. The restored first frame's
  `object_only` equals the live one (`{'board', 'rod'}`), and after one more tick both the digests and `object_only`
  are equal.
- The frozenset of names is only ever used for membership (`region in ...`). Nothing iterates, serializes or hashes it
  into output, so the per-process string hash seed can't leak. The `regions.items()` order in `object_only` and in
  `_on_region`'s `others` only feeds a set and an `any()` over pure predicates, so it doesn't matter.

**Is the float ownership test deterministic?**
- On one machine, yes. It is pure Python float arithmetic. `sum()` of two floats uses the compensated summation that
  3.12 and 3.14 share, and the point, centres and radius are checked finite floats and ints.
- Across machines, the flat faces and box bounds are exact IEEE operations (int/int true division, then comparison).
  The curved side is not; see D1.

**Does the new refusal change the replay of existing logs or goldens, and was a scheme bump needed?**
- The code is appended to the end of the enum, so `REFUSAL_NUMBER` gives it 75 and every existing number is unchanged.
  `docs/generated/digest_numbers.md` adds only the one row. No `sha256/raw-4` scheme bump is needed: no existing record
  is encoded differently.
- Two behaviour changes would change the digest of a log recorded before this change:
  1. A strike, ignite or douse on a fuel object's region used to be refused `region_gone` (no cells), because
     `name_object` makes the region solid. It is now refused `object_only_region`: member 5 records 75 instead of
     `region_gone`'s number.
  2. A strike on a cell region at a point inside a rod's box but outside its cylinder, within reach, used to be refused
     `not_on_region`. It now applies.
- Both are engine changes. The log header stamps `engine_sha`, and bit-identical replay is promised on the recording
  environment, so old logs aren't owed this.
- No committed golden exercises either path. The intent-log format fixtures are record and header shapes only. In
  `tests/test_tick_digest.py`, `GOLDEN_TICK_1` uses a no-fuel world, and `GOLDEN_FUELLED_TICK_1` is one tick with no
  records. The `fuel` scenario in `tests/test_determinism.py` is construction only. All of them still pass.

## Runs (export, `PYTHONPATH=src`, the fuel-occupancy venv; import path proved to be the export's `src/simcore`)

- `pytest -n 4 tests/test_object_only.py tests/test_replay.py tests/test_determinism.py tests/test_tick_digest.py
  tests/test_digest_numbers.py tests/test_refusals.py tests/test_frames.py tests/test_fuel_objects.py`: 334 passed in
  78 s, no skips reported. Run on the unmodified change.
- The restore probe and the `**` versus `*` probe, described above.
- The D1 fix, then `tests/test_object_only.py`: 9 passed. The fix remains in my export only.

## What I found sound

- The refusal numbering is append-only and the digest scheme is unchanged.
- `object_only` is derived only from digested state at every publication site. There are exactly two `Frame(`
  construction sites in `src/`, and `kw_only` makes the field impossible to leave out.
- Stage-2 refusals are re-derived on replay from logged records, and the check order (`no_region`, `not_solid`,
  `object_only_region`, `region_gone`) is fixed.
- There is no dependence on set or dict order, and `object_holds` reads `rows[0]` of a unique per-object row.
- Ownership is in metres, independent of the grid spacing, so it adds no cross-grid dependence.

## Not checked

- Whether `pow` misrounds at the specific surface points a real scene would produce on Linux glibc or the Windows
  UCRT. I measured only this Mac.
- The full gate, the 0.05 m tier, the Godot steps, and lint on the D1 fix.
- The wire and encoder side: `object_only` is not sent to the client in this diff, so nothing there was affected.
- Whether O299's pending points would change the ownership rule itself.
