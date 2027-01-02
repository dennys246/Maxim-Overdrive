# Wire integrity, delta round on cc2f1d54: the raw-4 fold

Reader: Wire integrity (W), independent. Copy: `R/wire/` (export of cc2f1d54). Interpreter: `<venv>/bin/python`, run
from the copy's root with `PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` and
`maxim_overdrive.__file__` confirmed inside `R/wire/src`. Scratch: `R/wire-scratch/`. Every run below was a single
test file or script, serial. Nothing went through box_quiet.

Scope: the coordinator narrowed this lens mid-task. A Trust delta reader rules on Tr2 to Tr6, so I give no status
for Tr2, Tr4 or Tr5. One observation only: their tests pass in this copy
(`tests/test_inputs.py -k "fuel_snapshot_whose_tables or fuel_surface_of_another or runs_with_its_fuel"`, 7 passed).
I didn't re-run them red against the old code.

## Statuses

- **Wr1: fixed.** `tests/test_tick_digest.py::GOLDEN_FUELLED_TICK_1` with
  `test_the_digest_of_one_tick_of_a_world_with_fuel_is_its_golden_bytes`.
  - **Member 10 isn't empty.** I ran `R/wire-scratch/nonempty.py` on the six-stick world at 0.2 m. The store holds
    6 objects, 90 segments and 1,260 nodes, with `area_m2` 0.11309733552923258, `next_object_id` 7 and version 1.
    Tick 1's digest equals the committed golden.
  - **Changes to fuel row bytes move it.** I made three plants, each a fuel-only change in
    `src/simcore/core/fuel_rows.py::build_rows`:
    - (A) `t_k` raised by one ulp;
    - (B) `removed_kg` set to 5e-324;
    - (C) the node index reversed within each part.
    
    Each plant turned the fuelled golden red, and `GOLDEN_TICK_1` stayed green each time. The file was restored by
    copy and checked with `cmp`.
  - **Portability.** The fuel rows are built with IEEE basic operations only: `fsum`, multiplication and the `pi`
    constant (`_segments`, `node_thicknesses_m`). So I expect the golden to hold on CI's other operating systems. I
    didn't run it off macOS, so that is unverified until CI runs it.
- **Wr2: fixed.** The inventory in `tests/test_replay.py`'s module docstring (lines 4–5) now lists
  `alley-raw3.log` (6.0b) among the refusal fixtures.
- **Wr3: fixed** for the line named. The `assert after is not None` in
  `test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is gone. Two siblings of the same kind remain; see Wx1.
- **Goldens:**
  - **`GOLDEN_TICK_1`** is re-recorded, and its comment names the new break ("member 5's trailer, whether the tick
    ran, O282"), as sim_core §12 requires. `tests/test_tick_digest.py` gives 22 passed.
  - **`tests/fixtures/replay/v2/alley.log`.** `R/wire-scratch/cmp2.py` compared it with the round-1 export's
    `alley.log`:
    - both files are 107 split lines (106 plus the trailing newline);
    - the header line is byte-identical;
    - exactly 74 body lines differ, all `kind: tick_digest`, which is every tick line;
    - in each, swapping the digest string gives byte-identical lines, so 0 non-digest differences. The commit's
      claim holds.
    
    Its header says `sha256/raw-4`. `tests/test_replay.py` gives 39 passed. On macOS the golden test compares no
    digest, because bit entries differ, so I ran a cross-check:
    - I recorded the session here (`record_golden`) and compared it with the committed golden. 72 of 74 tick digests
      are equal, and ticks 3 and 40 differ. Every non-digest line is equal. Only `environment` differs in the header.
    - I recorded the round-1 tree on this Mac the same way, read-only with no bytecode written. Against its own
      golden, the same ticks differ (3 and 40).
    - So the fold changed nothing about how the golden behaves across environments. The Linux-image digests
      themselves I can't reproduce here.
  - **`alley-raw3.log`, the header fixture and `schemas.txt`** are not in the fold's diff, so they are unchanged.
- **raw-4 keeps its name.** This is stated in both places:
  - the commit message: "raw-4 keeps its name although its bytes moved: no raw-4 byte stream has reached main, and
    no log recorded from 0820a521..7700091a is kept";
  - `raw4_fold.md`, "The goldens", in the same words.
- **Could the shipped path hold a pre-fold raw-4 log?** Not one that is committed. The only committed logs that
  declare raw-4 are `alley.log` (re-recorded) and the header fixture, which carries no digests.
  - **Nothing in the game writes a log.** `src/maxim_overdrive` and `scripts/` construct no `Recorder` (grep). The
    raw-4 scheme exists only on this unmerged branch, so no released build or main checkout ever wrote one.
  - **Not searched.** I didn't search the slice spikes: the sealed-set guard refused a grep that named their parent
    directory, and I didn't work around it.
  - **The residual risk.** A developer may have run a host from this branch between 0820a521 and the fold, and kept
    its log outside the tree. That log would read as valid raw-4, and its replay would report a digest difference at
    tick 1, not a version refusal. That is misleading, but it can't happen to a player, and no such log is known.
    I raise no finding.

## New findings

### Wx1 NIT: two more dead `is not None` asserts on a non-optional checkpoint field

`tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables` (lines 313–314)

`Checkpoint.fuel` is `FuelSnapshot` with no default (`checkpoint.py:58`), so `assert one is not None` and
`assert two is not None` can't fail. This is the same defect as Wr3. They were in the round-1 tree too (lines 314–315),
and I missed them then. Failure scenario: a reader takes them for a guard that a missing store is refused here, but
that guard lives in `Simulation.restore`. Fix (unverified, text only): delete both lines.

0 BLOCKER, 0 SHOULD-FIX, 1 NIT

All plants restored: `fuel_rows.py` is `cmp`-equal to its saved original after the three plants. Nothing was written
outside `R/wire/` and `R/wire-scratch/`, except the report file at `R/`. The round-1 tree was only read and run with
no bytecode written.
