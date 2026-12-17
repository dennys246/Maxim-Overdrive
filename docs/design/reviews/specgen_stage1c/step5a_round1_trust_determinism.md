# Step 5a review: Trust boundary and Determinism and replay

Reviewer: Trust boundary + Determinism lens. Tree: my export of 9f2fb0b (`rev5a/trust`). Probes were throwaway tests
under `spikes/specgen1c/tests/` in the export, run with the step-5 venv (read-only), then deleted.

**No BLOCKER.** The draws, seeds and digest hold up: see "Checked and clean" at the end. There are five SHOULD-FIX
and four NIT findings.

## SHOULD-FIX

**TD-1. `runset.py::_resumed` accepts samples outside the draw.** `records.read_run` holds each sample to the
header's (step, pipeline, prompt set) and refuses duplicate keys. It never checks that a sample's (prompt_id, seed) is one of
the draw's pairs, or that its `prompt` block matches the pool row. `_resumed` adds no such check, so on `--resume` a
foreign sample stays in the file, and the file then passes its own reader at the end of `run`.
*Scenario (ran):* finish `P-k05-p5-b3.jsonl`, append a copy of sample 0 with `prompt_id` set to `m23` (a panel prompt),
then `--resume`. Exit 0, and the batch file holds 21 samples, one of them a panel prompt the brief says never enters a
batch. The same happens with a sample from another batch file of the same step and pipeline (concatenated files) or at a
non-schedule seed. The scorer (5b) would count it.
*Fix (unverified):* in `_resumed`, refuse any key not in `{_key(head, row, seed) for row, seed in d.rows}`, and any
`prompt` block that isn't `sample_record`'s for that row. Add a test per path.

**TD-2. `pipelines.py::_check_values` leaks `TypeError` on an unhashable `arm` or `model`.** `raw["arm"] not in ARMS` and
`raw["model"] not in models` are dict membership tests, run before any type check.
*Scenario (ran):* `arm: [B3]` in an entry raises `TypeError: unhashable type: 'list'`, and `model: {a: 1}` raises the
same for a dict. `runset.main` doesn't catch `TypeError`, so the operator gets a traceback instead of exit 2. The
charter requires every rejection path of every loader to give `FileRefused`. `view` (tuple membership) and `engine`
(checked as a string first) are refused correctly.
*Fix (unverified):* check `isinstance(raw[k], str)` for `arm` and `model` before the membership test, as `_entry`
already does for `engine`. Add the two cases to `test_the_pipelines_reader_refuses_what_isnt_its_format`.

**TD-3. `host.py::check_endpoint` leaks `ValueError` on a malformed IPv6 host.** `urllib.parse.urlsplit` itself
raises `ValueError("Invalid IPv6 URL")` for `http://[::1`, and that call is outside the `try`, which guards only
`.port`.
*Scenario (ran):* `runset --endpoint http://[::1 ...` gives a `ValueError` traceback, not `EndpointRefused`, exit 2.
This was already true of replay's `_check_endpoint`. The move to `host` puts it on the new runner's path too, and its
docstring promises "every runner checks its `--endpoint` here".
*Fix (unverified):* put `urlsplit` inside the `try`, and add the case to
`test_a_mistyped_endpoint_and_an_unknown_pipeline_are_refused`.

**TD-4. `instrument.py::Instrument.max_batches` is read and never enforced, and one k can serve two steps.** The brief
(§7) says at most 10 batches per step, with k continuing. `instrument.yaml` documents `max_batches: 10`, and nothing
reads it. `draws.batch_ids` checks only `k >= first_batch`.
*Scenario (ran):* `--step P --batch 99` exits 0. `--step T1 --batch 99` also exits 0, and draws the same 20 prompts
(`P-k99` and `T1-k99` hold identical prompt lists). Two steps can be judged on one batch, and a step can run more than
ten batches, with nothing refusing it. The instrument also implies a check that doesn't exist.
*Fix (unverified):* this needs a decision, not a guess: either the runner refuses k past a bound derived from
`first_batch` and `max_batches`, or the 5b scorer refuses a step with more than `max_batches` k's and a k shared across
steps (the runner can't see other steps' files without a convention for where they live). Until then, the yaml comment
should not read as enforced.

