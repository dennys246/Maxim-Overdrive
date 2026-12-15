# Executor review: stage 1c step 3 (3d997b2..80e8e22)

Lens: Executor, plus Trust boundary. Reader: Executor subagent, round 1. Tree: an export of 80e8e22 (`rv3_exec`),
restored after every mutation (checked by `cmp` of every `.py` and `.yaml` under `spikes/specgen1c/` against
`git show 80e8e22:` at the end).

## What I ran

- Suite: `PYTHONDONTWRITEBYTECODE=1 <venv>/bin/python -m pytest -q -p no:cacheprovider spikes/specgen1c/tests
  --cov=spikes/specgen1c --cov-branch` from the export: **461 passed**. Imports resolve to the export
  (`specgen1c`, `specgen1b` from `rv3_exec/spikes` via `conftest.py`'s `sys.path.insert(0, ...)`; `simcore` from the
  worktree's editable install, which the diff doesn't touch). Every module under `spikes/specgen1c/` is at 100%
  branch coverage; the run still prints `FAIL Required test coverage of 100.0% not reached. Total coverage: 99.97%`
  because `tests/conftest.py` line 9->12 (the "already on the path" branch) is never taken. Not from this diff (see N4).
- Mutation: a script (`scratchpad/mut/mut.py`) that applies one exact-string replacement, runs the whole
  `spikes/specgen1c/tests` suite with `-x`, and restores the file. 29 mutants, run one at a time (one batch I ran in
  parallel raced on the same file and was discarded and rerun sequentially; the export was then restored from git and
  re-verified).
- Probes (`scratchpad/mut/probe.py`, outside the tests dir): a 400 context-overflow answer on each call; a plan_rest
  fault on the geometry call; `run_sample` with arms B0, B1, B2; `constrained=False`.
- A temporary test file in the export (`tests/test_zz_probe.py`, deleted afterwards) holding the four proposed tests
  below, rerun against the surviving mutants.

### Mutation results

Red (guarded): list ending on truncation; list seed attempt fixed at 0; geometry seed attempt fixed at 0; geometry
ending on truncation; scored index without the list-call offset; hosted refusal removed; count sentences dropped from
`fed_back`; count faults dropped from the geometry record; geometry `passes` replaced by stage 1b's; list `passes`
forced true; `Listed.listed` set for a refused list; `judge_list` returning `None` as the written list; budget warning
removed. These match the author's 11 claims.

Survived (unguarded):

