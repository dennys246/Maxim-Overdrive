# Wire integrity review: the A-world encoding check and its reader

**Scope:** the uncommitted `spikes/person_reid_probe/encoding_check.py` and `read_encoding_check.py` on
`phase1/slice2-design` (HEAD 73faac5), read against the formats they touch: `cellfile.py`, `stage2.py` (`cells`,
`cell_settings`, `Cell.seed_for`, `build_stream`, `CODE_FILES`), `stage3.py` (`plan`, `_listing`), `read_stage2.py`
(`reading_row`, `write_csv`), `read_stage3.py`, and the committed `stage2_read/reading.csv`, `stage2/stage2_cells.json`,
`stage2/provenance.txt`, `stage3/triggers.json` and `stage3_vendor/triggers.json`. The Stage 3 listings and cell files
are on the other machine; I could not check them.

**What I ran** (outputs under `<scratchpad>/review_ec_wire/`; the smoke output copied, the in-progress run untouched):
- **The check's plan against Stage 2's record.** With `<maxim-venv>/bin/python -E -s -W error`, `encoding_check.plans`
  over both committed triggers files gives 82 `stage2`, 160 `stage3` (indices 160 to 319) and 32 `stage3_vendor`
  cells. All 82 `stage2` cells equal the committed `reading.csv` A-world rows at the same index in kind and every
  settings text, and equal the committed `stage2_cells.json` v1 entries. The index sets are equal.
- **The reader on the smoke output.** Without `--partial` it refuses ("78 read cells have no check cell"). With it,
  4 joined, 78 missing, `partial: true`; cell 3 (`centre:world`, row 3) reads `encoding`.
- **Four tampering cases** on copies: a duplicate cell file, a misnamed file, a foreign `check.json`, and a reading
  with rows removed (SHOULD-FIX 2 and 3, NIT 1).
- **Code between the runs.** `git diff d7ec179 HEAD -- spikes/person_reid_probe/stage2.py`, and Stage 2's
  `provenance.txt` hashes against the current files (SHOULD-FIX 1).
- **Stage 3's plan order before the fold.** `git show d745e86:spikes/person_reid_probe/stage3.py`: the same `CROSS`
  order as today's `ORDER`, and dedup rather than refusal, which cannot fire on these levels. So the main Stage 3 run's
  indices are today's `plan()`'s, as far as the code shows.

## Hop table

