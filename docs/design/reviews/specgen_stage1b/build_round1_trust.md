# Stage 1b build, review round 1: Trust boundary

Reviewed: 04837f2 (branch phase6/specgen1b-build) against origin/main 56609d1. Lens: Trust boundary, LLM output into
`place` and the step 5 laws, and every stage 1b file reader.

## Summary

Model text never reaches the feedback messages, the labelling page or the run headers. No reply reaches `place` or
step 5 unvalidated: step 5 runs only after `place` accepted the spec or refused it as `too_small`, which `place` raises
after every other check.

The problem is crashes. A reply holding a very large integer makes `check_attempt` raise instead of returning a
verdict; since the scorer re-derives every attempt from raw text, one such reply leaves its run file impossible to
score. The run, label and test-prompt readers crash on wrongly typed fields where they should refuse them. The grammar
probe crashes on the very input it exists to find. No property test exercises `check_attempt`; a fuzzer found the
integer crash in under 30 s.

What ran (scripts in `<scratchpad>/review/trust/`, on copies or read-only): `probe1.py` (hand-made hostile replies, B0
and B1); `fuzz.py` (Hypothesis, 3,000 random JSON replies, shallow: nearly all ended at step 2 or 4); `fuzz2.py`
(Hypothesis, 8,000 near-valid r0, r1 and H3 replies with 0 to 2 fields mutated, grammar on and off; reached every step:
step 5 on 1,014 B0 and 34 r1 attempts, `plan_rest` 7 times, `plan_ref` 3,720 times, step 4 returning `bad_name`,
`bad_shape`, `out_of_range`, `outside_extent`, `over_budget`, `unknown_field`, `unknown_kind`; for every attempt the loop
would continue it also built `feedback.message(loop.fed(...))`); `fuzzrun.py` (3,000 single-field type mutations of a
real run file through `read_run` and `outcome`); `labels_probe.py` (the labels, key, items, test-prompt and freeze
readers); a probe of `probe_grammar.check_reply`. The package's tests pass in place (211).

Counts: 1 BLOCKER, 4 SHOULD-FIX, 4 NIT.

## Findings

### BLOCKER

**TB1. `reply.py::read` and `reply.py::convert` (through stage 1's `protocol.parse_reply` and `protocol.convert`): an
unbounded integer crashes `check_attempt`.** Over 4,300 digits, `json.loads` raises a plain `ValueError` (Python's
integer-string conversion limit), about 1,500 tokens, under `max_output_tokens: 4096`; `parse_reply` catches only
`JSONDecodeError` and `RecursionError`. At magnitude around 10^310 or more, `protocol.convert`'s `v / 100` raises
`OverflowError` whenever step 2's reach check misses the value: on the minimum side (`"min_cm": [-10**400, 0, 0]` with
`"max_cm": [10, 10, 10]` gives reach 10), on `z_cm` below the top, on a `radius_cm` whose `center_xy_cm` isn't whole.
Reproduced on B0 and B1 (`probe1.py`); `fuzz2.py` found it in 22 of 8,000 (e.g. an r1 cylinder with a 10^400
`center_xy_cm`). `grammar=False` is C2's path when it can't take r1's schema (brief §6), and the tests exercise it. The
scorer re-checks every attempt from `raw` (`outcomes._b_outcome`): one such reply makes `scorer.main` die with a
traceback (it catches only `FileRefused` and the freeze errors), and run files are never regenerated. The B arms are
safe only if the frozen build enforces the schema's integer bounds (W14, unverified at the time). It breaks the rule
that malformed input gets a refusal, never a crash. If the owner rules C2 always schema-constrained and W14 confirms
the ranges, SHOULD-FIX; the scorer exposure remains either way. Fix (verified: monkeypatched in memory; `probe1`'s three
crashing cases became `parse_failure` and step 2 `out_of_range`/`reach` at primitive 0): in `reply.read`, a
`ValueError` from the parse is `PARSE_FAILURE` (stage 1's code unedited); in step 2, before `protocol.convert`, refuse
any whole-centimetre value beyond a bound far above 300 as `out_of_range` at its primitive; test both.

### SHOULD-FIX

**TB2. `tests/test_specgen1b_checks.py`: no property test holds `check_attempt` to "a verdict for any reply".** CLAUDE.md
requires Hypothesis tests that validators never crash on any input (B9), and trust boundaries aim at full branch
coverage; coverage measures only `src/` and `scripts/`, so nothing measures this package's branches. The only
Hypothesis tests are in `test_specgen1b_loop.py` (feedback) and `test_specgen1b_solids.py`. TB1 shipped green; `fuzz2.py`
finds it in about 30 s. Fix (generator verified to reach steps 1 to 5): add `fuzz2.py`'s near-valid strategy as a test,
both grammar modes, every B arm; assert a `Checked` comes back and `feedback.message` words every fault the loop would
feed back; report its reach.

**TB3. `records.py::read_run`, `outcomes.py::outcome`: a malformed run file crashes the scorer instead of being
refused.** 286 of 3,000 mutations crashed, with 26 distinct `KeyError`, `TypeError` or `AttributeError` kinds: an
attempt that is an int or `null`; a missing `raw` or `finish`, or a non-string `raw`; `key.seed` a dict,
`key.prompt_id` a list, `scored` a list; `prompt_tokens` or `wall_s` a string; `head["pack"]` a list. `scorer.main`
prints a traceback, not a refusal naming the file and line. 2,114 were silently accepted, including `scored: true`
(compares as 1). Fix (unverified): in `_sample_key`, check each attempt row's keys and types, the key's field types
(`seed` an int, not a bool; string fields strings), and `head["pack"]` and `head["model"]`; each failure a `FileRefused`.

**TB4. `labels.py::read_key`, `read_labels`: wrongly typed rows crash or silently fail to join.** A list `id` raises
`TypeError: unhashable` in both files; `weight: "abc"` raises a `ValueError` `scorer.main` doesn't catch; a key row with
`seed: "0"` is accepted but its label never matches the sample's key (seed `0`), noticed only by `--decide`
(`require_labels`), while `labelled` quietly counts it unlabelled; a dict `label_set` is accepted through `str()`. The
labels file comes from the page and may be hand-edited. Verified with `labels_probe.py`. Fix (unverified): type-check
every key-row field (string ids and keys, int `seed`, finite `weight`) and `label_set`, each a `FileRefused`.

**TB5. `probe_grammar.py::check_reply`: the grammar probe crashes on the violation it exists to detect.** If the build
doesn't honour the integer ranges, a 4,301-digit integer makes `json.loads` raise `ValueError`; a deeply nested reply
raises `RecursionError`. Only `JSONDecodeError` is caught, and the report is written only at the end, so the whole
probe's results are lost. Verified: a 5,000-digit `part` raises `ValueError`; `"[" * 200000` raises `RecursionError`.
Fix (unverified): catch `ValueError` and `RecursionError`, each a violation.

### NIT

**TB6. `labelpage.py::_items`, `build`: the items header is under-checked, and `label_set` goes into the HTML
unescaped.** `kind` isn't checked; `version: true` passes (`True == 1`); `label_set` is interpolated raw into `<title>`,
`<h1>` and a JS string literal (`x"</title><script>…` lands verbatim, verified); `prims` rows aren't validated (two
malformed ones raise `KeyError` in `_gone`; one builds a broken page); `main` lets `FileRefused` and
`FileNotFoundError` escape as tracebacks. The scorer writes `label_set` itself, so the risk is low. Fix (unverified):
check `kind`; `version` an int, not a bool; `label_set` held to `[a-z0-9-]+`; validate `prims`; refuse in `main` as
`run.main` does.