**TD-5. `runset.py::_start` records `--weights-sha256` without checking its format.** It only applies
`.strip().lower()`. The header's provenance is opaque to `records.check_header`, so anything goes.
*Scenario (ran):* `--weights-sha256 oops` exits 0, and the header records `"weights_sha256": "oops"` as the model's
measured weights. A typo is frozen into the run's provenance, and a later `replay` against the true weights refuses
for the wrong reason.
*Fix (unverified):* refuse a value that isn't 64 hex characters (`records.SHA256_HEX`) before any call, with a test.

## NIT

**TD-6. `draws.py::read_panel` lets a hand edit of `seeds` through: `False == 0`.** `raw != panel_record(...)` is
Python equality, and `True == 1`.
*Scenario (ran):* `seeds: [false, true, 2]` in `panel.yaml` is accepted. This is harmless today, because the runner
takes its seeds from the instrument, not from the file. But the module says the file "can't be edited by hand".
*Fix (unverified):* compare `json.dumps(raw, sort_keys=True)` with the record's dump, or type-check the seeds.

**TD-7. `runset.py::run` cannot resume after a torn last line.** The docstring says "a run that stops keeps what it
made". That holds for `CallFailed`, but a write cut off partway leaves a partial last line: `ENOSPC` mid-line, or an
interrupt during a multi-syscall write, which is likely with thinking-on replies past the 8 KiB buffer.
`read_run` then refuses the whole file, and `--resume` exits 2 (ran: I truncated the last line by 40 bytes, and resume
exited 2 with "not strict JSON"). The only recovery is a hand edit of a run file. Either say so, or have resume drop
only an unterminated final line (one with no `\n`) and name it.

**TD-8. `host.py::check_endpoint` accepts `http://a b:80`.** A space in the host passes, and the connection then fails
as `CallFailed`, exit 3. That is "the server failed", which is exactly the misreading the check exists to prevent.
Low impact.

**TD-9. `instrument.py::read_instrument` and `runset.py::parsed_files` hash a second read of each file, not the
bytes that were parsed.** The parse and the hash are separate reads, and the cached loaders parse earlier than the
header hashes. An edit in that window gives a header hash that names bytes the run never used. The window is small in
a single-process run. Hashing the bytes once and parsing those bytes would close it.

## Checked and clean (with what ran)

- **Draws are pure and stable.** `draw_panel` and `batch_ids` iterate the pool in file order and seeded numpy
  permutations. Sets serve only membership tests. I ran the panel, batches k = 5..24, and the full headers of a batch
  run and a panel run under `PYTHONHASHSEED=0` and `12345`. Both runs gave one digest (`11f8001a…`).
- **Seeds follow the brief's schedule.** Batch k uses `default_rng(1000 + k)` from k = 5. The sample seed is 0. Panel
  seeds are 0, 1 and 2. Geometry calls go through `seeds.call_seed`. Only `impossible` is excluded from the draws
  (pool: 37/30/22/38 possible, 23 impossible), as the plan records.
- **The pipeline digest splits on every behavioural input.** I computed `pipelines.block` digests for pack 4 vs 5,
  thinking off vs on, engine-1 vs 2, T2, T3 with view-1 and T3 with view-1a: all seven differ.
  `records.check_decoding` refuses a decoding without `thinking`, on both the writer and the reader side. The `model`
  in the digest is the arms.yaml key, not the file; that is sound only because arms.yaml is stage 1's frozen file.
- **Clock and randomness.** The real clock is reached only in `runset.main` (newly listed in `SPIKE_HOST_CALLERS`)
  and `replay.main`. The changed modules hold no other `time`, `random`, `datetime`, environment or `uuid` read.
- **Resume refusals.** An edited header and an instrument edit (its SHA is in the header) are refused. A rerun
  without `--resume` never overwrites. Real provenance (`simcore_commit`, the stage 1c spike tree, which includes
  `pipelines.yaml`) can move between a run and its resume. That counts as real provenance, not noise. The spike tree
  doesn't cover `runs/`.
- **Coverage.** Branch coverage of draws, instrument, pipelines, records, alone and runset is 100% (runset 99%: the
  `__main__` line). TD-1, TD-2 and TD-3 are paths that no test reaches because the code has no branch for them.
