# Executor and Trust boundary review: stage 1c step 4 (working tree on af9e0bf)

Reader: Executor with the Trust boundary lens. Round 1. Scope: `step4.diff` (new `spikes/specgen1c/round.py`,
`tests/test_specgen1c_round.py`; changes to `t2.py`, `listcall.py`, `tests/test_specgen1c_t2.py`) against brief §5 and
§7 "Seeds", plan "### Step 4" and O164/O165/O165a/O165b.

## What I ran

All runs used the build venv's Python with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, from the export
`rv4_exec`. Imports resolve to the export (I printed `specgen1c.round.__file__`, `specgen1b.__file__` and
`score.__file__`, all under `rv4_exec/spikes`).

- Baseline: `test_specgen1c_round.py` plus `test_specgen1c_t2.py` gave 43 passed. All of `spikes/specgen1c/tests` gave
  494 passed, before and after the mutants.
- **Mutants:** 40, one at a time, through a runner that edits one file, runs the round and T2 tests (`-x`), copies the
  file back from an untouched copy (`rv4_pristine_spikes`) and checks it with `filecmp`. After all of them,
  `diff -r rv4_pristine_spikes rv4_exec/spikes` was empty. 23 were killed and 17 survived. 5 of the survivors are
  equivalent (listed at the end). The other 12 are in the findings below.
- **Kill tests:** a scratch test file `test_rv4_probe.py` with 6 tests, run against the survivors (results under each
  finding). I deleted it afterwards and the tree diff came back empty again.
- **Trust probe (`probe4.py`):** 23 adversarial round replies, each through `round.judge` with T2 and without:
  - a top-level list or string
  - `done-1` with an extra key, and `done-1` with `parts: null`
  - format `r1p`, format `r1`, no format
  - primitives as an int, a dict or strings; a NaN coordinate; a 5,000-digit integer
  - parts as a string, a list of ints, or a dict with a bad name
  - an extra top-level key, a repeated key, a 5 MB intent, a lone surrogate in the name, an extra key on a primitive
  - deep nesting at depth 200,000

  For every revision that passed M1, the probe also ran `object_text`.
- **Depth probe (`probe4c.py`):** nesting at depths 500 to 10,000, inside parts, primitives and intent, in both modes.
- **Laundering check (`probe4b.py`):** how the geometry path treats an `r1p` reply that has an extra key.
- **Fix check:** I applied the fix proposed in F1 in the export, ran the probe and 49 tests, then restored the file and
  confirmed with `cmp`.

## Findings

### F1. SHOULD-FIX: `round.py::_judge_t2` rebuilds the reply and so hides form faults that steps 1 to 5 would refuse

`_judge_t2` builds the object from scratch:

```python
fmt = "r1p" if parsed.get("format") == ROUND_1 else parsed.get("format")
obj = {"format": fmt, **{k: parsed[k] for k in ("intent", "name", "primitives") if k in parsed}}
```

Any top-level key other than `intent`, `name` and `primitives` is dropped, and a reply whose format is `r1p` instead of
`round-1` is kept as `r1p`. Measured with `probe4.py` (T2):

- `round-1` plus an extra key `"extra": 1`: revision, **M1 passes** (and it would be kept).
- format `"r1p"` (not `round-1`) with parts and primitives: revision, **M1 passes**.

The geometry path refuses the same faults. `probe4b.py`: an `r1p` reply with an extra key goes through
`insert` and `check_attempt` and fails M1 as `unknown_field` (step 4). `parts.insert`'s own contract says the reply is
"otherwise kept as written, a missing or extra key included, so steps 1 to 5 judge its form as they judge r1's". Brief
§5 says "a revision runs steps 1 to 5". Because `_judge_t2` rebuilds the reply, a round revision gets a looser form
check than the geometry call. A repeated key is hidden the same way: `read` keeps the last value, and the rebuilt text
no longer carries the repeat.