| Contract | Producer | Consumer | What the consumer gets |
|---|---|---|---|
| Cell identity: (plan, index) to `Cell` | `encoding_check.plans`: `enumerate(stage2.cells())`, and `enumerate(stage3.plan(triggers["triggered"]))` per `--stage3`, filtered to `arm == "world"` after numbering | `run_cell` (file name, head), `read_encoding_check.join` (by index within a plan) | Indices are plan indices, numbered before the A-world filter, so they match the listings. Verified for Stage 2. For Stage 3 they're today's `plan()` of the tree's triggers file, not the run's `stage3_cells.json`; a difference is caught at the join (below), not at the check. |
| Seeds and stream | `stage2.build_stream(cell, seed, ref)`, seeds 0 to 49 (`SEEDS_SELECT` 0 to 24, `SEEDS_REPORT` 25 to 49, verified), seed from `repr(cell)` | `check_seed` | The same seeds as the run whenever the `Cell` is the same: `seed_for` hashes `repr`, and `Cell`'s field order is pinned to `cellfile.SETTINGS` on import, so equal kind and settings text implies equal `repr`. The same stream only if `build_stream` and `population.py` are the run's code, which nothing checks (SHOULD-FIX 1). |
| Settings text | `stage2.cell_settings` via `cellfile.as_text` (str, None as `""`), stored as JSON strings | `read_encoding_check.attribute`, against `reading.csv` text from `cellfile.settings_of` | One function makes both sides' text: `"0.1"`, `"0.0"`, `"True"`, `"6"`, `gain_on` `""`. JSON round-trips strings exactly. Verified on all 82 Stage 2 cells. Stage 3 levels go through `stage3._value` (int, bool) and then `as_text`, the same rule the Stage 3 cell files used. Only the check's keys are compared (NIT 3). |
| Cell JSON `<out>/cells/<plan>_<index>.json` | `encoding_check.run_cell`: head (plan, index, kind, settings, code, maxim, thresholds), `none_frames`, `layers` | `run_cell` on resume (head equality), `read_encoding_check.load_check`, `attribute` | Unversioned, its keys stated in two modules (SHOULD-FIX 4). Verdicts are JSON bools (checked in the smoke file), so `meets` isn't a truthy string. On resume, a file is refused unless its head equals this run's, so code, Maxim and thresholds can't mix within one directory through the check. |
| `check.json` | `encoding_check.main`, rewritten by every invocation and shard, not atomically | `read_encoding_check.main` (`notes` only) | The last invocation's notes, `--stage3` paths and code, not tied to the cells (NIT 1). |
| `reading.csv` | `read_stage2.main` / `read_stage3.main` via `write_csv` (index, kind, settings, reading, ...) | `read_encoding_check.load_readings` (arm `world` rows, by `int(index)`) | Index, kind, settings text and `reading` as written. The reading's own `partial` flag lives in `triggers.json` / `levels.json`, which the reader doesn't open (SHOULD-FIX 3). The `code` column isn't read (SHOULD-FIX 1). |
| `attribution.csv`, `attribution.json` | `read_encoding_check.main` | people; no program yet | Unversioned; `partial` reflects only missing check cells (SHOULD-FIX 3). |
| Triggers files | committed `stage3/triggers.json`, `stage3_vendor/triggers.json` | `encoding_check.plans` (`["triggered"]` only) | No `load_triggers` check, no version check, no hash recorded; identity is the path text as typed (NIT 2). |

**Can the (plan, index) cells drift from Stage 3's?** Yes, in two ways, and both are caught, late. (a) The run read
the other machine's copies (`stage3_vendor_triggers.json`, per `chain_vendor.sh`), and the check reads the tree's.
(b) The run's `plan()` is `probe_v1`'s and the check's is today's. A different level order, or a changed centre,
`MECHANISMS` or `_value`, moves every index. The reader refuses any joined index whose kind or settings differ, and,
since `plan()` refuses two cells with equal settings, kind and settings name one cell. So a drift cannot misjoin
silently. It shows only after the check has spent its hours, as "the check and reading hold other cells" or as
missing and unread cells. Kind and settings also cover the seed, as above. The stream code does not (SHOULD-FIX 1).

## Findings

### SHOULD-FIX 1: nothing ties the check's streams to the run's code, and Maxim is recorded only as `1.3.4`

`encoding_check.py` (module docstring: "so the vectors are the ones its online layers saw"), `read_encoding_check.py::load_check`,
`read_encoding_check.py::attribute`.

The check rebuilds every stream with today's `stage2.build_stream` and `population.py`, and embeds it with whatever
`maxim.similarity.encoder._sensor_embed` the venv holds. It records today's hashes (`code`) and the distribution
version (`maxim`). The reader checks only that the check's cells agree with each other. It never compares them with
the code the online cells were computed by: `reading.csv`'s `code` column, or `stage2/provenance.txt`, or the Stage 3
run's `out3/provenance.txt`. The seed-0 self-check compares `leader_labels` with `stage2.ideal_labels` on the same
rebuilt stream. It shows the two clustering implementations agree; it says nothing about whether the stream is the
run's.

What I found by hand. Stage 2 ran on `stage2.py` 398dfa65 (`provenance.txt`), and the check runs on 9e38bcc9.
`population.py` and `stage1.py` match. The `stage2.py` diff touches `_environment` only by adding `shared` and a
refusal; the `drawn` and `fixed` branches consume the same draws. So the Stage 2 streams are the run's, but that rests
on a diff a person read. For Stage 3, the 160 + 32 cells were computed by `probe_v1`, whose hashes are only on the
other machine; I could not check them. 160 of the 161 Stage 2 rows read `unrecorded (see provenance.txt)`, so the
reading itself can't supply the comparison. The pymaxim install is editable (`direct_url.json`: `editable: true`), so
`1.3.4` names no commit. A moved checkout under the same version string passes the reader's uniformity check.

