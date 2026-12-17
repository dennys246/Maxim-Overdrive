# Step 5a, Executor lens

Reviewed in my export at 9f2fb0b (`rev5a/exec`). The four touched test files pass unmodified (alone 14, draws 54,
runset 18, records 108). Everything below was run there. Files under `spikes/specgen1c/` unless a path says otherwise.

## Equivalence of `alone.run_sample` with `specgen1b/loop.py::run_sample` (read and checked)

Holds for a local arm. The seeds match: `call_seed(s, GEOMETRY, attempt)` is `protocol.retry_seed(attempt, s)`, and
`RETRIES` is `load_instrument().retries`, the same file as `inst.retries`. `check_attempt` gets the same finish
(overflow becomes `length`), `grammar=True` and `schema=None` (stage 1b's `full` is None for a local arm). The rules
are the same: `loop.ends`, `loop.fed` and `loop.scored`. The conversation is built the same way. Only stage 1b's
hosted empty-reply break is missing, and `Setting.__post_init__` refuses hosted arms, so that path can't run here.
The differences are the brief's: `request.body` and `sentences_1b.yaml`.

## Findings

### SHOULD-FIX 1: `runset.py::run`, a torn last line makes the run impossible to resume

**Scenario:** the runner is killed by SIGKILL, OOM or power loss while it writes a sample line. A thinking-on line
holds tens of KB of `reasoning`, and `TextIOWrapper` writes it in 8 KB chunks, so the line can end half-written.
`--resume` then calls `records.read_run`, which refuses the whole file.

I reproduced this: three samples written, then a partial line appended. `--resume` exits 2 with "line 5: not strict
JSON". No flag or documented step recovers the run's good samples, which contradicts the module docstring: "a run
that stops keeps what it made."

**Proposed fix (unverified):** on resume, drop an unterminated final line (no trailing `\n`) and say so. Or write
each line with one `os.write` of the encoded bytes. Either way, add a test for it.

### SHOULD-FIX 2: `runset.py::run`, samples are written before anything checks them

`records.sample_record` builds the record and `run` appends it straight away. The only check is the
`records.read_run(path)` call after the loop ends.

**Scenario:** a writer bug yields a sample the reader refuses. The bad line is already on disk. The runner exits 2
("refused") only after the whole batch is spent, and every later `--resume` is refused because the file no longer
reads. That breaks the module's own pattern: "a writer refuses the block the reader would (review T-SF)".

Also, mutation M10 below shows the end-of-run `read_run` is never shown to fire by any test.

**Proposed fix (unverified):** call `records.check_sample(rec, …)` and `check_mechanisms_ran(...)` on the
JSON-round-tripped record before writing it. Add a test with a fake pipeline sample the reader refuses: no line is
written, the exit is 2, and resume still works.

### SHOULD-FIX 3: `runset.py::summary` / `main`, after a resume the summary counts only this invocation

**Scenario (reproduced):** batch 5 fails after 7 samples, then `--resume` finishes it. The resume prints
`"samples": 13, "calls": {"geometry": 13}` for a 20-sample run. Its token, wall-time and list-refusal counts (O164)
are also only this session's. Nothing in the output says the counts are partial.

The module docstring says it "prints the run's calls by role, tokens and wall time". The runner already reads the
file back at the end, so the summary can come from that read: `summary(records.read_run(path)[1])`. Fix unverified.

### SHOULD-FIX 4: the alone tests can't fail when the scored index is wrong

`tests/test_specgen1c_alone.py::SCRIPTS`: every script's scored attempt is also its last attempt.

**Mutation M3:** `Sample(tuple(records), len(records) - 1)` in place of `loop.scored(records)` leaves all 14 tests
green. The script that tells them apart is a sample that passes M1 early and then never parses. Stage 1b's rule
(W2: "the last that passed M1") scores attempt 0; the mutant scores attempt 3.

**Fix (verified):** I added `"m1_then_unread": [OVERLAP, UNREAD, UNREAD, UNREAD]` to `SCRIPTS`. It passes on the
shipped code (16 passed), and M3 turns it red.

### SHOULD-FIX 5: the draws tests can't fail when the per-stratum fill is removed

`draws.py::draw_panel` adds one prompt for each possible stratum the owner's prompts leave empty, and the tests
never exercise that step.

**Mutation M8:** replacing `chosen.append(pick)` with `pass` leaves all 54 draws tests green. With seed 4000, the
first glass prompt is among the first seven drawn anyway, so `panel.yaml` still redraws identically. The test that
claims "exactly one glass prompt joins first" only asserts `>= 1` glass prompt.

The brief's guarantee (§7: "at least one per dev stratum except `impossible`") is therefore untested.

**Fix (verified):** a test over `panel_seed` 4000 to 4009 with `panel_owner=("m23",)` and `panel_prompts=4` that
asserts every possible stratum appears. It passes on the shipped code and goes red under M8.

### SHOULD-FIX 6: `draws.py`, batches leave out the 23 impossible-stratum dev prompts, and no record covers it

Brief §7 draws batches "from the 150-prompt dev pool less the panel's prompts". `batch_ids` draws only from the four
possible strata, which removes 23 of the 150 (dev pool: mixed 38, furniture 37, barriers 30, impossible 23,
glass 22). The docstring justifies this as "plan step 5, a choice where the brief is silent". But:

- the brief is not silent on the batch pool;
- neither plan step 5 nor plan §3 records the choice (no hit for `impossible` anywhere in `stage1c_plan.md`).

The choice may be the right one, since stage 1b's `slice_ids` made the same choice. As shipped, though, it is an
unrecorded change to the draw the brief specifies, and it moves which prompts step P samples. It needs a §3 entry
and an owner ruling, or the code should follow the brief.

### SHOULD-FIX 7: `records.py::STEPS` contradicts plan §3 item 16 (ruled)

The plan's choice 16 reads: "steps are `P`, `T1` to `T4` and `final` (the replay check and the panel have their own
records)". This diff adds `"panel"` to the `specgen1c-run` v1 step vocabulary, so panel runs are run files, and does
not edit §3.16. The records docstring still says a key is "(step or `final`, …)".

