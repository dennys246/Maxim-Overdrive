# Trust boundary lens: agent line part 1 (phase1/agents-stimuli), delta 1

- Lens: Trust boundary (`docs/code_review.md`)
- Round: delta 1 (the second and last round)
- Head: `5f57d17a` (fold of round 1 over `126efab0`)
- Read: `<scratchpad>/fold.diff` (all 32 files, the src, scripts and test hunks closely); `round1_trust.md`,
  `round1_fold.md`; in the export: `core/digest.py::check_digest`, `core/checks.py::shown`, `core/readonly.py::frozen`,
  `docs/plans/next_steps/agents_3_codec.md`, `docs/plans/checklists.md` (the receipt lines), `agent_channel.md` §4,
  `pyproject.toml` (layers and agents contracts).
- Ran: all in `<scratchpad>/delta_trust_copy` (a copy of the export, `simcore.__file__` checked to point there,
  `PYTHONDONTWRITEBYTECODE=1`; deleted afterwards). Single files only: `test_stimuli_wire.py` (62 passed),
  `test_stimuli_rows.py` (85 passed), `test_laws.py` (store subset, 12 passed; whole file 73 passed),
  `test_lint_gates.py` (24 passed), `test_refusals.py`. A probe script over the readers, and the plants named below.

## Status of round-1 findings

| id | round-1 severity | status | evidence |
|---|---|---|---|
| TB-1 | SHOULD-FIX | fixed | `wire.py::read_bound_frame` (slice `[: MAX_BINDINGS + 1]`); `test_stimuli_wire.py::test_a_frames_document_holding_more_values_than_bindings_is_refused_not_cut`. Plant `[:MAX_BINDINGS]`: 1 red (run). |
| TB-2 | SHOULD-FIX | fixed | `physics.py::Physics.run_tick` hands every non-store law `blind = replace(inputs, store=None, held=None)` in both branches; `test_laws.py::test_a_law_that_writes_no_body_field_is_handed_no_store`. Plant `blind` → `inputs` in both branches: 2 red (run). Substep laws build `LawInputs` without a store (`physics.py:198`, `heat.py:133`), so no other path hands one. |
| TB-3 | SHOULD-FIX | fixed (wire half); apply_tick half unguarded, see N2 | `wire.py::Receipt.__post_init__`, `::BoundFrame.__post_init__`, `timing.py::apply_tick` all use `shown`; probe: every 10**5000 / -10**5000 case gives a 76–117 char message. `test_stimuli_wire.py::test_a_frame_echoes_a_huge_integer_bounded` holds the wire half (plant: drop `shown` from tick and seq messages, 1 red). Dropping `shown` from all three `timing.py` messages: 85 passed. |
| TB-4 | SHOULD-FIX | fixed (one NIT on the reason text, N4) | `gate_rows_agents.py::AGENT_GATES`: `StimulusRow`, `row`, `receipt_kind` → "no input"; `read_bound_frame`, `read_binding_table` → `_REPEATED` "partial"; `bindings_digest` → wire.py "no input". `test_lint_gates.py` 24 passed. |
| TB-5 | NIT | open (code fixed, no test holds it) | `schema.py::validate_bindings` now echoes `shown(stray)`. Plant: back to `{stray}`: `test_stimuli_rows.py` 85 passed. The commit groups TB-5 under "a 10**5000 test", but no test sends a stray list. |
| TB-6 | NIT | deferred, accepted with a condition | Reason accepted: the agent channel's frame is length-prefixed with a per-kind ceiling checked before allocation (`agent_channel.md` §4), which bounds a frame's receipt count before `read_bound_frame` sees it. Trigger: agent line part 3 (the codec). Condition: today the deferral is written only in `round1_fold.md`; neither `agents_3_codec.md` (scope item 3, "codec-level bounds") nor `checklists.md` names it. It must be written into one of them before hand-off, or it is dropped, not deferred. |
| TB-7 | NIT | fixed | `wire.py::Binding`, `::BindingTable`, `_values`: `OVER_BUDGET`, as `ListOf`. `test_stimuli_wire.py` cases updated. Plant: `Binding`'s back to `OUT_OF_RANGE`: 1 red (run). |
| TB-8 | NIT | open (code fixed, no test holds it) | `run_tick`: `view = None if held is None else HeldFor(...)`. Plant: back to `held and HeldFor(...)`: `test_laws.py` 73 passed. No test hands a falsy `StoreReader`. The commit claims no plant for TB-8, so no false claim. |
| TB-9 | NIT | fixed for its stated defect; the `L_us` ceiling half untracked | `timing.py::apply_tick` refuses `observed >= 2**53` and `applies >= 2**53`; `test_stimuli_rows.py::test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused` (plant ceiling off: 2 red, run). Round 1's other half, a contract ceiling on `L_us` (any value up to about 2**53 ticks of latency is still accepted, so one intent can wait in a queue for the life of the world), was neither done nor deferred. It needs a deferral with a trigger: agent line part 4, where `L_us` first comes from a model. |

