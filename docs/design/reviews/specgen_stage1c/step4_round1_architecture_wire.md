# Architecture and Wire integrity review: stage 1c step 4 (working tree on af9e0bf)

Reader: Architecture and Wire integrity, plus a Bio-faithful reading of the round's text. Scope: `spikes/specgen1c/round.py` (new), the `t2.py` and `listcall.py` edits, `tests/test_specgen1c_round.py`, and the `test_specgen1c_t2.py` edits. I read them against brief §5, §7 Seeds and §9, plan step 4 and §3 items 12 and 14 to 16, O164, O165, O165a, O165b, O165d, `texts_05.yaml`, `pack_05.yaml` and `feedback.yaml`.

What I ran in the export: `test_specgen1c_round.py` and `test_specgen1c_t2.py` (43 passed); `ruff check` and `ruff format --check` on `spikes/specgen1c/` (clean); two probes, cited below (`scratchpad/probe4.py`, `probe5.py`). mypy didn't run cleanly in this environment: the installed `simcore` lacks `py.typed` here. That is environment noise, not a finding, and the strict-mypy check by hand is the Executor's.

## Answers to the questions

**Does round.py follow the round as the brief states it?** Yes, in substance. The system turn is `round_instructions`: the arm's geometry text with `checks` emptied (the fault paragraph removed), under T2 the `scope` and `reply` slots that open the list, then the goal. The user turn holds, in order, the prompt (`pack.user_template`), the list (T2 only), the object without `intent` or `name` with one primitive per line, the view, and the history lines. I printed a real round message (probe4) and it matches the brief's order.

**"Re-serialized from its spec".** The code re-serializes step 1's parse of the text the check read, not `Checked.spec`. I think that reading is the only one that works. The converted spec has dropped the plan and turned H3's `at_cm`/`size_cm` into min/max corners, so "in the arm's form" can only come from the parse. For B3 under a grammar the parse is lossless: whole centimetres, keys in the grammar's order, `generate.compact` keeping that order. The module docstring states the reading honestly ("from its parsed form"). No finding. The hand-off should say the reading was made, because the brief's words differ.

**User-turn layout against texts_05's intent.** It is consistent. The heading "Your object (write intent and name afresh):" sits over an object that has neither key, and the grammar forces both into the reply. "Parts list:" (not "fixed") matches `slots_t2.scope`'s "You may change the parts list". The two text defects are SF-5 and N-1 below.

**Grammar and request shape.** The body is `request.body(...)`, the same builder T2's calls use. `response_format` is `{"type":"json_schema","json_schema":{"name":"spec","schema":{"anyOf":[round-1 or the arm form, done-1]}}}`, and `test_each_round_is_one_call_at_its_seed_under_the_form_or_done_grammar` pins it. Nested `anyOf` already runs through llama.cpp in every pack (`rests_on`, `on`). Nothing in the repo exercises a root-level `anyOf`. I believe llama.cpp's `json_schema_to_grammar` treats a root union like any other union, but I haven't verified it here. If it can't, llama-server answers 400 with another error type, `calls.from_answer` raises `CallFailed`, and the sample stops loudly, never silently `unread`. The O165b dry run is the first real check (see "Deferred here"). The hosted lane (step 6) is a separate risk: whether the provider's structured output accepts a root `anyOf` is unverified (N-5).

**Records and the scored index.** `check_sample` accepts the round calls, and every test runs them through `t2t.held_as_a_record`. Each round record carries `role="round"`, `round=k`, `attempt=0`, the schedule's seed, `messages_digest` (pinned by `test_each_round_records_its_message_digest`), `outcome` and `faults`, and for a revision also `VERDICT_KEYS`. Plan §3 item 16 allows extra keys. The scored index is right: `len(list calls) + i` when nothing was kept, else `len(list + geometry calls) + kept_round - 1`, which is the kept round's call. It stays on the last kept round when a later round is `done` or `unread`. A scorer can re-derive every round outcome from what is recorded:
- the start is `loop.scored` over the geometry records;
- its list is the passed list call's raw reply;
- `meta` comes from the prompt set via `prompt_id` and the set hash in the key;
- each revision is its own raw reply.

One thing that bears on re-derivation is not recorded: which mechanisms produced the calls (T2, T3, `view-1` against `view-1a`). That is SF-1.

## Findings

### SHOULD-FIX 1: `t2.py::Setting.rounds` changes the calls and the scored object, but `records.pipeline` doesn't name it

