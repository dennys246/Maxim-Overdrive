# Determinism and replay review: stage 1c step 3 (3d997b2..80e8e22)

Reader: Determinism and replay lens. Export: `rv3_det` (no .git), at 80e8e22. Read: the diff, `listcall.py`, `t2.py`,
`parts.py`, `seeds.py`, `records.py`, `calls.py`, `host.py`, `request.py`, `texts.py`, `feedback.py`, `listcheck.py`,
`replay.py`, stage 1b's `loop.py`, `feedback.py`, `faults.py`; plan step 3 and §3 item 16; brief §7 "Seeds" and §9.

Ran (with the build venv, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`):

- `pytest spikes/specgen1c/tests tests/test_determinism.py`: 585 passed in 19.4 s.
- `_probe/rerun.py` (in the export): one scripted T2 sample covering a `parts_ref` fault, a `parts_budget` fault,
  a passing list, a `parts_count` fault, an H2 `parts_overlap` fault, a parse failure and a pass (7 calls), run in
  two processes under `PYTHONHASHSEED=1` and `2`. The SHA-256 of `json.dumps` of every request body sent, every call
  record and `scored` was identical (`141eeac2…5839`), seeds 10007, 10107, 10207, 7, 107, 207, 307, scored 6.
- `_probe/constrained.py`: the same list and a fenced `r1p` reply, run with `constrained=True` and `False` (finding
  SF-1).

No BLOCKER. One SHOULD-FIX, four NITs.

## Answers to the questions asked

**Seeds.** Every T2 call's seed is `seeds.call_seed(seed, role, attempt=attempt)`: `listcall.run_list` with `LIST`,
`t2.run_geometry` with `GEOMETRY`, attempt the loop index 0 to `RETRIES`. Geometry lies in 0 to 399 (s + 100·a),
list in 10000 to 10399, so the two never collide for any allowed input; `call_seed` refuses anything else. The seed
recorded is the one on the wire (`Call.seed` is `body["seed"]`), and `records.check_call` holds it to the schedule;
every T2 test passes its sample through `records.check_sample` (`held_as_a_record`). The geometry record's seed
comes from `call.record`, and stage 1b's `attempt_record` seed (same value) is not copied over (only
`VERDICT_KEYS`), so there is one source.

**Request bodies are a pure function of inputs and prior replies.** `list_messages` and `geometry_messages` are
built from frozen texts, the pack, the prompt and the parsed `PartsList` (rendered through `part_line` and
`generate.compact`, never from dict or set iteration); retries append `call.content` and `fed_back`, both functions of
the reply. `request.body` builds keys in a fixed order. `insert` re-serializes with `json.dumps` over the parsed
reply's insertion order plus `R1_KEY_ORDER`: deterministic. No clock, no set iteration and no `hash()` on the body
path; the hash-seed rerun above agrees.

**`fed_back`'s sort.** `t2.fed_back` sorts `loop.fed(arm, c)` by `f.step`, the same key stage 1b's
`feedback.message` uses. Python's sort is stable, so ties (several step 5 rule faults) keep `c.rule_faults`' order,
which is the check's own tuple, deterministic. `loop.fed` returns either one step 1 to 4 fault or step 5's faults,
never a mix, so ties only ever occur within step 5. The `parts_count` faults are appended after the sort in
`listcheck.parts_count`'s part order, not sorted with them, so step 6 never interleaves. No hazard.

**Can step 2's `replay.py` replay a T2 sample?** No, and it does not try: it reads only stage 1b run files
(`specgen1b.records.read_run`), refuses anything but a local B arm's tuning run at `engine-1`, and drives stage 1b's
`loop.run_sample`. A `specgen1c-run` file is refused at the reader, so there is no path by which it mis-pairs list and
geometry calls today. The brief's replay check (§6) is only that stage 1b rerun, so this is not a gap in step 3. If
a later step reuses `replay.compare` on stage 1c calls, it must pair by `(role, attempt, round)`: it zips by index and
labels index `i` as "attempt i" (NIT-4).

**Does the record carry what a scorer needs?** Almost. Each call carries role, attempt, round, seed, messages digest,
raw, finish and overflow; the listed parts are re-derivable from the passing list call's raw (`judge_list`), and the
geometry verdict from `insert(raw, listed, grammar=…)` then `check_attempt(…, grammar=…)`. The one input not
recorded anywhere is that `grammar`/`constrained` value (SF-1). `formats.yaml` (the `parts-1` schema the list call
sends) is identified by no hash in the record either; the brief assigns that to the frozen instrument (NIT-1).

**Clock and stderr.** The clock is read only inside `host.call` (twice) and lands only in `wall_s`; no verdict,
seed, body or `fed_back` reads it (`t2` copies only `VERDICT_KEYS` from stage 1b's record, which excludes `wall_s`).
`wall_s` is inherently nondeterministic and is in every call record, as in stage 1b: the step 6 scorer's digest must
leave it out (noted for that step, not a defect here). The `parts_budget` warning goes to stderr through `warn` and
writes nothing into the record; the count is re-derived from the recorded faults (`budget_refusals`), which is the
deterministic choice.

## SHOULD-FIX

### SF-1 `t2.py::Setting.constrained` (and `listcall.run_list`'s `constrained`): a value that changes every verdict and the bytes sent, recorded nowhere

`constrained` decides whether the list and geometry bodies carry `response_format`, which parser `insert` and
`check_attempt` read the reply with (`A3` whole-reply vs `A0` first object after fences), and so `passes`, `scored`
and the number of calls. Nothing in a call record (`messages_digest` covers messages only, not `response_format`),
the sample key or the pipeline (`pack, texts, model, arm, decoding, engine`) carries it. Stage 1b kept it in its
header (`schema_digest`, null when unconstrained), and its scorer re-derived `constrained` from that
(`specgen1b/outcomes.py:84`); stage 1c's header has no equivalent.

Failure scenario, measured (`_probe/constrained.py`): a passing stool list, then a fenced `r1p` reply four times. With
`constrained=True` the geometry attempts all fail (scored 4, five calls); with `constrained=False` the first passes
(scored 1, two calls). The first two call records' `CALL_KEYS` fields are identical in both runs. So two T2 runs of
one local arm, one constrained and one not, would share a pipeline digest and so sample keys, and a scorer that
re-derives verdicts cannot know which grammar flag to use: it would score one of them wrongly with no error.

`t2.run_sample` refuses hosted arms, so on the shipped path `constrained` has exactly one meaningful value (True);
the free flag is the hazard, not a run that exists today.

Proposed fix (unverified): T2 derives it rather than taking it, `constrained = not t.arm.hosted` (always True, since
hosted is refused), dropping the field from `Setting` and the parameter from `run_list`; or, if an unconstrained local
T2 is wanted, put it in the pipeline (as a schema digest per role, as stage 1b's header did) so it is part of the key.
The first is the smaller change and matches the plan's "the call's one `constrained` value".

## NITs

### NIT-1 `records.py::TEXT_FILES` / `parts.py::FORMATS`: the `parts-1` schema a T2 list call sends is not identified by the pipeline

Step 3 is the first step whose bodies carry `parts_schema()` (read from `formats.yaml` plus pack 5). The pipeline
hashes the pack and the three text files, not `formats.yaml`, so an edit to a non-copied value (say `count`'s
`maximum: 8`, or `parts.maxItems: 16`) changes the list requests and verdicts under the same pipeline digest. The
brief §9 names exactly three text files and puts `parts-1` in the frozen instrument, which step 5's provenance fixes,
so this is not a step 3 defect; the plan's §3 item 16 ("each other text file a call is built from, under `texts`")
reads as if `formats.yaml` belonged there. Flag for step 5: either the provenance holds `formats.yaml`'s hash or
`TEXT_FILES` gains it. Unverified.

### NIT-2 `formats.yaml` header comment: still says "pack 4's r1 part-name pattern"

The diff moves `read_formats` to `PACK_5` (`parts.py` and its tests say pack 5), but `formats.yaml` lines 3 to 4
still say the name pattern is "pack 4's". A reader auditing which file the copy is held to gets the wrong pack. One
word.

### NIT-3 `t2.py::run_geometry`, `listcall.py::run_list`: the retry count is `seeds.RETRIES`, not `t.inst.retries`

Stage 1b's loop reads `inst.retries`; T2's loops read `seeds.RETRIES` (`load_instrument().retries` at import) and
ignore the `Instrument` in `Setting`. Both are the frozen instrument today, so there is no divergence, but a
`Setting` with another instrument would silently run a different number of attempts than it says. Deterministic
either way; it is the schedule's own count, and `call_seed` refuses past it, so this is consistency only. Possible
fix (unverified): assert `t.inst.retries == RETRIES` once in `run_sample`.

### NIT-4 `replay.py::compare`: index pairing would mis-label stage 1c calls if reused

Not reachable today (see above). If a later step replays a `specgen1c-run` sample with it, calls are zipped by index
and each mismatch is reported as "attempt i", so a list call's mismatch at index 2 of a sample whose geometry
starts at index 3 would print as "attempt 2" with no role, and a different number of list calls would shift every
later geometry pairing. Pair by `(role, attempt, round)` when it is extended. No change needed in step 3.

## Not findings (checked)

- No test reruns a T2 sample and compares bytes, and none runs it under two hash seeds; my probe did both and they
  agree. The plan's step 3 exit test does not ask for one, and the scorer's two-hash-seed digest (step 6) is the
  stated determinism bar, so I note it rather than file it.
- `parts_schema()` returns a cached dict shared between calls; `request.body` copies it shallowly. Nothing mutates it
  (searched the diff and `request`, `host`, `calls`), so no cross-call leakage today.
- `records.check_sample` does not require the last list call to have passed before a geometry call. T2 never
  writes such a record, and the reader holds extras as untrusted; out of this diff's scope.