**Failure scenario:** a fold edits `population.draw_population` or `build_stream` (a new place rule that draws one
more number), and the check is rerun into a fresh directory. Every cell is consistent with every other, every join
passes on kind and settings, and the attribution is computed on streams the online layers never saw. It is
published as "encoding" or "online" for row 3.

Proposed fix (unverified): record the Maxim commit as the probe's other provenance does. In the reader, compare
the stream-producing files' hashes (`population.py`, `stage1.py`, the stream part of `stage2.py`) with the run's
recorded ones, and refuse a mismatch; or state the gap in the notes as a known, hand-checked assumption, with this
diff's result.

### SHOULD-FIX 2: a duplicate or misnamed cell file is read silently, last one wins

`read_encoding_check.py::load_check`, `read_encoding_check.py::join` (`mine = {c["index"]: c ...}`).

`load_check` reads every `cells/*.json` by its content and checks neither the file name against
`f"{plan}_{index}.json"` nor uniqueness. `join` builds a dict by index, so a second file for the same cell replaces
the first, in sorted-name order. The probe's own format owner refuses exactly this for the CSV cells
(`cellfile.planned_files`: "two files for cell", stray names).

**Verified:** I copied the smoke output, added `cells/stage2_3.old.json` (same code, `verdicts_fine.meets_band`
flipped to true) and read it with `--partial`. rc 0, cell 3 attributed `online` instead of `encoding`, no warning.
I renamed `stage2_3.json` to `stage2_999.json`: it was read as cell 3, no warning.

**Failure scenario:** `run_cell`'s own refusal says "move it aside to rerun". An operator moves the refused file
inside `cells/` under a `.json` name (`stage2_3.prev.json`, or a Finder copy `stage2_3 copy.json`). With different
code, the reader's uniformity check refuses, which is loud. If the code is the same (a copy brought back from the
other machine, or an edited file), whichever sorts last is read. The `.tmp` files don't hit this:
`<name>.json.<pid>.tmp` doesn't match `*.json`.

Proposed fix (unverified): refuse a file whose name isn't its content's `plan_index`, and refuse two files for one
(plan, index).

### SHOULD-FIX 3: a partial reading reads as complete, and a complete check can't be read against a partial one

`read_encoding_check.py::load_readings`, `read_encoding_check.py::join`, `read_encoding_check.py::main` (`"partial": bool(missing)`).

"Complete" is measured only against the A-world rows `reading.csv` happens to hold. `reading.csv` carries no partial
flag. `read_stage2` and `read_stage3` record theirs in `triggers.json` and `levels.json` (`partial`, `missing`),
which this reader never opens.

**Verified:** I wrote a `reading.csv` holding only rows 3, 152, 154 and 160, and read the 4-cell smoke check against
it without `--partial`. rc 0, "4 cells joined, 0 missing", `attribution.json` `partial: false`.