No round-1 finding of mine was among the author's proposed deferrals except TB-6, handled above.

## New findings in the fold diff

### N1 SHOULD-FIX `src/simcore/core/stimuli/wire.py::BoundFrame.__post_init__` via `src/simcore/core/digest.py::check_digest`: the digest echo is unbounded again

The fold replaced wire.py's `_digest` (which echoed `shown(value)`) with `core.digest.check_digest`. Its
`bad_version` message echoes `match['scheme']` raw, and the scheme regex `[a-z0-9]+/[a-z0-9]+-[0-9]+` has no length
bound. So the fold turned a bounded echo into an unbounded one on a "meets" gate (`BoundFrame`; `read_bound_frame`
"partial" only for repeated keys).

Failure scenario, run: `BoundFrame(registry_digest="a"*10**6 + "/b-1:" + "ab"*32, ...)` and `read_bound_frame` of a
document with that `bindings_digest` → `bad_version`, a 1,000,080-character message each. A worker or a log line
that echoes refusals carries the whole thing, bounded only by whatever frame ceiling part 3 sets. Round 1's 10 MB
digest probe was bounded. `converters.py` calls `check_digest` too, so the gap predates this branch there, but this
branch is what puts it on the agent wire.

Fix (verified for behaviour): in `check_digest`, `shown(match['scheme'])` (digest then imports `checks`, which is
already on `AGENTS_SURFACE`). A test sending a 10**6-character scheme and asserting the message is under 300
characters passed with the fix and went red without it. I did not run lint-imports or the grimp closure test; the
commit's "digest imports only refusals" sentence would need updating. Bounding the scheme in the regex (e.g.
`{1,16}`, so a longer one is `bad_shape`) is the other way, unverified.

### N2 SHOULD-FIX `tests/test_stimuli_rows.py::test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused` and `::test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size`: two assertions can't fail on what they claim to guard

- The first test's docstring says "the echo is bounded however large `L_us` is", and asserts `len(str(...)) < 200`.
  Its largest `L_us` is `2**80` (25 digits), which prints short without `shown`. Plant: remove `shown` from all three
  `apply_tick` messages: 85 passed (run). So TB-3's `apply_tick` half has no guard, and that assertion can't fail.
- The second test's new `(2**53, OUT_OF_RANGE)` case asserts only the code. Plant: drop the upper bound
  (`0 <= observed < TICKS` → `0 <= observed`): 85 passed (run), because the `applies >= TICKS` check then refuses
  the same input with the same code, blaming `field="L_us"` for a bad observed tick. The observed-tick ceiling has no
  guard, and a regression that misattributes the field passes.

Failure scenario: someone simplifies `apply_tick` and drops either line. Every test stays green, and an observed
tick of 10**5000 raises an uncoded `ValueError` ("Exceeds the limit (4300 digits)") from building the message, on a
"meets" gate.

Fix (verified for the first half): use `latency_us=10**5000`, plus `observed_tick=±10**5000`, with the length
assertion. Written in the copy, it passed on the head and went red (3 cases) with `shown` removed. For the second
half (unverified): assert `field is None` for the observed case, which would tell the two checks apart.

### N3 NIT `src/simcore/core/stimuli/wire.py::read_bound_frame`: the frame's value list is read before it is counted, against the module's own comment

The new comment above `MAX_SITES` says each count is "counted before its items are read". `read_bound_frame` slices to
769 and decodes all 769 hexes, and only the constructor counts. Run: 768 good values and a bad 769th → `bad_shape`;
769 good → `over_budget`. An over-long frame's refusal code depends on what its 769th item holds, and the codes are a
closed vocabulary that logs and receipts key on. The allocation bound holds (769 at most), so this is about the code,
not memory. Fix (unverified): `if len(lst) > MAX_BINDINGS: raise Refused(..., OVER_BUDGET)` before the comprehension.