`rounds` decides whether round calls are made and which call is scored. `records.pipeline` digests pack, texts, model, arm, decoding and engine, and none of those changes when T3 is switched on. The same is already true of T2 against B3 alone (step 3), and of `view-1` against `view-1a`: `VIEW_1` is hard-coded in `round_messages`, and plan item 12 keeps `view-1a` as a fallback.

**Failure scenario:** step T3 runs "both pipelines on the same dev prompts" (brief §7): the current pipeline (B3 with T2) and the candidate (B3 with T2 and T3). Unless the runner happens to write two different `arm` strings, both headers carry one pipeline digest. Every sample key (step, pipeline, prompt set, prompt, seed) then collides across the two runs. Labels and the panel are keyed by sample key, so a label for one pipeline reads as the other's. A cross-file scorer can't tell the two apart except by noticing round calls. And a sample whose scored attempt failed M1 has byte-identical calls under both pipelines.

Step 3's SF2 (`constrained`) was this same class, and it was fixed by removing the flag. Here the flag can't be removed, because T3 is a real on/off mechanism.

**Fix (unverified):** make the pipeline name the mechanisms. Either a `mechanisms` key in `records.pipeline`, or a fixed rule for the `arm` text (for example `B3+T2+T3/view-1`) that the reader checks. This is a brief §9 contract question, so it goes to the owner. It must be decided before step 5's runner writes a record. If it is deferred, it needs an explicit item in plan step 5's "Deferred here", and the plan has 6 words left (2,494 of 2,500), so something must be cut to make room.

### SHOULD-FIX 2: `round.py::Look.t2` is a free flag that restates `Current.listed is None`, and the non-T2 path has no caller

`Look.t2` and `start.listed` say the same thing, and nothing holds them together. Probe4 shows both bad combinations:
- **`t2=False` with a list:** the user turn shows the r1 object with its plan and no list, but the view still prints "1 built, at least 1 listed", against a list the model never sees. The grammar is r1. The message contradicts itself.
- **`t2=True` without a list:** `assert now.listed is not None` raises `AssertionError`. Under `python -O` the assert is stripped, and `numbered(None, ...)` raises a `TypeError` instead.

`t2.look()` always sets `t2=True`. So `t2=False` exists only in `test_without_t2_...`, which builds it by editing `Look.__dict__`. No shipped path runs T3 without T2. Stage 1b's B3 loop is frozen, and plan step 5 doesn't name who builds the T3-without-T2 sample, although brief §2 says T3's "view and round are stated whether or not T2 was kept". `run_rounds` also lacks `run_sample`'s guard: it would accept a hosted arm, or one without H3, and read its reply as A3 under a grammar.

**Fix (verified by probe that both bad states are reachable today; the fix itself unverified):**
- Drop `Look.t2` and derive it from `start.listed is not None`, or refuse a mismatch with `ValueError` when `run_rounds` starts.
- Give `run_rounds` the arm guard `run_sample` has (local, r1, H3).
- Name the non-T2 caller in step 5, or say in the hand-off that the non-T2 branch is capability until then.

### SHOULD-FIX 3: `VERDICT_KEYS` has two owners, `round.py::VERDICT_KEYS` and `t2.py::VERDICT_KEYS`

The two tuples are identical. If a key is added to T2's geometry record, round records silently stop carrying it, and a scorer that compares a round's recorded verdict with a geometry call's will diverge. `t2.py` already imports from `round.py`, and `round.py` doesn't import `t2`.

**Fix (verified that the import direction allows it):** delete the tuple in `t2.py` and import `VERDICT_KEYS` from `specgen1c.round`, or move it to a module both import. One line each.

### SHOULD-FIX 4: `round.py::_judge_t2` restates T2's attempt check from `t2.py::run_geometry`

Both places run the same three steps: `insert(text, listed, grammar=True)`, then `check_attempt(...)`, then `listcheck.list_faults(listed, c)`. Brief §5 says a revision "runs steps 1 to 5 and the list check", meaning the same check as the geometry call. Today the two copies agree. Anything step 5 or a later fold adds to T2's attempt check (another post-step-5 check, or the hosted `schema=` argument step 6 needs) has to be added in both places. Missing one means a revision is judged more leniently than the attempt it would replace, and the "never lowers C1" property then holds only by accident.

**Fix (unverified):** one helper, for example `listcheck.check_inserted(content, listed, *, arm, inst, arms_yaml, finish) -> (Checked, counts)`, called by both sites.

### SHOULD-FIX 5: a round shows the list without `source`, but `round-1` requires `source` for every part (`round.py::round_messages`, `texts.py::numbered`)

The round shows the list in the geometry call's line form (`0: seat (seat), 1 or more primitives, on legs`, from probe4). That form omits `source`. The `round-1` reply then asks for the whole list in `parts-1` item form, `source` included. So every revision writes each part's `source` without ever having seen it.

