# Step 5a review: Architecture and Wire integrity

Tree: my export of 9f2fb0b. `specgen1c/tests`: 633 passed (38.7 s) before any edit.

## BLOCKER

None.

## SHOULD-FIX

**AW-1 `spikes/specgen1c/runset.py::parsed_files`: the provenance's `files` map drops a file and labels the survivor wrongly.**
It is keyed by `p.name`, and two of the listed paths share the name `instrument.yaml`: stage 1c's (`instrument.INSTRUMENT`) and stage 1b's (`INSTRUMENT_1B`). The later one wins. Measured on `p4-b3`: the map has 8 entries for 9 paths, and `files["instrument.yaml"]` = `4ec5574…`, which is stage 1b's file. Stage 1c's is `edfcf51…`. A reader who takes the header at its word thinks the stage 1c instrument the run used was 4ec5574…. So the plan's "5a closed F1 (the runner hashes each parsed file)" is not true as built. `instrument_sha256` hides the gap today, but any future same-named pair (`feedback.yaml` exists in both stage 1b and stage 1c) fails silently in the same way. The test (`test_specgen1c_runset.py:85`) checks only that the names are a subset, so it can't fail on this.
Fix (verified): key by the repository-relative path, `p.relative_to(protocol.ROOT).as_posix()`. With that change I got 9 distinct entries. The one runset test that checks names by bare name then fails, as expected, and needs updating. A test that the map has `len(paths)` entries would have caught this.

**AW-2 `spikes/specgen1c/pipelines.py::_check_values`: the reader accepts a pipeline the runner then crashes on.**
The arm is checked only against `ARMS`, which includes hosted arms. I wrote an entry with `arm: C2`. `read_pipelines` accepted it, and `pipelines.setting` then raised a bare `ValueError` from `alone.Setting.__post_init__` (`t2.check_arm` does the same on the T2 path). `runset.main` catches only `FileRefused`, `ServerRefused`, `EndpointRefused`, `CallFailed` and `OSError`. So the operator gets a traceback with exit 1 (the docstring promises 0, 2 or 3), and only after `/props` has already been queried. The brief says "R&D runs on local models only" (§7), so this is a contract the file reader should hold.
Fix (unverified): refuse `arm not in B_ARMS` in `_check_values` with a `FileRefused`, and add the case to `test_the_pipelines_reader_refuses_what_isnt_its_format`.

**AW-3 `spikes/specgen1c/draws.py` (module docstring) and `batch_ids`: batches leave out the `impossible` stratum, a contract choice that is written down only in code and cited to a source that doesn't say it.**
The brief (§7, the owner of the draw) says batches come "from the 150-prompt dev pool less the panel's prompts". The code draws only from the four possible strata and says this is "plan step 5, a choice where the brief is silent". The plan's step 5 doesn't mention `impossible` (grep: no hit in `stage1c_plan.md`), and the brief isn't silent. The choice changes what a batch is (its size relative to the pool, and the yes rate over the step's batches), and the scorer and labels in 5b will depend on it. That makes it contract, and under "one owner per contract" it belongs in the brief or a decision record, not in a docstring.
Fix: get the owner's ruling (a decision record, or one sentence added to brief §7), and correct the docstring's citation.

**AW-4 `docs/design/research/specgen_spike/stage1c_plan.md` step 5 and `runset.py::summary`: the claim "5a closed O164" overstates what was built.**
O164 (1) requires a `parts_budget` list refusal to be "a warning printed by the runner and counted in the run record per sample and per step". As built:
- the runner prints no warning;
- the run record holds no count;
- `summary(made)` counts only the samples made in this invocation. After `--resume` it leaves out every sample already in the file, so it is a count neither for the file nor for the step.

Step P makes no list calls, so nothing is lost yet. But the plan now lists O164 as closed, so nothing will reopen it before T2.
Fix: in the plan, move O164 back under "Deferred here" with T2's first run as its trigger, or build the per-step count and the warning. Either way, summarise the whole file (`records.read_run`) rather than just `made`.

