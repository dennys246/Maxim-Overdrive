# Architecture and Wire integrity review: stage 1c step 3 (3d997b2..80e8e22)

## What I read/ran

- Read: the diff in full; `stage1c_plan.md` step 3 and step 5; brief §4 and the §9 pipeline sentence; O164, O165,
  O165a to O165d; `listcall.py`, `t2.py`, `parts.py` (`judge_list`, `read_formats`, `PACK_5`), `texts.py`
  (`r1p_schema`, `geometry_messages`, `instructions`), `records.py`, `calls.py`, `host.py`, `request.py`, `seeds.py`,
  `listcheck.py`, `feedback.py`, `chat.py`, the top of `replay.py`; stage 1b's `loop.py`, `feedback.py`, `arms.py`,
  `pack.schema`, and how `outcomes.py` re-derives with `constrained`.
- Ran, from my export, with the build venv: `ruff check spikes/specgen1c` (clean); pytest on the t2, parts, texts and
  records test modules (240 passed); `read_formats(FORMATS, pack_04)` and `read_formats(FORMATS, pack_05)` (both
  pass); a probe that runs `t2.run_sample` with arms B0, B1, B2 and B3 on the test file's scripted stool
  (results in finding 1); greps for every caller of `PACK_4`, `PACK_5`, `read_formats`, `check_list`,
  `judge_list`, `loop_chat`, `run_sample` and `budget_refusals` outside the tests.

What holds:
- **The wire is the same.** `listcall.run_list` and `t2.run_geometry` build every body with `request.body` and send
  it with `host.call`, which is the path `chat.loop_chat` uses and the one step 2's replay compared. The
  `response_format` shape is the same, with `name: "spec"`. The list call sends `parts_schema()` and the geometry
  call sends `r1p_schema(pack)`. In both loops the schema and the grammar flag come from one variable, so the W-3
  disagreement `loop_chat` guards against can't happen there.
- **The records hold.** A list call's record is `CALL_KEYS` plus `passes`, `faults` and `fed_back`. A geometry
  call's record is `CALL_KEYS` plus `VERDICT_KEYS` plus those three, which is exactly replay's `LOOP_OUTCOMES`. Seeds
  are the ones sent and follow the schedule. `scored` is the number of list calls plus `loop.scored(geometry)`.
  `records.check_sample` accepts every sample the tests build. `finish` is recorded raw, with `context_overflow`
  beside it, so the "length" substitution can be re-derived.
- **The PACK_4 to PACK_5 default is safe.** `read_formats`' default has one caller outside the tests,
  `parts_schema()`. No module outside the tests read `parts.PACK_4` or `texts.PACK_5`. Today both packs pass
  `read_formats`.
- **No shipped caller yet:** `t2.run_sample` and `listcall.budget_refusals` are called only by tests. The plan puts
  the runner and scorer in step 5, so this matches the plan for the loop itself; the exception is finding 3.

## Findings

### SHOULD-FIX 1: `t2.py::run_sample` accepts any local arm, but only B3 is a coherent T2 pipeline

The only arm check is `if t.arm.hosted`. The geometry call always sends pack 5's `r1_h3`-derived `r1p` schema and
`r1_h3` examples (`texts.geometry_messages`, `texts.r1p_schema`), and it inserts an r1 plan. Meanwhile the system
text takes the arm's own deltas (`texts.instructions`), and `check_attempt` judges by the arm.

**Failure scenario (verified with the probe):** the same scripted list and stool reply, run under each arm:
- **B0** makes 4 geometry calls. Each one comes back `klass="refused"`, `m1_pass=False`, faults `["unknown_field"]`.
  The sample is recorded as an M1 failure, with real calls spent, and nothing says the arm was wrong.
- **B1 and B2** pass. Their "T2" pipeline, though, is a hybrid: B3's H3 schema and examples under B1's or B2's
  instructions, which lack H3's deltas. A runner that labels it `arm: "B2"` records a pipeline that doesn't exist in
  the design. The brief's baseline and every step build on B3 (brief, line 25; O165 "on B3 alone").

**Fix (unverified):** refuse any arm that isn't an r1, H3 arm in `run_sample` (or name B3 alone, as the brief does),
next to the hosted refusal, and add a test row for B0 and for B2.

### SHOULD-FIX 2: `t2.py::Setting.constrained` changes the wire and the verdicts, but neither the pipeline nor the record names it

`constrained` decides two things on both calls:
- whether `response_format` is sent;
- how a reply is judged: `insert(grammar=...)` and `check_attempt(grammar=...)` choose the A3 or the A0 parse.

`records.pipeline` holds pack, texts, model, arm, decoding and engine. The calls hold only `messages_digest`. Stage
1b's run header kept `schema_digest` for exactly this, and `outcomes.py:84` re-derives `constrained` from it. Stage
1c's records have no equivalent. `run_sample` refuses hosted arms, so the only designed value here is `True`; the
field is a free bool all the same.

