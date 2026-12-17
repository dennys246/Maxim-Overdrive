# Step 5b review: Architecture and Wire integrity

Reviewer: Architecture + Wire integrity lenses. Tree: commit 2687b6f, read from the export `<scratchpad>/rev5b/tree`.
Diff: `git -C <worktree> diff origin/main...2687b6f`. Runs were made in a copy, `<scratchpad>/rev5b/arch`, with the
worktree's venv used read-only (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`). I did not open the sealed test set.

What I ran:
- `ruff check` and `ruff format --check` on `spikes/specgen1c/`: clean.
- `mypy --strict` on the six new modules (`MYPYPATH=.:specgen:../src`): clean apart from the existing missing
  `jsonschema` stubs in stage 1b's `reply.py`.
- `pytest test_specgen1c_scorer.py test_specgen1c_labels.py --cov-branch`: 66 passed. Lines not covered:
  `rescore.py:78` (the overflow replay), `runsets.py:43-44` (`current_tree`, which only the slow test reaches) and
  `scorer.py:160->162`.
- A probe (`<scratchpad>/rev5b/probe/probe_drift.py`), quoted under SF-1.

No BLOCKER. Six SHOULD-FIX, eight NIT.

---

## SHOULD-FIX

### SF-1 `runsets.py::drift` (with `runset.py::parsed_files`): growing registries count as tree drift, so reusing the panel always needs the moved-tree flag

`drift` compares the run's `files` with `parsed_files(r.entry)`. That list holds the hashes of `pipelines.yaml`,
`engine.yaml` and `panel.yaml`, and `spike_tree.stage1c` covers every `*.py` and `*.yaml` at the package root,
including `scorer.py`, `labelpage.py` and `pipelines.yaml`. But `rescore.entry` rebuilds the pipeline from the
header's parts: it finds the pack by hash and the engine by digest, and "Nothing is read from `pipelines.yaml` by
name". `pipelines.yaml` says "Later steps add theirs (T1's thinking on and off, T2, T3)", and O165c adds `engine-3`
to `engine.yaml`. O187 says a pipeline's panel is "run once and reused at later steps".

**Failure scenario (verified).** I made a p4-b3 panel run, then appended a T1 entry to `pipelines.yaml`. The run
then loads only with `--rescore-on-this-tree`:
```
after adding a later step's pipeline entry: panel-p4-b3.jsonl was run on another tree (['spike_tree.stage1c', 'files']); rescore on this one only on purpose
moved: {'panel-p4-b3.jsonl': ('spike_tree.stage1c', 'files')}
```
So from T1 on, every scoring of B3's panel, and every rescore of step P after any fold to `scorer.py` or
`labelpage.py`, needs the flag that is meant to be deliberate and rare. `rescored_on_a_moved_tree` then shows up
every time and stops telling the reader anything.

**A related hard refusal.** `instrument.yaml`'s own comment says the instrument is "frozen per step: an edit after
a step's first run is another instrument". `runsets.load` refuses a different `instrument_sha256` outright, with no
flag that can let it through. So if the instrument ever changes between steps, the earlier panel runs can never be
scored again, which contradicts O187's reuse. Trigger: the panel page (deferred), or the first edit to
`instrument.yaml` after step P.

**Fix (unverified).** Compare only what re-derivation reads: the pipeline's own pack, texts and engine entry (already
held by digest), stage 1b's frozen files, `src/`, the lock and `data/`, and the stage 1c modules on the replay path.
Leave out the registries and the scorer and page code. Alternatively, record a ruling that the brief's "on the tree
its runs recorded" means exactly this, and accept that later steps always rescore their panel with the flag.

### SF-2 `scorer.py::draw`: draws a set from an incomplete run, or from one pipeline alone

`draw` checks only that the run set is not the panel and holds exactly one batch. It does not check
`rs.incomplete`, and it does not check that both of the step's pipelines are present. Brief §7 defines a set as
"every C1 candidate of one R&D batch, both pipelines' together".

