# Step 5a, delta round 1

Tree: my export of the folded branch (`rev5a/delta`). runset, alone, draws and records tests: 219 passed before any edit. Each status below comes from reading the tree, not from the author's table.

## Status

| Finding | Status | Reason (from the tree) |
|---|---|---|
| AW-1 | fixed | `parsed_files` keys by `relative_to(protocol.ROOT)`. The test compares both instruments' hashes. Reverting to `p.name` turns it red. |
| AW-2 | fixed | `_check_values` refuses `ARMS[arm].hosted` with `FileRefused`, and the `hosted_arm` case covers it. The mutation is red. |
| AW-3, Exec SF6 | open: owner (accurate) | Brief §7 says "the 150-prompt dev pool", so only the owner can rule. Two weaknesses: "no batch runs before it" has no guard (the runner draws a batch today), and the question is recorded only in a `draws.py` docstring and this fold table. It is not among the plan's open items, where the owner would see it. |
| AW-4, Exec SF3 | fixed | `run` returns `read_run(path)[1]`. The resume test asserts the summary's `samples` equals the file's count. Plan step 5 now says "O164 per run", and `listcall` prints the `parts_budget` warning while the calls carry the faults, so that claim holds. |
| AW-5, Exec SF7 | code fixed; open: owner, understated | `for_step` is recorded and both mutations are red. But the author edited plan §3 (16), which §3's heading says O164 ruled "as written", without a ruling, while leaving brief §9 ("step or `final`") for the owner. The plan edit needs the same ruling as the brief. Until then plan, code and records docstring say `panel` and the contract's owner (brief §9) doesn't. See also N4. |
| AW-6, TD-4, Exec N | deferred (5b scorer) | Plan step 5's "Deferred here" now lists "a step's batches at most 10, no k in two steps". Trigger: 5b's scorer. Leftover: `instrument.yaml:13` still reads "a step's batches are any ten k's" as if something enforced it, which TD-4 asked to fix (N6). |
| AW-7 | fixed | `Setting.__post_init__` refuses a different `retries`. The mutation is red. |
| AW-8 | rejected (accepted) | No failure scenario. `t2.mechanisms` (t2.py:139) writes `view: None` without rounds, so the placeholder never reaches the digest. "Required by #151's design" is a weak reason (the type could change), but there is no defect. |
| AW-9, TD-5 | fixed | `SHA256_HEX.fullmatch` runs after strip and lower, and `weights_not_a_sha256` covers it. The mutation is red. |
| AW-10 | fixed | `request.check_decoding` is the one check, and `request.body` and `records.check_decoding` both call it. Dropping its `thinking` test turns records red. |
| Exec SF1, TD-7 | fixed, with new defects | A torn final line no longer blocks a resume. The no-op and off-by-one mutations are both red. `cut_tail` itself brings N1 and N2. |
| Exec SF2 | fixed, half guarded | `checked` runs before each write. Removing it is red. Removing its `check_mechanisms_ran` half stays green (N3). |
| Exec SF4 | fixed | The `scored_is_not_the_last` script is red under M3. |
| Exec SF5 | fixed | M8 (`chosen.append(pick)` replaced by `pass`) gives 9 of the 10 new cases red. |
| AW (alone gap) | fixed | The `truncated` script runs through both loops. Forcing `"stop"` into `check_attempt` turns it red. |
| TD-1 | fixed (key) | `_resumed` refuses keys outside `drawn`, and the mutation is red. TD-1's second half, a `prompt` block that differs from the pool row, is not checked (N5). |
| TD-2, Exec N | fixed | Fields are typed before the membership test, with `arm_a_list` and `model_a_mapping` as cases. Exec N1's second half, the flags message opening with an unrelated engine clause, is unchanged and trivial. |
| TD-3 | fixed | `urlsplit` is inside the `try`, and `http://[host` is refused. Moving it out turns the test red. |
| TD-6 | fixed | The comparison is now JSON, and the `seeds_as_flags` case covers it. The mutation is red. |
| TD-8 | fixed | `spaced` refuses whitespace and non-printable characters, including the `\n` that `urlsplit` would strip. The mutation is red. |
| TD-9 | rejected (accepted on its first reason) | The window between the parse and the hash is one short process's start-up, on files the operator controls. The second reason ("the scorer compares a step's headers") doesn't close the window: both headers would hold the same second-read hash. |
| Exec N (flush) | rejected (accepted) | The reviewer marked it "expected, noted". Only a kill shows a missing flush, and no test can see one. |

## New findings