Either the plan's ruled text or the code is wrong. Under one owner per contract, the reader's vocabulary and the plan
must say one thing.

### NIT 1: `pipelines.py::_check_values`, an unhashable `arm` or `model` crashes

Verified by running it: a pipelines.yaml entry with `arm: [B3]` or `model: [R]` raises `TypeError: unhashable type`
from `raw["arm"] not in ARMS`. That is a traceback, not a `FileRefused`; `runset.main` doesn't catch it. Check
`isinstance(..., str)` first, as `_entry` already does for `engine`.

The "thinking, t2 and t3 are flags" message also opens with an unrelated clause about the engine.

### NIT 2: `instrument.py`, `max_batches` is read and never enforced

The instrument requires `max_batches` and the brief says "at most 10 batches per step", but `draws.batch_ids` and
`runset.draw` accept any k ≥ 5 for any step. Nothing counts a step's batches. Either enforce the limit (for example,
count the step's existing run files in `--out`) or say that the operator holds it.

### NIT 3: `runset.py::run`, nothing tests `out.flush()`

**Mutation M6** (flush removed) stays green, because `CallFailed` unwinds through the `with` block, which flushes
anyway. Flushing protects only against a kill, which no test simulates. Expected; noted so nobody counts it as
guarded.

## Mutations run (in my export, each reverted afterwards)

| # | Mutation | Test file | Result |
|---|---|---|---|
| M1 | `alone`: geometry seed with no `attempt` | alone | red |
| M2 | `alone`: stage 1b's default sentences fed back | alone | red (the marked-closing test) |
| M3 | `alone`: scored = last attempt | alone | **green**: SF4; red with the added script |
| M4 | `runset.run`: no skip of done keys on resume | runset | red (duplicate key) |
| M5 | `runset._resumed`: header comparison removed | runset | red |
| M6 | `runset.run`: `out.flush()` removed | runset | green: NIT 3 |
| M7 | `draws.batch_ids`: panel prompts not excluded | draws | red |
| M8 | `draws.draw_panel`: per-stratum fill removed | draws | **green**: SF5; red with the added test |
| M9 | `records._check_pipeline`: `check_decoding` removed | records | red |
| M10 | `runset.run`: final `read_run` removed | runset | green: part of SF2 |
| M11 | `alone`: `grammar=False` | alone | red |

## Checked and found sound

- **Double writes on resume:** none. Done keys are skipped, and `read_run` refuses duplicates (M4 is red).
- **A file the reader refuses after `CallFailed`:** none. The partial sample is never written, and the file read
  back has 7 samples.
- **A header that differs on resume:** refused (M5 is red). The header round-trips through strict JSON byte-equal
  under `sort_keys`.
- **The stage 1c spike-tree hash:** excludes `runs/`, because `provenance.spike_tree` globs only `*.py`, `*.yaml`
  and `packs/`. A run's own file can't change its header.
- **Every refusal in `_start`:** happens before the first POST and before `--out` is created.
- **The panel draw and seeds:** as the brief specifies. The batch draw mirrors stage 1b's `slice_ids`, with
  `1000 + k`.
- **The summary's list refusals:** count step-0 faults on any call, as the plan's §3 (8) intends. T2's geometry
  calls carry only stage 1b's faults and `parts_count` (step 6), so no list refusal is counted twice.