**Failure scenario.**
1. A run stops at sample 12 of 20. The owner draws `P-b01`, then finishes the run with `--resume`. The set is
   missing the late candidates. The scorer later shows them as `unlabelled_candidates`, but the set can't be
   redrawn without moving it aside (`write_set` refuses to draw over it).
2. Passing only `P-b01-p5-b3.jsonl` draws a one-arm set. The arm is then known, so the labels are not blind
   (brief §7).

Both paths exit 0. Combined with SF-3, a redraw can attach labels to the wrong samples.

**Fix (unverified).** In `draw`, refuse a run set that has `incomplete` entries or does not hold exactly two
pipeline names for the batch, unless a named flag allows it. Test both refusals.

### SF-3 `labelpage.py::substitutions` and `labels.py::header`: a label set has no identity beyond its name, so a redraw inherits the old labels

The page keeps progress in browser storage under `specgen1c-labels-<set>` and restores it by blind id (stage 1's
`restore()`: `for (const it of ITEMS) if (LABELS.includes(pl[it.id])) labels[it.id] = pl[it.id]`). The resume path
checks only the header's `label_set`. `read_labels` joins the labels file to whatever key sits in the same
directory. Ids `r001`... are ranks in a SHA-256 order of the drawn keys, so when the set's contents change, the same
id points at a different sample. `write_set` itself invites a redraw under the same name ("move it aside to draw a
new set").

**Failure scenario.** The owner labels part of `P-b01`, then redraws it after a resume (SF-2) or after a rescore
that changes the candidates. When the new page opens, browser storage fills in the old labels: `r003`'s old "yes"
lands on whatever sample is now `r003`. The owner saves, and the scorer counts those labels. Nothing refuses at any
point.

**Fix (unverified).** Put a digest of the set's key or items in every set header (items, key, labels) and in the
storage key. Have `read_labels` and the page's resume refuse a labels file whose digest isn't the key's.

### SF-4 `scorer.py::read_label_sets`: the rater is read and then thrown away

`_, found = labels.read_labels(...)` discards the rater. Brief §7: "The owner labels R&D". Brief §8: a judge labels
"only as `stage1c_j0.md` allows", which means the final test.

**Failure scenario.** A labels file written with `"rater": "judge"` for `P-b01` (the format allows it) goes into
`yes` and `c1` with no mark anywhere in the output.

**Fix (unverified).** Refuse any rater other than `owner` for an R&D set, or at least report the rater per set in
the result.

### SF-5 `scorer.py::labelled`: C1 counts every batch read, labelled or not

`"c1": _per(yes, len(outs))` divides by every sample of every batch in the run set. `read_label_sets` accepts any
subset of those batches' sets.

**Failure scenario.** Runs for batches 1 to 3 are passed with labels for batches 1 and 2 only. Batch 3's samples are
in the denominator and none of its yeses are in the numerator, so C1 is understated by about a third. The only sign
is `unlabelled_candidates`, which the owner has to notice. C1 is what the step decides on (O157).

**Fix (unverified).** Refuse `--labels` unless every batch read has its set, or compute C1 only over batches whose
set was read and name the rest.

### SF-6 `scorer.py::check`: `--check` writes no result

`check` scores twice into a temporary directory, compares the two digests and deletes both files. `--out` is never
written (verified by reading; `test_check_hands_its_children...` asserts nothing about `--out`). Brief §9 asks the
scorer to run twice and print one digest. Getting the counts takes a third scoring, which nothing ties to the digest
the check printed.

**Failure scenario.** Step P's operator runs `--check`, sees PASS, and runs again without `--check` to get the JSON.
If the tree moved between the two runs (a fold, a rescore flag), the published counts are not the ones checked.

**Fix (unverified).** On PASS, copy one child's output to `--out`. The two outputs are byte-identical when the check
passes.

---

## Wire checks that hold

- **Runner to scorer.** Every provenance key the scorer reads (`pipeline_name`, `instrument_sha256`, `draw`,
  `files`, `spike_tree`, `frozen`, `src_tree`, `lockfile`, `data_sha256`) is one `runset.run_provenance` writes. The
  header and pipeline block are read through `records.read_run`.
- **Draws.** `_check_draw` holds the draw to `runset.draw`'s record (with `for_step` for the panel) and each sample's
  prompt block to `records.prompt_record`.
- **Replay path.** `rescore` replays through `pipelines.run_sample` itself. `Recorded` checks every call's seed and
  messages digest (S-1 for every call), and a missing or extra call is refused (T3's missing round).
- **Panel keys.** Two files holding one key are refused (O187 N4), and so is a panel run made twice in two
  directories.
- **Labels.** The page writes `labels.header(LABELS, set, rater="owner")` plus rows `{id, value, reason, note?}`,
  which is exactly what `read_labels` reads. Its download name `labels.jsonl` (stage 1's `build3d.py:753`) is the
  file the scorer reads. Set names come from one builder, `labels.set_name`. Every format (run, key, items, labels)
  refuses an unknown version.
- **Plan's "Deferred here".** It matches the code for S-3 N4 (a golden in `test_specgen1c_view.py`), N-5
  (`calls_per_c1_candidate` with and without rounds), O164's per-step count, and O182 (T3 without T2 still refused
  in `pipelines._check_mechanisms`).
- **Callers.** The scorer CLI is the shipped caller of every new module. `pipelines.entry` has two callers:
  `rescore.entry` and the tests.

---

## NIT

- **N-1 `rescore.py::Recorded.__call__` (line 78).** The overflow branch (a recorded `context_overflow` answered as a
  400) has no test. The plan holds spike code to 100% branch coverage by hand. A sample whose call overflowed is a
  real path on `engine-2` (T1's calibration batch). Fix: add an overflow reply to `_runs1c`'s script.
- **N-2 `rescore.py::scored_object`.** The module's docstring says the scorer doesn't keep "a second copy of the
  loops", yet `scored_object` re-checks the scored call down three branches, each copying how its loop checks:
  `check_attempt(..., grammar=True)` as `alone.run_sample` does, `check_on_list` on the last list as
  `t2.run_geometry` does, and `round.judge(..., t2=True)` as `round.run_rounds` does. If a loop's check changes, this
  copy can drift without any error. The round branch hard-codes `t2=True` and asserts `isinstance(s, t2.Setting)`,
  so building O182's caller would fail it with an `AssertionError` traceback. Fix (unverified): have
  `alone.Sample` and `t2.Sample` carry the scored `Checked` they already hold (`best.checked`, the kept revision's),
  and read it from there.
- **N-3 `outcomes.py::Outcome.list_faults` and `stratum`, and `rescore.py::Rederived.list_faults`.** They are
  computed and never read, by the scorer or by any test. This is capability with no caller. Removing them also makes
  `scored_object` return one value.
- **N-4 `scorer.py::score`.** It both scores and, as a side effect, draws a label set (`if args.draw: draw(...)`).
  Moving the draw to `main` would leave `score` with one job.
- **N-5 `labels.py::SET_NAME`.** The pattern `(P|T[1-4])-b(0[1-9]|10)` restates `draws.R_AND_D` and the
  instrument's `max_batches: 10`, each owned elsewhere. Fix: build the pattern from those two sources.
- **N-6 `labels.py::page_prims`.** A `# type: ignore[arg-type]` passes stage 1c's `Outcome` to stage 1b's function
  by duck typing. `labelpage.py` lines 175 and 194 carry `noqa: SLF001` with no reason, unlike lines 162 and 187.
  The `sheet.jsonl` format has no reader.
- **N-7 `scorer.py::main`.** A missing run file or label directory raises `FileNotFoundError` with a traceback; only
  `FileRefused` and `FileExistsError` are caught. `check` with `--out` in a missing directory also tracebacks.
- **N-8 `stage1c_plan.md`.** Two gaps between the plan and the code:
  - The step 5 exit test still lists "a step's arms enter the panel only after its labels close". No code enforces
    it, no test covers it, and "Deferred here" doesn't name it: it defers only "the panel page". Either defer it
    there by name or test it.
  - §2 ("added outside `spikes/specgen1c/`") still lists only the view's spawn in `tests/test_isolation.py`, not the
    two spawns this step adds (`scorer.check` and the scorer-check test).