**Failure scenario:** a kept revision's list carries the round's guesses for `source`, not the list call's judgement. A step 5 report or label page that reads `source` (brief §4: "only the labels show a part beyond the prompt") then reads values that changed when no part changed.

This is a text and contract choice, not a crash. **Fix (unverified, needs the author's or owner's call):** add a round part line that shows `source`, a `texts_05.yaml` addition made before any run reads that file; or state in plan §3 that a round may rewrite `source` and that `source` is read from the list call only.

### NIT 1: `texts_05.yaml::round.goal` claims a history in round 1

The goal says "You are shown ... what happened to your earlier revisions", but round 1 shows no history block and no heading. That claims more than the message holds, which O164's text rule forbids ("claims no more than the checks find" in spirit). A literal model may look for a history that isn't there. Possible fixes: "and, after the first round, what happened to your earlier revisions", or show the heading with "none".

### NIT 2: `round.py::m2_flags` copies `outcomes._degenerate`'s 13-argument `score.Sample` construction

The copy is acceptable: stage 1b is frozen (`freeze.sha256`), and `_degenerate` returns a bool where `m2_flags` needs the flags by name. But nothing pins the two together. **Fix (verified on two cases with probe5):** add a test asserting `bool(round.m2_flags(c, meta)) == outcomes._degenerate(c.spec, meta)` over the fixtures. For example, a lone seat gives `['a_single']`/True with `meta={}` and `[]`/False with `{"single_ok": True}`.

### NIT 3: `round.py::Look` duplicates nine fields of `t2.py::Setting`

The import cycle (`t2` imports `round`) explains why `Look` exists. Even so, any call-setting field added later (a hosted schema, a warn sink) has to go into both. A cleaner shape is for `Setting` to hold a `Look` plus `rounds`.

### NIT 4: the overflow rule is implicit in a round

The list and geometry calls map `context_overflow` to `finish="length"` explicitly. A round relies on empty content never parsing, which the comment states. The outcome is the same (`unread`), but a fourth call site now restates the rule a different way. A `Call.read_finish` property could own it.

### NIT 5: hosted lane (step 6), root `anyOf`

Whether the step 6 provider's structured output accepts a root-level `anyOf` is unverified. Step 6's "T2's and T3's loops on that path" should check it when that path is built.

### NIT 6: smaller points

- The plan's step 4 "Files" says the `Standing` is "built from stage 1b's `Outcome`". The code builds it from `Checked`, as `Outcome` does (`len(rule_faults)`), and `test_specgen1c_rounds._c1` holds it to `Outcome.c1_candidate`. The wording drifts from the code; fix it only if the budget allows.
- The `t2.py` module docstring still describes a sample as list then geometry. Only `run_sample`'s docstring mentions the rounds.
- `listcall.budget_refusals` counts a round's `parts_budget` together with the list call's. Step 5's "counts a step's list refusals by code" should split them by role if O164's count means the list call's alone.

## Plan "Deferred here": status

| Item | Status | Evidence |
|---|---|---|
| N-4, one primitive per line | done | `object_text`; the exact layout is pinned in `test_a_round_is_a_fresh_conversation_built_from_state` |
| N-d / N2-a, the `round-1` list read by `parts.read_parts` | done | `_judge_t2` → `judge_list` → `read_parts` (strict decode, schema, `_whole_names`); `test_a_refused_revised_list_...` covers `parts_ref` |
| N6, a revised list's `parts_budget` warned and counted | done | `_judge_t2` warns with `listcall.budget_warning`; `test_a_revised_list_over_budget_warns_...` checks stderr and `budget_refusals == 1` |
| O165b dry run (three dev prompts, R, read by hand) | **open** | needs a model on the mini, and there is no driver in the diff (no `__main__` beyond `replay.py`; `runset` is step 5) |
| The view first measured: `view-1` | done in code (`VIEW_1` hard-coded) | its identity in the pipeline is part of SF-1 |

The dry run is also the first real-wire check of the root `anyOf` grammar. Its read should record that both branches decoded (a `done-1` and a `round-1`), and say whether any round "corrected" an orientation (reopens N-3) or misread a grid column (reopens D11).

**Plan edits needed.**
- SF-1 needs a home before step 5: a brief §9 or plan step 5 line, with the owner's ruling.
- SF-2's non-T2 caller needs a named step.
- At 2,494 of 2,500 words, both need cuts elsewhere. Candidate: the step 4 "Deferred here" items above, which can be trimmed to "done" once folded.
- Nothing else in the plan is wrong enough to spend words on.
