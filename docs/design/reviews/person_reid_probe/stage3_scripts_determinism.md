# Review: Stage 3 scripts of the person re-ID probe, Determinism and replay lens (with concurrency)

**Reviewed:** `git diff 9f8f381..HEAD -- spikes/person_reid_probe/` on `phase1/slice2-design` (HEAD e10215b). The diff adds `read_stage2.py`, `stage3.py` and `read_stage3.py`. For context I read `stage2.py` (`Cell.seed_for`, `run_seed`, `summarize`, `_write_cell`, `_check_resumed`, `main`'s sharding), `population.py`, protocol §5–§7 and §10, `stage3/triggers.json` and `stage2/provenance.txt`. I also checked Maxim's `similarity/ec.py` and `encoder.py` at 0dd412e4 for clocks and randomness.

**What I ran.** Outputs are under `<scratchpad>/review_s3_det/`. Nothing in the repo was edited, and I ran no more than one Maxim process at a time.

1. `plancheck.py`, in Maxim's venv. It checks the plan, the reuse map, how seeds react when triggers.json is shuffled, collisions between hypothetical triggers, and that the shards are disjoint.
2. The same cell in two different plans, through the real `stage3.py` at 50 seeds:
   - Plan A: `tA.json` (person p=5 only), `--shard 30/31`, so index 31.
   - Plan B: `tB.json` (person n=4, then person p=5), `--shard 61/62`, so index 63, and with `PYTHONHASHSEED=12345`.
3. `read_stage2.py` on the real Stage 2 output: run twice, and once with a duplicate cell file added.
4. `read_stage3.py --partial` on both plans' outputs, and on a copy of one with its cell file truncated.

## Findings

### SHOULD-FIX 1: a truncated cell file is accepted by both resume and the reader

**Where:** `stage2.py::_check_resumed` (called from `stage3.py::main`) and `read_stage2.py::load_cell` / `_layer` (called from `read_stage3.py::load_planned`).

**Failure scenario.** The Stage 3 run is on a remote machine, so its `cells/` directory has to be copied back. If that copy is interrupted while writing in place (as `scp` does), it leaves a cell CSV that ends mid-row. The same can happen after a power loss following `tmp.replace()`, because `_write_cell` never fsyncs.

- `_check_resumed` only checks that the `grid` value of the shipped rows matches. Any file that still holds one complete shipped row passes, so resume skips the cell for good.
- `_layer` builds `rates` from whatever rows are present, and checks nothing else.

The result is a cell read on fewer thresholds than it ran, with no error.

**Evidence.**
- I took my plan A file (129 lines: a header, 114 ideal rows and 14 shipped rows), cut it to 126 lines and cut the last row in half.
- `stage2._check_resumed(path, EXTENDED)` returned normally ("resume accepts truncated file").
- `read_stage3.py --partial` then read the cell and exited 0, printing a full reading row (`reading 5, extended 0.95/0.96 ...`).
- It only stays silent while the selected pairs' thresholds survive the cut. Otherwise `rate()` raises `KeyError`.

**Proposed fix (unverified).** In `_layer` (or `load_cell`), refuse a layer whose number of rows differs from `len(first["grid"].split(","))`, and apply the same rule in `_check_resumed`. Both stages share these readers, so the one change covers Stage 2's committed files as well.

### SHOULD-FIX 2: each level's reused cell is the draw that triggered it, on other seeds, and the notes say otherwise

**Where:** `stage3.py::reused` and `stage3.py::NOTES`.

`Cell.seed_for` hashes `repr(self)`, and `kind` is part of that, so the seeds depend on the kind.

- **Plan.** There are 352 cells, and 11 of them are reused: exactly one per level. In each case it is the cell whose mechanisms, ranges and sigma_w equal the arm's centre, and it maps to that level's own Stage 2 `oat:` cell (for example, Stage 3 index 1 maps to Stage 2 index 132 `oat:n=4`, and 321 maps to 135 `oat:p=500`).
- **Seeds.** For all 11, `seed_for(0)` differs from what the `s3:` kind would give (checked in `plancheck.py`).

So the reused cell measured the same settings on a different seed stream. That is fine for determinism, because the result is still a pure function of the plan. It matters in two other ways.

- **The note is false for these cells.** `NOTES[2]` says "Seeds come from the cell's description, kind 's3:<factor>=<value>' included". For the 11 reused cells the kind is `oat:...`.
- **Selection bias.** Each reused cell is the measurement that made its level trigger, chosen because it fell outside the centre's range or changed its reading. In the Stage 3 table, the one cell per level at the centre's mechanisms carries that selection. The other 31 are fresh draws. It is a mild winner's-curse effect on exactly the cell that anchors each level against its arm's centre.

**Fix options (unverified).** Either option is the owner's call.
- Disclose it: state in `NOTES` and in results.md that the reused cell is the triggering draw, on `oat:` seeds.
- Or rerun those 11 under `s3:` kinds. The cost is 11 cells, one of them person P = 500, which is the expensive one.

### SHOULD-FIX 3: a stray file in a cells directory silently changes the Stage 2 reading

**Where:** `read_stage2.py::main`, `read_stage2.py::paired` and `read_stage3.py::counterparts`.

All three glob `*.csv` and do not check that indices are unique. `read_stage3.py::_file` does refuse duplicate indices, so the two readers are inconsistent.

**Failure scenario.** A copy named `012_cross copy.csv` (as Finder makes) or a leftover from an earlier run lands in `stage2/cells/`. `paired` groups cells by settings and keeps a group only when it has exactly two members. A third member makes the reader drop that pair silently. In `counterparts`, the `cross[...]` dict is overwritten by whichever file sorts last.

**Evidence.** I copied `stage2/` and added `012_cross copy.csv`, a duplicate of `012_cross.csv`. `read_stage2.py` exited 0. `cells_read` went from 160 to 161, and every crossed factor in `comparisons.json` went from 64 pairs to 63. `reading.csv` gained a row.

**Proposed fix (unverified).** Refuse two files with the same `index`, as `_file` already does. Optionally, also check `cells_read` against `len(stage2.cells())` (160).

### NIT 4: dedup keeps the first trigger's kind, so seeds would depend on the order of triggers.json

**Where:** `stage3.py::plan`.

When two triggers produce the same settings, the surviving cell takes the first trigger's kind. That kind sets its seeds and its file name, and `read_stage3.py::_factor` files the cell under that level only. The other level then shows fewer cells.

- **Evidence.** With hypothetical triggers `sigma_w=0.4` and `ranges=loose` (person), the shared cell's kind is `s3:sigma_w=0.4` in one order and `s3:ranges=loose` in the other.
- **Why it doesn't fire today.** Stage 2's one-at-a-time factors (n, p, stress, twins, names, e, place) never include a crossed factor, and none takes its centre value. So the dedup has no effect on the committed triggers (352 = 11 × 32, no collisions).

**Fix.** Either `plan` refuses a collision outright, or it builds the kind from the settings (unverified).

### NIT 5: start-up writes are not atomic, and resume does not look past the file name

**Where:** `stage3.py::main`.

- **Start-up writes.** All four shards rewrite `stage3_cells.json` and `implementation_notes.json` with `write_text`, which is not atomic. The content is identical across shards, so concurrent writers converge.
  - A `read_stage3.py --partial` run while a shard restarts can read a truncated JSON. That fails loudly.
  - A shard relaunched with a different triggers file silently replaces the plan that every other shard is writing against.
- **Resume.** It matches only the name `<index>_<kind>.csv` plus the grid. After the triggers are reordered (320 of 352 indices change when shuffled), resume recomputes into new names. `read_stage3` then refuses the duplicate indices, which is loud and acceptable.

**Fix (unverified).** Refuse to start when an existing `stage3_cells.json` differs from the new plan.

### NIT 6: one key order in levels.json depends on the plan order

**Where:** `read_stage3.py::_levels`.

`counterpart_to_level` is `dict(Counter(...))` in row order, which follows the plan index. The rest is sorted. The content is the same for any plan, but the bytes are not. Fix: wrap it in `sorted()`, as `readings` already is.

## Checked and found sound

- **A cell depends only on its settings and kind.** It does not depend on its index, the plan order, its shard, the shard count, the other levels, or Python's hash seed.
  - Evidence: plan A index 31 (`--shard 30/31`) and plan B index 63 (`--shard 61/62`, different plan, different neighbour, `PYTHONHASHSEED=12345`) wrote byte-identical files (`cmp` IDENTICAL, sha1 `faa5946766…`).
  - `read_stage3` gives the same row for both, apart from the indices (reading 5, counterpart Stage 2 index 66, delta −0.1266).
- **Seed derivation.** It is SHA-256 of `repr(Cell)` plus the seed number. There is no builtin `hash()` and no index. A shuffled triggers.json gives the same cell set and the same seed for every setting.
- **The plan is deterministic.** It is a pure function of triggers.json and `stage2.cells()`, with no sets iterated. The four shards over the 341 cells that run are disjoint and complete (86/85/85/85).
- **The reuse map is right, apart from the seed point in SHOULD-FIX 2.** Stage 2 has cells with duplicate settings (0 and 12; 3, 100 and 156; 152 and 155; 153 and 157). `setdefault` takes the first, which for every Stage 3 reuse is the level's own `oat:` cell. `read_stage3` refuses a reused file whose settings differ from the plan, so drift in `stage2.cells()` would fail loudly.
- **Wall time feeds no result.** `perf_counter` only feeds timing.jsonl and `SeedResult.seconds_*`, which `summarize` doesn't write. Nothing in the diff reads Stage 3's timing.jsonl, and `--estimate` reads Stage 2's. The byte-identical rerun confirms this.
- **Maxim's EC and encoder** (0dd412e4):
  - `uuid4` node ids are mapped to labels in order of first appearance, and prototypes are found by argmax over rows in insertion order, so the ids never order anything.
  - `time.time()` in ec.py runs only under an active sim_logger, which the probe never starts.
- **Appends to timing.jsonl.** Each line is one short write on a file opened with `"a"`, and nothing reads the file for results.
- **Cell files.** They are written to a `.tmp` file and renamed into place, so a crash mid-write leaves only the `.tmp`, which neither resume nor the readers' `*.csv` glob ever sees. Shards own disjoint indices, so no two shards write the same cell. Torn files remain possible after a power loss or an in-place copy (SHOULD-FIX 1).
- **Readers.** Both glob with `sorted()`. A second run of `read_stage2.py` gave identical output (`diff -r` clean). Its triggered set equals `stage3/triggers.json`'s `triggered` plus `not_run`, the two are disjoint, and 160 cells were read.

**Residual risk, not a finding.** I confirmed byte-identity on this Mac only, with one process at a time. Float BLAS calls in Maxim's EC could round differently under a different thread count or library on the remote machine. The project promises only the outcome class across machines, and the 11 reused Stage 2 cells came from that same remote machine (`provenance.txt`).