| Mutant | Where | Replacement |
|---|---|---|
| list-overflow | `listcall.run_list` | `finish = call.finish` (overflow not treated as truncated) |
| geo-overflow | `t2.run_geometry` | same |
| fed-frozen-sentences | `t2.fed_back` | `load_sentences_1b()` → stage 1b's frozen `feedback_1b.load_sentences()` |
| fed-no-1b | `t2.fed_back` | `ours = []` (stage 1b's faults never fed back) |
| geo-faults-no-1b | `t2.run_geometry` | record `faults` holds only the count faults |
| geo-no-append | `t2.run_geometry` | the retry conversation never grows (no assistant/user turn appended) |
| scored-last | `t2.run_sample` | `loop.scored(geometry)` → last geometry call |
| budget-count-any | `listcall.budget_refusals` | counts every fault, not only `parts_budget` |
| budget-count-any-role | `listcall.budget_refusals` | counts faults of every role |
| geo-grammar-true | `t2.run_geometry` | `insert(..., grammar=True)` whatever `constrained` is |
| geo-check-grammar-true | `t2.run_geometry` | `check_attempt(..., grammar=True)` |
| list-schema-always / geo-schema-always | both loops | the schema is sent even when unconstrained |
| geo-ends-no-declined | `t2._ends` | `DECLINED` dropped (unreachable, N1) |
| verdict-keys | `t2.VERDICT_KEYS` | `verdict` and `diagnostics` dropped from the record |

## Findings

### SHOULD-FIX

**S1. `t2.fed_back` / `t2.run_geometry`: stage 1b's faults on the geometry call are never exercised, so the O165
corrected sentences, the record's stage 1b faults and the growing conversation are all unguarded.**
No T2 test has a geometry attempt that fails a stage 1b check and is retried: the two geometry retries in the suite are
a truncation (ends) and a `parts_count` alone (stage 1b passes, `ours = []`). Four mutants survive on this path:
feeding back stage 1b's frozen sentences instead of `sentences_1b.yaml` (fed-frozen-sentences), feeding back none of
stage 1b's faults (fed-no-1b), dropping them from the record (geo-faults-no-1b), and never appending the reply and
feedback to the conversation (geo-no-append). Failure scenario: a refactor swaps in `feedback_1b.message` (stage 1b's
own builder) for the geometry turn; every test stays green and T2's model is told the pre-O165 sentence ("none of its
primitives touches part 1", which the prompt review showed false for edge-only meetings) instead of the corrected
one. The plan's step 3 "Files" line names `load_sentences_1b` as the geometry loop's source, and O165 (2) rules it.
The commit's "list feedback text" guard covers the list call only.
Proposed test (verified: passes on 80e8e22; turns all four mutants red):
```python
HIGH = hbox([0, 0, 40], [40, 40, 4], 0)  # the seat 10 cm above the legs: plan_rest (part 0 on part 1)
def test_a_stage_1b_fault_is_fed_back_in_stage_1cs_sentences_and_the_conversation_grows():
    m = Model(answer(parts_text(*STOOL)), answer(r1p(HIGH, LEG_A, LEG_B)), answer(r1p(SEAT, LEG_A, LEG_B)))
    g = run(m).calls[1]
    assert g["faults"][0]["code"] == "plan_rest"
    s1b = feedback.load_sentences_1b()
    assert g["fed_back"] == "plan_rest: " + s1b.fixed[("plan_rest", "part")].format(part=0, other=1) + " " + s1b.closing
    assert m.bodies[2]["messages"][-2:] == [{"role": "assistant", "content": r1p(HIGH, LEG_A, LEG_B)},
                                           {"role": "user", "content": g["fed_back"]}]
```
A stronger version also pins one attempt carrying both a stage 1b step 5 fault and a `parts_count`, to hold the
"stage 1b's first, then counts" order the plan states; I did not write that one.

**S2. `listcall.run_list`, `t2.run_geometry`: the context-overflow branch (`finish = "length" if
call.context_overflow`) is untested in both loops.** Both mutants survive. Without the line, an overflow (`Call("",
None, None, True, ...)`) reads as `parts_read form` / a parse failure, is fed back as "unparsable", and is retried up to
three more times with a longer conversation each time, so every retry overflows too: four wasted calls and a record
that calls an overflow a form fault. Overflow is a real risk on the geometry call, which carries four examples plus
the list and grows by a reply and a feedback turn per retry (O165d already notes prompts near `engine-1`'s 12,288
tokens). The suite's truncation tests use `finish="length"` only, which never reaches this branch.
Proposed tests (verified: pass on 80e8e22; each turns its mutant red):
```python
def overflow():
    return 400, json.dumps({"error": {"type": generate.OVERFLOW_TYPE, "message": "x"}}).encode()
def test_a_list_call_overflow_ends_the_list_call():
    s = run(Model(overflow()))
    assert len(s.calls) == 1 and s.calls[0]["context_overflow"] and s.scored is None
def test_a_geometry_overflow_ends_the_geometry_call():
    s = run(Model(answer(parts_text(*STOOL)), overflow()))
    assert len(s.calls) == 2 and s.calls[1]["klass"] == protocol.TRUNCATED
```

**S3. `t2.run_sample`: the scored object's fallback (stage 1b's "else the last that passed M1") is untested on T2's
records, where `passes` now also needs no `parts_count`.** Replacing `loop.scored(geometry)` with "the last geometry
call" survives, because every T2 test's loop ends at a pass or after one geometry call. This is exactly the case the
plan's §4 flags: an attempt that passes M1 with a `parts_count` fault and is followed by worse attempts must stay
scored (M1 never lowered by the list check, brief §4). Failure scenario: a scorer or runner refactor scores the last
attempt; a sample whose attempt 0 passed M1 short one leg and whose retries then failed to parse is scored as an M1
fail, lowering T2's M1 against the brief's "decides no M1 verdict".
Proposed test (verified: passes on 80e8e22; turns scored-last red):
```python
def test_an_m1_pass_short_of_its_count_stays_scored_when_later_attempts_fail():
    m = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, LEG_A)), *[answer("not json")] * 3)
    s = run(m)
    assert s.scored == 1 and s.calls[1]["m1_pass"] and not s.calls[1]["passes"]
```