### N4 NIT `scripts/gate_rows_agents.py::_REPEATED`: the "partial" reason names a codec the frame's reader can't use

The reason says a repeated key "is refused by the strict JSON codec that parses its document (strict_json)". For
`read_binding_table` that is true: the intent log reads with `simcore.protocol.strict_json.decode`. For
`read_bound_frame`, the worker side decodes frames in `simcore.adapters.agents`. That package can't import
`simcore.protocol` (the layers contract puts adapters below protocol), and the agents step path is forbidden `json`
altogether. So the codec that must refuse a frame's repeated key is part 3's, still unbuilt, and not `strict_json`.
`agent_channel.md` §4 states the rule, but `agents_3_codec.md` doesn't list it as a test. Failure scenario: part 3
reads the registry, takes the repeated-key half as already met by `strict_json`, and ships a codec that keeps the last
duplicate. Fix (unverified): give `read_bound_frame` its own reason, "partial: a repeated key is the agent channel
codec's (agent line part 3, `agent_channel.md` §4)", and put the repeated-key test in `agents_3_codec.md` beside TB-6.

### N5 NIT `src/simcore/core/stimuli/receipts.py::_member`: it reads logged strings but echoes them unbounded, under a "no input" row

`receipt_kind` now accepts a code or stage "as its logged string". Its refusal is `TypeError(f"no {kind.__name__}
{value!r}")`. Run: a 10**6-character string gives a 1,000,017-character message. The row says "no input", which holds
only while every string comes from the code's own enums. The docstring advertises log strings, and nothing calls it
yet. Trigger: when part 4 or replay feeds it a logged string, a hand-edited log reaches it. Then it needs a coded
refusal, or the string must be mapped to its member at the log reader. Fix now (unverified): `shown(value)` in
`_member`'s message.

## The fold commit message, claims on this lens

- "The bound frame's over-long value list had no test… It has one now": holds. The plant `[:MAX_BINDINGS]` gives 1 red.
- "Every count limit refuses over_budget": holds for every constructor and `ListOf`. The reading order is N3.
- "every echoed integer or list goes through shown(); a 10**5000 tick or seq gives a bounded message": the code holds.
  Tests hold only the frame's tick and the receipt's seq; the `apply_tick` and stray-site echoes are untested (N2,
  TB-5). The digest echo it introduced is unbounded (N1).
- "md5/c14n-1: and sha256/raw-1: are refused bad_version by name": holds (two test cases). The by-name echo is N1.
- Gate rows (TB-4): hold as stated. `test_lint_gates.py` passes. Reason wording is N4.
- "apply_tick… refuses an observed or applied tick at or past 2**53": the code holds. "apply_tick's ceiling off: 2 red"
  holds. The observed ceiling has no guard (N2).
- "non-store laws handed the full inputs: both cases… red": holds (2 red).
- "read_bound_frame sliced [:MAX_BINDINGS]: 1 red; MAX_BINDINGS = 767: 1 red": both hold.
- "_deep_frozen bypassed: 3 red": my plant (keep the `ndarray` check, drop `_deep_frozen`) gave 2 red. With the list
  case also bypassed it would be 3, so this is consistent, not contradicted. Dropping `frozen(...)` in
  `read_bound_frame`: 3 red.
- "Run on the staged tree… 4,907 passed": not rerun (whole-suite runs are off-limits here).

## Verdict

The fold closes the four round-1 SHOULD-FIXes in code: TB-1, TB-2 and TB-4 are each held by a test that goes red,
and TB-3's wire half is too. It introduces one SHOULD-FIX regression: N1, the unbounded digest-scheme echo that came
in with `check_digest`. It also leaves two guards that can't fail (N2). Neither is a BLOCKER. Both are small, and I
verified a fix for each in a copy.

Before hand-off:
- Fold N1 and N2.
- Add tests for TB-5 and TB-8, or have the reviewer of record accept them as code-only.
- Write TB-6's deferral, and N4's repeated-key test, into `agents_3_codec.md`.
- Defer TB-9's `L_us` ceiling to part 4.

N3 and N5 are NITs.

Counts: fixed 5 (TB-1, TB-2, TB-3, TB-4, TB-7, of which TB-3 is the wire half only), fixed-for-stated-defect 1
(TB-9), deferred 1 (TB-6, conditional), open 2 (TB-5, TB-8). New: 2 SHOULD-FIX (N1, N2), 3 NIT (N3, N4, N5).
