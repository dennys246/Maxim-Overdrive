# Determinism and replay review: stage 1c step 4 (working tree on af9e0bf)

Reader: Determinism and replay lens, round 1. Read: the export `rv4_det` (round.py, t2.py, listcall.py and their tests,
plus seeds.py, rounds.py, feedback.py, records.py, view.py, texts.py, parts.py, calls.py, stage 1's
`score.Sample.degenerate`/`prompt_meta`, stage 1b's `outcomes._degenerate`, `reply.read`, `loop.attempt_record`),
`step4.diff`, brief §5, §7 Seeds, §9, plan step 4 and §3 choices 15–16.

**Verdict: no BLOCKER. One SHOULD-FIX (a replay input the record does not bind), two NITs.**

## What ran

Python: the specgen1c-build venv, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Probe scripts are in
`<scratchpad>/probe4det/` (they import the export's spikes and its test fixtures).

1. **Two hash seeds** (`probe.py`, `PYTHONHASHSEED` 1 and 2). Four scripted T2+T3 samples (prompt "a small stool",
   base seed 7). For each: sha256 of every request body (`Model.bodies`) and of the call records with `wall_s` removed,
   plus the scored index:

   | script | outcomes | scored | bodies | records (less wall_s) |
   |---|---|---|---|---|
   | SAME, WORSE, DONE | kept, not_kept, done | 2 | e18e5697f6a89404 | 39b536f2b1650e2b |
   | WORSE, SHORT, BROKEN | not_kept, not_kept, failed_m1 | 1 | 4a53706092b30f6e | b73f2dd9eca488a4 |
   | REFUSED, SAME, UNREAD | list_refused, kept, unread | 3 | d7c2f6ff11742336 | 188b0649daefed80 |
   | SAME, WORSE, DONE, meta expect=[wood, steel] | kept, not_kept, done | 2 | e18e5697f6a89404 | 39b536f2b1650e2b |

   Identical under both hash seeds, line for line. Seeds sent: 10007, 7, 21007, 22007, 23007.
2. **Re-derivation from the record alone** (`probe3.py`, `PYTHONHASHSEED=2`). From the JSON round-tripped call
   records of a REFUSED, SAME, WORSE sample, plus the prompt text and `meta={}`: rebuilt the list with `check_list`,
   the start object with `insert` + `check_attempt` (overflow → `length`, as `run_geometry` does) + `round.current`,
   then for each round rebuilt `round_messages`, compared `calls.messages_digest` with the recorded one, judged the
   raw reply and applied `rounds.outcome`. All three digests match, all three outcomes match
   (list_refused, kept, not_kept), and the scored index re-derives (3). So a T2+T3 sample is replayable from its
   record **given the prompt's text and meta**, which come from outside it (see S-1).
3. **Meta is load-bearing** (`probe2.py`). Script: a one-primitive seat revision, WORSE, DONE. With `meta={}`:
   outcomes not_kept, not_kept, done, scored 1, round digests `…d60938d80ce6, …8be5bc0f7d18, …d429b370737a`. With
   `meta={"single_ok": True}`: kept, not_kept, done, scored 2, digests `…d60938d80ce6, …0c2e4d8f5662, …eca8e532b4f1`.
   Round 1's message is the same; rounds 2 and 3 differ (history line and current object), and so does the scored call.
4. `test_specgen1c_round.py` + `test_specgen1c_t2.py`: 43 passed under `PYTHONHASHSEED` 1 and 2.

## Answers to the brief's questions

- **Purity of a round's body.** `round_messages` reads only: the pack's `user_template` and `round_instructions`
  (pack and texts, both hashed into the pipeline), `numbered(now.listed)` (walks `listed.parts` in order),
  `object_text(now.parsed)` (`generate.compact`, i.e. `json.dumps` in the parsed dict's insertion order, which is the
  order `insert` writes the top level in, `R1_KEY_ORDER`, and the order the reply wrote each primitive's keys in, fixed
  by the grammar locally), `render(VIEW_1, …)` (index-order walks; step 3's two-process test), the instrument's
  `contact_tolerance_um`, and `history` (`feedback.history_line(k, outcome)`, a fixed template per outcome).
  `request.body` adds the round seed, engine, decoding and `round_grammar` (texts' schemas, YAML order). No
  `hash()`, no clock (the only clock is `look.clock`, passed to `host.call` and landing in `wall_s`), no set or dict
  iterated into text: a grep of round.py and t2.py for `hash(`, `time`, `set(`, `.items()`, `.keys()`, `.values()`
  finds only `m2_flags`'s generator over `score.Sample.degenerate.items()` into a frozenset.
- **`m2_flags` as a frozenset.** It reaches only `Standing.m2_flags`, read by `rounds.replaces` as `<=`. It is not
  written into any record (`_record` takes `call.record`, `outcome`, `VERDICT_KEYS` from stage 1b's attempt record,
  and the faults lists, all in fixed order) and not into any text. Order cannot leak.
- **Floats.** The view prints integer micrometres through `measure.cm`; `object_text` re-dumps the parsed values,
  `json.dumps`'s shortest repr for a float, so the same raw always gives the same text. Not a determinism risk.
- **Seeds.** Each round calls `call_seed(seed, ROUND, round_k=k)` once, attempt 0, never retried (one call per
  `k` in `run_rounds`; no retry path). Ranges: geometry 0–399, list 10000–10399, rounds 21000–23099, disjoint by
  construction, and `seeds.py` refuses inputs outside them. `records.check_call` holds every recorded round seed to the
  schedule and `_check_schedule` to rounds 1, 2, 3 after a geometry call; the tests run every T3 sample through
  `held_as_a_record`. The budget warning in `_judge_t2` names the base seed, as the list call's does; stderr only.
- **What a round depends on that the record does not hold.** Prompt text and `meta` (S-1); the pack, texts,
  instrument, arm, decoding and engine are pinned by the header's pipeline and provenance; the view and round code by
  the tree. Everything else (the list, the start object, each kept revision, the history) is a function of recorded
  raws and finishes, and probe 2 rebuilds it.

## Findings

### S-1 (SHOULD-FIX; deferrable to step 5 with that trigger) — `t2.py::run_sample`, `round.py::run_rounds`, `round.py::m2_flags`: the meta that decides outcomes and later rounds' messages is a free parameter, neither recorded nor bound to the prompt id

`meta` feeds `m2_flags` → `Standing` → `rounds.outcome` → (a) which object round k+1 shows, (b) round k+1's history
line, (c) the scored index. Probe 3 shows a one-key change (`single_ok`) changes rounds 2 and 3's message digests and
the scored call. The sample record holds `prompt_id`, the prompt set's hash and `{stratum, family, seen}`, never
`single_ok` or `expect`; and `run_sample(t, prompt=…, seed=…, meta=…)` takes the prompt text and its meta as two
independent arguments, so nothing ties either to the recorded `prompt_id`.

Failure scenario: step 5's runner passes the record's own `prompt` block (`{"stratum": …, "family": …, "seen": …}`)
or `{}` as `meta` (the tests' `META = {}` is exactly that shape). Every `a_single`/`b_one_material` judgement in T3
is then made without the prompt's `single_ok`/`expect`; a revision is kept or refused wrongly, and the model is sent
round 2 and 3 messages the pipeline would not send. The record is internally consistent (seeds, schedule, digests of
what was actually sent), so `records.read_run` accepts it. A scorer that "re-derives every outcome from raw replies"
with `score.prompt_meta()[prompt_id]` gets different outcomes for those rounds, but it cannot re-derive the replies
the model would have given to the right messages: the run is silently not the pipeline it names. The same holds if
`prompt` and `meta` come from different rows.

Fix (unverified as a design; the rebuild itself verified by probe 2): either take the prompt as one stage 1 prompt
row (`protocol.load_prompts` row: id, text and meta together) so text, meta and `prompt_id` cannot part; and/or make
step 5's scorer rebuild every round's messages from the record (probe 2's procedure, meta from
`score.prompt_meta()[prompt_id]`) and refuse a sample whose recomputed `messages_digest` differs. The second also
catches any future drift in round code between run and score. If deferred: a step 5 checklist item with this trigger.

### N-1 (NIT) — `tests/test_specgen1c_round.py`: no two-process hash-seed test for a round's body

The view has its two-`PYTHONHASHSEED` test (view.py's docstring); the round's own text (`object_text`, `numbered`,
the history block, `round_grammar`) has none, and the step's exit test does not ask for one. Today it holds (probe 1),
but a later edit that, say, builds `head` from a set of unshown keys or joins history from a dict would pass every
in-process test. Fix (unverified): one test that runs probe 1's SAME, WORSE, DONE script in two subprocesses with
different `PYTHONHASHSEED`s (through the isolation-allowed spawn site the view test uses) and compares the bodies'
digest.

### N-2 (NIT) — `round.py::judge` (and the comment in `run_rounds`): an overflow is read with `finish=None`, not mapped to `length` as `t2.run_geometry` does

`run_geometry` reads an overflow as `finish="length"` (truncated, the convention stage 1b's `outcomes._b_outcome`
re-derives with); `judge` passes `call.finish` (None), so `read("", None)` returns `PARSE_FAILURE`. The outcome is
`unread` either way and an unread round records no `klass`, so no recorded field differs today, and probe 2's rebuild
agrees. But the comment says "unread, as a truncated reply is", and a scorer written to stage 1b's convention would
classify the same call differently from the loop if a future record ever carries `klass` for unread rounds. Fix
(unverified): map overflow to `length` in `run_rounds` before `judge`, as `run_geometry` does, or say in the comment
that the class is parse failure.

## Not findings (checked and held)

- Round seeds, no retry, disjoint ranges, the reader's schedule and scored-index checks: held.
- `Current.parsed` is a mutable dict inside a frozen dataclass, but each `Current` gets its own from a fresh `read`
  call and nothing mutates it: no shared-state leak between rounds.
- The scored index arithmetic in `t2.run_sample` (`len(calls) + scored_round - 1`) points at the kept round's call
  (probe 1: 2 and 3; probe 2: 3).
- `listcall._stderr` → `stderr` rename: no behaviour change.