**Failure scenario:** a step 5 runner builds `Setting(constrained=False)` for B3, by mistake or for a probe. Its
samples get the same pipeline digest, and so the same sample keys, as the constrained run. Step 5's scorer must
re-derive every outcome from raw replies (plan step 5), and it has nothing to tell it which parse to use. A fenced
reply judged as A0 when it was recorded, then re-judged as A3, changes class. Either the digest check fails for an
unexplained reason, or two different pipelines merge under one key.

**Fix (unverified):** for T2, derive `constrained` from the arm (local means constrained) and drop the field. If an
unconstrained local mode is ever wanted, put the schema digest into `records.pipeline`, as brief §6 does for the
hosted path ("its pipeline digest names that path").

Related, same class, pre-existing in step 2: `formats.yaml` (the `parts-1` schema, sent on the wire as the list
call's `response_format` and used by `read_parts`) is in neither `records.TEXT_FILES` nor the pack's hash. An edit to
its `maxItems` changes requests and verdicts without changing the pipeline. Step 3 is the first code to send it.
Step 5's deferral "the runner hashes what each loader parsed (F1)" may cover it, but it doesn't name it. Name it
there, or add it to the pipeline: brief §9 says "three text files", so that is a contract edit for the owner.

### SHOULD-FIX 3: O164's per-step and by-code counts have no owner after step 3

O164 (1) says a `parts_budget` refusal is "counted in the run record per sample and per step … every list refusal
is counted by code too". Plan step 3 repeats "counted per sample and per step in the record". The code has:
- `listcall.budget_refusals`, a per-sample count derived from the faults, called only by tests;
- the docstring: "a step's [counted] by the runner".

Plan step 5 (runset, scorer, exit test) says nothing about budget counts or list-refusal counts by code.

**Failure scenario:** step 5 builds the runner from its own checklist, which doesn't mention these counts. The step
P and T2 reports then have no per-step `parts_budget` count. That is the number the owner asked for to "see if they
continue to limit us", so an owner direction is dropped without anyone deciding to drop it. This is a deferral with
no trigger.

**Fix (unverified; a plan edit, no code):** add to plan step 5's Files and exit test: the scorer counts list
refusals per sample, per step and by code (`parts_budget` among them), from the records, and the report prints
them. Or record a deferral row naming step 5 as its trigger.

### NIT 4: `t2.py::_ends` and `t2.py::fed_back` restate stage 1b's loop contract

- `_ends` copies `loop.ends`' end causes (`protocol.TRUNCATED`, `DECLINED`, the last retry) with a different pass.
- `fed_back` copies `feedback_1b.message`'s assembly (sort by step, join, closing sentence) so it can append the
  step 6 sentences.

Stage 1b is frozen, so drift is unlikely. Still, the module docstring says "the loop ends as stage 1b's does
(`loop.ends`'s causes …)", and the code restates those causes instead of calling `loop.ends`. If stage 1b's end
causes were ever edited (it was edited for C2 after its runs, per step 2's review), T2 would silently keep the old
rule.

**Possible fix (unverified):** `passed or (not loop.passes(arm, c) and loop.ends(arm, c, attempt, RETRIES)) or
attempt == RETRIES`. That equals `_ends` only if an attempt that passes M1 is never TRUNCATED or DECLINED. I didn't
check that, so the author should, with a test. Alternatively, leave the code as it is and cite why in the docstring.

### NIT 5: `chat.py::loop_chat`'s docstring now misstates its future caller

The docstring says the kept calls are "for the runner to record with its role and round". T2's runner path doesn't
use `loop_chat`: `run_list` and `run_geometry` call `host.call` themselves. `loop_chat`'s only caller is now
`replay.py`. The wire is still one path, since both go through `request.body` and `host.call`. The docstring tells a
step 5 author the wrong place to plug in, though: P and T1 could use `loop_chat` with `loop.run_sample`, but T2
can't. Reword it to say which steps it serves.

### NIT 6: `listcall.py::budget_warning` names no sample

The warning reads "warning: parts_budget (parts): the list asks for 13, the limit is 12". In a batch of about 20
prompts × 3 seeds, the operator can't tell which sample hit it. `run_list` has the base seed but not the prompt id.
Either pass the key in, or have the runner prefix the line. Cheap now, and it is O164's "loud" purpose.

### NIT 7: `PACK_4` is redefined in three test modules

`test_specgen1c_insert.py`, `test_specgen1c_sentences.py` and `test_specgen1c_texts.py` each define
`PACK_4 = STAGE1B / "packs" / "pack_04.yaml"`. That's one constant in three places. Move it to `_support1c.py`.