**Failure scenarios:** (a) `read_stage3 --partial` while Stage 3 still runs, plus a check run restricted
(`--only` or one shard) to the cells read so far. The attribution says complete and its counts read as Stage 3's.
(b) The likelier path, a full check against a partial Stage 3 reading, is refused ("cells ... have no A-world reading
row") even with `--partial`. So `--partial` covers only one direction, and the workaround an operator reaches for is
scenario (a).

Proposed fix (unverified): carry the reading's `partial` and `missing` into the join, from its `levels.json` or
`triggers.json`, and mark the output partial when either side is.

### SHOULD-FIX 4: the cell JSON, `check.json` and the attribution files are unversioned, with their keys stated twice

`encoding_check.py::run_cell`, `encoding_check.py::main`, `read_encoding_check.py::load_check`, `read_encoding_check.py::attribute`.

The cell JSON is a persisted format, written into `docs/design/research/person_reid_probe/encoding_check/` (the full
run in progress writes there), and another program reads it. CLAUDE.md: "Every format is versioned ... Readers refuse
versions they don't know, loudly." The probe meets that rule elsewhere: `cellfile.LISTING_VERSION` with
`read_listing`'s refusal, and `triggers.json`'s `"version": 1`. Its CSV cells are held by a header check in one
owner module. This format has neither a version nor an owner. `encoding_check` writes the keys (`layers`,
`verdicts_fine`, `sel_fine`, `auc`, `none_frames`, `code`, `maxim`, `settings`), and `read_encoding_check` restates
them (B36: the copy an edit misses goes stale). A changed meaning under the same key isn't refused, as the field
`merge_p20_nontwin` already shows: it now holds the cell's own P, and only a note says so. A missing key is a
traceback, not a stated refusal. The code hash only partly stands in for a version, since the reader never compares
it with a known value.

**Failure scenario:** a fold changes `verdicts_fine` to read Stage 1's protocol selection, or renames a layer. Cells
from before and after sit in different directories and each reads clean. An older committed directory is read by the
new reader with no refusal, and its attributions mean something else.

Proposed fix (unverified): a version field in each written JSON, refused by the reader when unknown, with the key set
stated in one place both scripts use.

### NIT 1: `check.json` belongs to the last invocation, is written non-atomically, and isn't tied to the cells

`encoding_check.py::main`, `read_encoding_check.py::main`.

Every shard and every `--only` run rewrites `check.json` with its own `--stage3` list and code. The reader takes
`notes` from it and checks nothing else. **Verified:** a `check.json` with foreign `code` and `stage3` was read
without remark. Shards starting together write it at once with `write_text`, which isn't atomic, so a reader at that
moment can hit a truncated file. That fails loudly, as a JSON error.

### NIT 2: the triggers files' identity is a relative path, and plan drift is found only after the compute

`encoding_check.py::plans`, `encoding_check.py::main` (`meta["stage3"]`).

The check records `--stage3` as typed: `stage3=../../docs/.../stage3/triggers.json`, relative to the cwd. It records
no hash, and doesn't run `stage3.load_triggers` (version, the `triggered` plus `not_run` set). It doesn't read the
run's `stage3_cells.json` when that is at hand. The join catches any drift, so this is cost and audit, not
correctness. A wrong file (for example `stage2_read/triggers.json`, with all 13 levels in another order) costs the
whole run before the reader refuses it.

### NIT 3: settings are compared over the check's keys only

`read_encoding_check.py::attribute`: `any(row[k] != v for k, v in cell["settings"].items())`. A check cell whose
`settings` lacks a key, or is `{}`, from other code or a hand edit, joins on kind alone. Comparing the key sets closes
this. Unverified.

### NIT 4: the atomic write doesn't fsync, and an interrupted cell leaves its `.tmp`

`encoding_check.py::run_cell`. `tmp.replace(path)` is atomic within the directory, and the pid suffix keeps parallel
writers apart. If power is lost after the rename but before the data reaches disk, the file can be empty; resume and
the reader then fail loudly on JSON, not silently. A killed run leaves `<name>.json.<pid>.tmp` in `cells/` forever.
No glob reads it, but it's clutter in a committed directory.

## What holds

- Indices are numbered before the A-world filter, so they are the plan indices. Verified against the committed Stage 2
  listing and reading for all 82 cells.
- Kind plus settings text is a full cell identity: it fixes `repr`, hence the seeds. The reader refuses any joined
  index where either differs, so the triggers drift in the question cannot misjoin silently.
- Text forms agree on both sides because both go through `cellfile.as_text`: floats as Python's str, bools as
  `True`/`False`, `gain_on` None as `""`. Verified on Stage 2.
- On resume, a file holding another cell, other code, another Maxim version or another grid is refused. The reader
  refuses cells of mixed code or Maxim, check cells of a plan no `--read` names, and check cells with no reading row.
- `.tmp` files are invisible to the reader's glob. Missing check cells are refused unless `--partial`, which records
  them.

**Counts:** 0 BLOCKER, 4 SHOULD-FIX, 4 NIT.