**N1 SHOULD-FIX `runset.py::cut_tail` / `run`: the repair rewrites the whole file before anything shows the file is this run's, and it does so non-atomically.**
- `path.write_bytes(keep)` opens with `wb`, which truncates the file to 0 bytes, and then writes every kept byte back. A kill, OOM or power loss during that rewrite loses every sample in the file, which is the very event this fold exists to survive. A thinking-on batch file runs to several MB, so the window is real.
- `cut_tail` also runs before `_resumed`'s header and draw checks. Probe (ran): a file with a differing header and a torn tail lost 30 bytes (32,578 to 32,548), and then the resume was refused as "another run's". A runner touches a file it then disowns.
- Fix (unverified): check the header and draw first, using a reader that tolerates the torn tail, then `os.truncate(path, len(keep))`. That is one syscall, and it never removes a complete line.

**N2 NIT `runset.py::cut_tail`: a torn header empties the file, and the message misnames it.**
- Probe (ran): with `{"kind": "hea` as the whole file, `--resume` prints "dropped a last line cut off mid-write (13 bytes)", leaves a 0-byte file and exits 2 ("is empty").
- After that, a fresh run is refused because the file exists, and a resume is refused because it is empty. The operator has to delete a run file by hand.
- `test_a_header_cut_off_mid_write_leaves_nothing_to_resume` doesn't assert what is left on disk.
- Related: a complete sample whose `\n` was not yet written is dropped and rerun. The calls it spent are lost from the record. That is defensible, but nothing documents it.

**N3 NIT `runset.py::checked`: the mechanisms half of the pre-write check has no test.**
- Mutation: replace `check_mechanisms_ran` in `checked` with `pass`. All 24 runset tests stay green.
- `test_a_sample_the_reader_would_refuse_is_never_written` uses a malformed list call that `check_sample` already refuses.
- Scenario: a pipeline sample with valid calls but a list call under a non-T2 pipeline is written. It is refused only by the closing `read_run`, after the batch is spent, and every later resume is refused too: Exec SF2's own scenario.
- The fold table's "one mutant for each new guard, all red" missed this one.

**N4 SHOULD-FIX `runset.py::draw` / `_out_path`: `for_step` is in the header but not in the file name or the sample key.**
- Probe (ran): `--panel --step P` and then `--panel --step T1` for the same pipeline, in the same `--out`. The T1 run is refused as "exists", and with `--resume` as "another run's (its header differs)".
- With a different `--out`, it makes a second file whose sample keys are identical to the first file's.
- So a pipeline shown by two steps (AW-5's `p5-b3` case) has no supported path. Nothing states whether `for_step` means "the first step that showed it".
- This is a contract gap for 5b's panel page. It belongs with AW-5's owner question.

**N5 NIT `runset.py::_resumed`: a sample with a drawn key but an edited `prompt` block is still kept.** This is TD-1's unfixed half. The scorer may read `stratum`, `family` and `seen` from that block.

**N6 NIT `instrument.yaml:13`: the comment still implies that `max_batches` is enforced** (TD-4's "until then" request).

Plan text: step 5 and §3 (16) no longer overclaim F1 or O164. The one remaining problem is procedural: §3 (16) was changed without a ruling (see AW-5).

## Mutations run (my export; each file restored and checked with `cmp`)

These were run against the test file named in each row, with `PYTHONDONTWRITEBYTECODE=1`. The script is `rev5a/dmut/mut.py`.

| Mutation | Result |
|---|---|
| AW-1: key by `p.name` | red |
| AW-2: hosted check removed | red |
| AW-7: retries check removed | red |
| AW-9: weights shape check removed | red |
| TD-1: stray check removed | red |
| SF1: `cut_tail` does nothing | red |
| SF1: `cut_tail` off by one (drops the last `\n`) | red |
| SF2: `checked` call removed | red |
| SF2: `check_mechanisms_ran` removed from `checked` | **green** (N3) |
| SF3: return only the samples made now | red |
| TD-2: type check removed | red |
| TD-3: `urlsplit` moved out of the `try` | red |
| TD-8: `spaced` removed | red |
| TD-6: Python `!=` comparison | red |
| AW-10: `thinking` bool check removed from `request.check_decoding` | red (records) |
| AW-5: `for_step` dropped | red |
| AW-5: panel accepts any step | red |
| Alone: truncated reply read as `stop` | red |
| SF4 (M3): scored is the last attempt | red |
| SF5 (M8): per-stratum fill removed | red (9 of 10) |

Probes (a throwaway test file, since deleted) produced the N1, N2 and N4 evidence.