**Reachability:** llama.cpp's grammar (`round-1` has `additionalProperties: false` and a `const` format) cannot emit any
of these, so local R&D is not affected today. Step 6 runs "T2's and T3's loops" on the hosted path (O110: the schema is
checked on this side, and a schema break counts as a call). There, this is a trust hole in which an off-form reply is
kept and scored.

**Fix (verified):**

```python
if parsed.get("format") == ROUND_1:
    obj = {"format": "r1p", **{k: v for k, v in parsed.items() if k not in ("format", "parts")}}
else:
    obj = dict(parsed)  # its own parts stay in: insert takes them off, and step 2 refuses it (plan_form)
```

With this change, `extra_key`, `fmt_r1p` and `fmt_r1` all come back as revisions that fail M1. The round, T2 and probe
tests (49) pass. I did not fix the repeated-key case: it needs the round's own schema and repeat check, as O110 reads a
hosted reply. Deferring that to step 6 is reasonable, but it should be named there. Add a test for each faulty reply
above.

### F2. SHOULD-FIX: no test compares a revision with the kept revision rather than the start

Two mutants survive the whole suite, including the Hypothesis property test:

- `cmp_start`: `rounds.outcome(start.standing, …)` in place of `now.standing`.
- `kept_no_standing`: after `kept`, the new object is shown, but the old standing is kept for the comparison.

Every test starts from `GOOD` (M1 passes, no flags, no step 5 fault, no list fault). The only kept revision anywhere
(`SAME`) has the same standing, so the start and the kept revision can't be told apart.

**Failure scenario:** the scored attempt has 1 step 5 fault. Round 1 is kept with 0 faults. Round 2 brings 1 fault back
and, with either mutant, is kept: the loop lowers the object it had already raised. That breaks the exit test "keeps
only a revision `rounds.replaces` allows". `rounds.py`'s pure rules are tested, but this code passes them the wrong
operand.

**Kill test (verified; kills both mutants):**

```python
model = Model(LIST, *[R1P_WORSE] * 4, SAME, WORSE, DONE)  # R1P_WORSE: r1p(SEAT, LEG_A, hbox([36,0,0],[4,40,32],1))
assert outcomes(run_sample(...rounds=True...)) == ["kept", "not_kept", "done"]
```

### F3. SHOULD-FIX: `t2.py::run_sample` never sees a scored attempt that isn't the last, or a start with list faults

Two more survivors:

- `t2_best_last`: `best = attempts[-1]`. Every rounds-on test has a single geometry attempt.
  - **Scenario:** attempt 0 passes M1 with a step 5 fault and attempts 1 to 3 don't parse. `loop.scored` picks 0, but
    the mutant reads attempt 3, which failed M1, so no round runs on a sample whose scored attempt passed M1.
  - **Kill test (verified):** `Model(LIST, R1P_WORSE, BAD, BAD, BAD, DONE)` gives outcomes `["done"]` and
    `scored == 1`.
- `t2_counts_drop`: the start is built with `()` instead of `best.counts`.
  - **Scenario:** a scored attempt with a `parts_count` fault. A revision with the same list fault is then judged
    against a start with 0 list faults and wrongly refused.
  - **Kill test (verified):** four `r1p(SEAT, LEG_A)` attempts, then `SHORT`, then `DONE`, give `["kept", "done"]`.

### F4. SHOULD-FIX: the M2 flags reach the loop untested, apart from `a_single` with empty meta

`round.py::m2_flags` matches `outcomes._degenerate`. It builds the same `score.Sample` with the same positional
fields, uses `prims = None` when `spec is None` (`Sample.degenerate` reads `self.prims or ()`), and gates on M1 as
`outcome`'s `m1 and _degenerate(...)` does. Its only difference is that it returns flag names instead of `any`, which
the brief asks for. The wiring around it is barely tested. Survivors:

- `m2_no_meta`: `m2_flags` ignores `meta`.
- `t2_meta_drop`: `run_rounds(..., meta={})`.
- `t2_meta_drop_start`: `current(..., {})`.
- `m2_drop_b`: `b_one_material` dropped.
- `m2_drop_c`: `c_floating` dropped.
- `m2_any`: all flags collapsed into one name.

Every test uses `META = {}`. `single_ok` and `expect` are never set, so stage 1's `single_ok` and two-material rules
are never exercised through the loop, and neither is the "compared as sets" rule (a trade of one flag for another).

**Scenario for `t2_meta_drop`:** a prompt with `single_ok: true` (a plank, a ball). A one-primitive revision of it is
refused as `a_single` and the better revision is lost. In the reverse case, an `expect` of two materials makes
`b_one_material` fire at the start but not on the revision.

**Kill tests (verified; kill `m2_no_meta`, `t2_meta_drop` and `t2_meta_drop_start`):**

- meta `{"single_ok": True}`, revision of one wood seat: `["kept", "done"]`.
- meta `{"expect": ["wood", "steel"]}`, `GOOD` then `SAME`: `["kept", "done"]`.

**Unverified:** `m2_any`, `m2_drop_b` and `m2_drop_c` need a flag trade (a start with `a_single` only, a revision with
`c_floating` only, which should be `not_kept`) and a floating revision (`c_floating`).

### F5. SHOULD-FIX: the property test `test_the_loop_never_lowers_m1_or_a_c1_candidate` reaches less than it appears to

- **The start is fixed at `GOOD`.** `_c1(start)` is always true, so `assert _c1(end) or not _c1(start)` is in effect
  `_c1(end)`, and its second half never runs. No start has a flag, a step 5 fault or a list fault, so no example can
  show an improvement or a loss against a kept revision. That is why F2's mutants survive it.
- **`MENU` has no M2-flag revision and no improving revision.** Every revision in it is equal to the start or worse.
- **The check reads its oracle from the code under test.** `_scored_standing` re-derives a round's standing with
  `round.judge`, the function under test, so a wrong `judge`, `standing` or `m2_flags` agrees with itself. The
  `m2_any` and `m2_no_meta` mutants pass it.
- **`META` is always `{}`.**

To make it real, draw the start from several scored attempts (clean, with a step 5 fault, with a list fault, flagged
under some meta), and add improving and flagged replies to `MENU`. Re-derive the scored object's standing
independently: `insert`, `check_attempt`, `listcheck.list_faults`, then stage 1b's `outcomes._degenerate` on
`c.spec` and the `Outcome.c1_candidate` rule, as `_c1` does. Unverified as a whole, but the F2 to F4 kill tests show
each piece is reachable.

### F6. SHOULD-FIX: the history block is tested with one line only

- `hist_order` (history reversed) survives. Only round 2's single line is checked, so the order in round 3 is
  untested.
- `hist_drop_listref` (no history line for `list_refused`) survives, although brief §5 asks for "one plain line per
  earlier round" and `feedback.ROUND_OUTCOMES` names it.

**Scenario:** after a refused list, the model is never told its list was refused, and it sends the same list again.

**Kill test (verified; kills both):** `Model(LIST, GOOD, REFUSED, WORSE, DONE)`; round 3's user text ends with
`history_line(1, "list_refused") + "\n" + history_line(2, "not_kept")`.

### F7. NIT: a `done-1` reply with extra keys is misclassified

`round.py::judge` treats only `parsed == {"format": "done-1"}` as done. `{"format":"done-1","x":1}` becomes
`list_refused` under T2 (parts is None) and `failed_m1` without T2, and either outcome writes a misleading history line.
`done_loose` (`parsed.get("format") == DONE_1`) survives, so the exact match is not pinned either. The grammar can't
emit this reply locally. On the hosted path it belongs with F1's schema read; a reply in neither form should be read as
unread (a parse failure, as O110 classes a schema break). Unverified.