**S4. `listcall.budget_refusals`: the O164 counter can't fail on a wrong filter.** Its only test has one fault in the
whole sample, a `parts_budget`, so counting every fault (budget-count-any) or every role's faults
(budget-count-any-role) both give 1 and survive. O164 (1) asks for the budget count specifically, "so the results show
whether the 12-part limit keeps binding"; a counter that also counts `parts_ref` and geometry faults would overstate
it. Fix: give the test a sample with a `parts_ref` list fault, a budget fault and a geometry attempt with a fault, and
assert 1 (unverified; trivial). Related: plan step 3 says the refusal is "counted per sample and per step in the
record"; neither count is a record field: the per-sample one is derived by this function and the per-step one is
left to "the runner" (module docstring). Re-deriving from `faults` is defensible, since the record holds them, but the
per-step count now has no owner until step 5. Name it in step 5's checklist so it isn't lost.

**S5. `t2.run_sample` accepts arms and settings it can't run correctly: any local arm, and `constrained=False`.**
Only `hosted` is refused. T2's geometry text and schema are H3-only (`r1p_schema` from `r1_h3`, the examples' `r1_h3`
objects), but probes show:
- B1 and B2 (r1 without H3) take the H3 boxes as written and the geometry call **passes M1** (`klass "refused"`, code
  `too_small`, `m1_pass True`, `passes True`): stage 1b reads boxes in the min/max form, so an H3 corner-and-size
  reply becomes degenerate primitives, and `too_small` passes M1 (D34). A misconfigured runner would report inflated
  M1 for garbage objects, with no error.
- B0 (r0) makes four geometry calls each refused `unknown_field`, and would hit `listcheck.list_faults`'s
  `assert c.converted.owners is not None` the moment step 5 ran.
- `constrained=False` is reachable for a local arm but untested: five mutants on it survive (insert/check grammar
  forced true, schemas always sent). Its behaviour is also inconsistent: the geometry call reads a fenced reply (A0),
  but `parts.read_parts` decodes the list's whole text, so a fenced list is `parts_read form` on every attempt (probe:
  4 list calls, all `form`, no geometry call). Stage 1b used `constrained=False` only for C2, which T2 refuses.
The trigger is a runner misconfiguration, hence SHOULD-FIX not BLOCKER. Fix (unverified): refuse in `run_sample` any arm
that isn't `form == R1 and h3` and `constrained is False`, by flags not names (stage 1b's W16 rule), each with a
test; or, if unconstrained T2 is wanted for the final test's hosted lane, say so and test it then.

### NIT

**N1. `t2._ends`: `DECLINED` is unreachable.** `reply.read` returns `DECLINED` only when a hosted schema is passed to
`check_attempt`; T2 never passes one and refuses hosted arms. The mutant removing it survives. Drop it, or keep it
with a comment that it's for the hosted lane later.

**N2. `t2.VERDICT_KEYS`: `verdict` and `diagnostics` are recorded but no test reads them** (mutant survives). They are
extras the scorer re-derives, so low stakes; one assertion in the passing test would hold them.

**N3. `listcall.budget_warning`: the stderr line names no sample.** `warning: parts_budget (parts): the list asks for
13, the limit is 12` carries no prompt id or seed, so in a 20-prompt batch the "loud" warning can't be tied to its
sample without the record. Consider passing the sample key, or prefixing in the runner.

**N4. The review command's coverage line fails at 99.97%** because `--cov=spikes/specgen1c` includes
`tests/conftest.py`, whose `if str(SPIKES / "specgen") not in sys.path` false branch never runs. Pre-existing, not from
this diff, but the hand-off's "100% branch coverage" claim should say it's over the package's modules, or the
coverage source should omit `tests/`.

### Plan step 3 exit-test items, checked against the shipped path (`t2.run_sample`)

| Item | Tested? |
|---|---|
| A list that never passes: no geometry call, no scored object, fails M1 | Yes (both unread and read-but-refused; record passes `check_sample` with `scored` null) |
| A list fault fed back with its sentence | Yes, list call (duplicate_name; names as written) |
| The inserted r1 runs steps 1 to 5 unchanged | Yes for a passing object; a stage 1b *fault* on the inserted r1 is untested (S1) |
| `parts_count` keeps an attempt from passing, fed back with index and name | Yes |
| The four examples pass every check in pack 5's forms | Yes, in `test_specgen1c_texts.py::test_each_examples_list_and_r1p_object_pass_every_check_under_t2` (via `insert` and `check_attempt`, not `run_geometry`; acceptable) |
| Files line: geometry fed through `load_sentences_1b` | No (S1) |
| Files line: budget refusal counted per sample and per step | Per sample by a function whose filter is unguarded (S4); per step deferred to step 5 |

No trust-boundary defect found: list feedback names come only from `read_parts`'s pattern-checked list (the
`judge_list` change keeps that), count sentences name parts from the passed list, and every record built in the
suite passes `records.check_sample`. No BLOCKER.