**AW-5 `spikes/specgen1c/records.py::STEPS`: the new `"panel"` step changes the sample-key contract without changing its owner.**
Brief §9 owns the key: "(step or `final`, pipeline, prompt-set hash, prompt, seed)". The `records.py` docstring repeats that wording. The code now also accepts `"panel"`. Nothing that reads `STEPS` breaks: the only reader is `_check_header`, and `runset.R_AND_D` is a separate tuple. But the vocabulary now has a value its owner document doesn't list.
A consequence nothing records: brief §7 says the panel shows pipelines "side in stage order", yet a panel header holds no stage. One pipeline (for example `p5-b3`, both P's arm and a later baseline) gets one key set and one file (`panel-p5-b3.jsonl`) whichever step shows it. Reusing the same samples is probably right, but the 5b panel page then has no source for the stage order.
Fix: add `panel` to brief §9's key sentence and the records docstring, and decide (or defer, with 5b as the trigger) where the stage order of the panel's pipelines comes from.

## NIT

**AW-6 `spikes/specgen1c/instrument.py::Instrument.max_batches` is read and checked but has no caller.**
`batch_ids` accepts any k from `first_batch` up. Nothing stops `--step T1 --batch 5` from rerunning step P's prompts. Nothing records which k values a step has used, so the instrument's own comment ("a step's batches are any ten k's") can't be held. Either drop the field or name the 5b scorer as its caller.

**AW-7 `spikes/specgen1c/alone.py::run_sample` takes the retry count from the module-level `seeds.RETRIES` and ignores `Setting.inst.retries`, which stage 1b's `loop.run_sample` uses.**
On the shipped path both come from `load_instrument_1b()`, so they agree. A `Setting` built with another instrument would silently run a different number of attempts from stage 1b's loop, and the equivalence test (which uses `INST`) wouldn't notice. Assert they match in `Setting.__post_init__`, or use `t.inst.retries` and leave `call_seed` to refuse any mismatch.

**AW-8 `spikes/specgen1c/pipelines.py::setting` fills a view it doesn't need (`e.view or next(iter(VIEWS))`).**
This happens for T2 without T3, because `t2.Setting.view` isn't optional. `t2.mechanisms` hides the placeholder correctly, but the type allows a value that means nothing. The invariant belongs in `t2.Setting` (`view: str | None`, required exactly when `rounds`).

**AW-9 `runset.py::_start` writes `--weights-sha256` into the header without checking its shape.**
A typo or an empty string becomes a permanent header value, and replay later compares against it. `records.SHA256_HEX` is available to check it with.

**AW-10 The decoding rule is stated twice.**
`records.check_decoding` and `request.body` each spell out "keys == DECODING_KEYS, thinking a bool". They share the constant but not the check. Have one call the other.

## Asked, and found sound

- **`alone.py` as a copy.** The copy is justified. Stage 1b's `loop.run_sample` builds its body itself (`request_body`) and feeds back stage 1b's default sentences with no way to inject others. Since stage 1b is frozen, the only alternative is monkeypatching a frozen module on the shipped path. The copy is about 20 lines and reuses stage 1b's `check_attempt`, `passes`, `ends`, `fed`, `scored` and `attempt_record`. Drift is guarded: `test_every_attempt_and_request_is_stage_1bs_loop_fed_stage_1cs_sentences` runs stage 1b's own loop, given stage 1c's sentences, on 5 scripts × 2 packs, and compares 16 fields per attempt plus the conversation sent. One gap: every script finishes `stop`, so the truncated, declined and overflow branches aren't compared. That is a test gap, not a design defect.
- **`pipelines.yaml` flags against O181.** There is no second source of truth. The entry's `t2`, `t3` and `view` select the setting, and the mechanisms are read back from that setting (`pipelines.mechanisms` dispatches on the setting's type). Every entry field except `what` reaches the digest: pack → `pack`, arm, model, engine → engine digest, thinking → decoding, and the flags → mechanisms. Editing an entry under the same name changes the header, so a fresh run refuses the existing file and `--resume` refuses the differing header.
- **Versioned, strict formats.** The `-instrument`, `-panel` and `-pipelines` readers check format, version and exact keys. The panel reader redraws the panel and refuses any difference. `run()` re-reads its own file through `records.read_run`.
- **Shipped-path callers.** `runset.main → _start → pipelines.setting/block → run → pipelines.run_sample → alone.run_sample` is real and is exercised end to end in `test_specgen1c_runset.py` against a fake server. The `SPIKE_HOST_CALLERS` entry matches `main`.
- **The provenance `spike_tree.stage1c`** hashes every `*.py` and `*.yaml` in `specgen1c/`, including all three new data files. Together with `simcore_commit` this means any commit at all makes `--resume` refuse. That is strict, and as far as I can tell intended.