### F8. NIT: `round.py::_record` keeps `diagnostics` untested, and the overflow mapping is inconsistent

- `rec_verdict_keys` (the round record without `diagnostics`) survives. No test reads a round record's
  `VERDICT_KEYS` beyond `m1_pass`.
- `run_rounds` passes `call.finish` straight through, where `t2.run_geometry` and `listcall.run_list` map an overflow to
  `"length"`. The outcome is the same here (`unread`: an overflow's content is empty, so it is a parse failure, not a
  truncation; the comment says so). A record reader that re-derives step 1's class will see `parse_failure` for a
  round and `truncated` for a geometry call on the same event. Consider mapping it as the other two do.

## Trust probe results (no crash anywhere)

- All 46 `judge` runs (23 replies, with and without T2) returned a class. None raised.
- Every reply that passed M1 then rendered through `object_text` without error.
- Depth 500 to 10,000, inside `parts`, `primitives` and `intent`, in both modes: each came back as `unread`,
  `list_refused` or a revision. No `RecursionError` escaped, because `protocol.parse_reply` catches it and the strict
  list decoder refuses it.
- NaN, a 5,000-digit integer, a lone surrogate and non-list primitives all fail M1 or are unread.
- Records: every round test calls `held_as_a_record`, so `records.check_sample` passes on every sample a test builds,
  done, unread, overflow and the property test included.

## Plan exit-test items, on the shipped path

| Exit-test item | Status |
|---|---|
| Runs only after an M1 pass | Tested: `t2_rounds_on_fail` killed. The `run_rounds` refusal is tested too. The scored-not-last case is not (F3). |
| Ends at `done` / unread / round 3 | Tested (`ended_off` killed); the overflow case is tested too. |
| Keeps only what `replaces` allows | Tested only against a perfect start. Against a kept revision it is not (F2). |
| Records the message digest | Tested (`seed_round` and `system_order` killed). |
| Never lowers M1 or a C1 candidate | The property test holds, but its reach is narrow (F5). |
| Without T2 (`round.run_rounds` direct) | Tested: the grammar, the parts in the shown object, the kept revision. |

## Mutants

**Killed (23):** `kept_old_obj`, `step5_zero`, `list_zero`, `view_listed_none`, `t2_noparts_shown_noT2`,
`obj_name_shown`, `budget_seed`, `budget_nowarn`, `refused_nofault`, `counts_none`, `listed_old`,
`rec_faults_nocounts`, `rec_outcome`, `seed_round`, `grammar_only_form`, `system_order`, `t2_rounds_on_fail`,
`t2_scored_k`, `ended_off`, `current_raise`, `prims_sep`, plus `cmp_start` and `kept_no_standing` once F2's test is
added.

**Surviving and equivalent (5):**

- `judge_finish`: `read` already classes `"length"` before `check_attempt` sees it.
- `t2_grammar_false`: A0's parse of compact JSON is the same object.
- `hist_all`: done and unread end the loop, so no later round reads their line.
- `hist_k`: every line before the end is the round's own k.
- `m2_m1gate`: a revision that fails M1 is classed `failed_m1` before its flags are read.

**Surviving and real (12):** `cmp_start`, `kept_no_standing`, `t2_best_last`, `t2_counts_drop`, `m2_no_meta`,
`t2_meta_drop`, `t2_meta_drop_start`, `m2_any`, `m2_drop_b`, `m2_drop_c`, `hist_order`, `hist_drop_listref`. Add
`done_loose` and `rec_verdict_keys` as NITs. All but `m2_any`, `m2_drop_b` and `m2_drop_c` were killed by the scratch
tests in F2 to F4 and F6.

No BLOCKER: every mechanism I broke that has a kill test behaves correctly in the shipped code. The defects are F1's
form laundering, which a local grammar can't reach, and test reach.