**TB7. `prompts.py::read_test_prompts`: `id` isn't type-checked.** A list id raises `TypeError` at the uniqueness check;
`expect` isn't checked. Applies only to the sealed file after its hash matches. Verified on a fixture. Fix: `id` a
non-empty string.

**TB8. `freeze.py::read_manifest`: a second `prompts_test` line silently replaces the first.** A repeated file name is
refused, a repeated `prompts_test` isn't (verified). Fix: refuse it too.

**TB9. `reply.py::_reach_cm`: `isinstance(r, int)` accepts a boolean `radius_cm`.** Harmless today (`place` refuses it
`unknown_field`; verified with `"radius_cm": true`). Fix: `_whole(r)`.

## Trust-boundary trace (checked)

| Question | Answer, and evidence |
|---|---|
| Can a reply crash a check? | Yes: TB1. Nothing else in 11,000 fuzzed replies. NaN and ±Infinity give `unknown_field` or `not_finite` at step 4; a boolean is never read as whole except TB9's radius; 100,000-deep nesting is a `parse_failure`; wrongly typed plan fields give `bad_shape`/`plan_form` |
| Can a check hang? | No: a reply is bounded by `max_output_tokens` 4096; before `place`'s 32-primitive budget only `plan.py` runs (at worst about P² + entries × members²); step 5's O(n²) `judge` runs only after `place` accepted at most 32 |
| Does anything reach `place` or step 5 unvalidated? | No: step 4 is stage 1's `outside_world`, then `place`; step 5 only on `verdict.m1_pass`, on the same `authored` primitives; `too_small` raised after every other check |
| Does model text reach the feedback? | No: only `feedback.yaml`, `Fault`'s int indices (`type is int`), and step 4's closed-vocabulary `agent_text`; `fuzz2.py` asserted the model's names never appear |
| Does model text reach the labelling page? | No: `page_prims` exports shape, `mat` (already accepted by `place`) and `rgb`; prompt text from our files |
| Does model text reach the run headers? | No: only each attempt's `raw` |
| Do the file readers refuse with their own refusal? | Instrument, pack, feedback: yes. Run files, labels and key: no (TB3, TB4). Items: partly (TB6). Test prompts: mostly (TB7). Freeze manifest: one gap (TB8) |
| Is every rejection path tested? | Steps 2 and 3 mostly (13 `plan_form` mutations, 4 reach cases). Untested: a non-dict part or primitive in r1, integer bounds (TB1), run-file type checks (TB3). No property test (TB2) |
