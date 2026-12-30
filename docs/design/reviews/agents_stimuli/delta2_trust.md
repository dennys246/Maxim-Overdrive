# Trust boundary lens: agent line part 1 (phase1/agents-stimuli), delta 2, narrow

- Lens: Trust boundary (`docs/code_review.md`)
- Round: delta 2, narrow (the last check; 3b's stop rule applies)
- Tree: fold 2 staged on `5f57d17a` (`<scratchpad>/delta2_export`), diff `<scratchpad>/fold2.diff` (23 files)
- Ran: in `<scratchpad>/d2_trust_copy` (a copy of the export; `simcore.__file__` checked to point there;
  `PYTHONDONTWRITEBYTECODE=1`; deleted afterwards). Single files: `test_stimuli_rows.py` 87 passed,
  `test_stimuli_wire.py` 62, `test_refusals.py` 36, `test_laws.py` 75, `test_lint_gates.py` 24,
  `test_tooling_config.py -k 'agents or surface'` 9. Each plant below was applied, run, and restored.

## Status table

| id | status | evidence |
|---|---|---|
| TB-5 | fixed | `test_stimuli_rows.py::test_a_binding_naming_many_stray_sites_is_refused_with_a_bounded_echo`. Plant `shown(stray)` -> `{stray}` in `schema.py::validate_bindings`: 1 red (watched). |
| TB-6 | deferred, condition met | `checklists.md`, part 1's state paragraph: "Part 3, the codec: a frame's receipts are bounded where the codec bounds a message's size (TB-6)". Trigger: agent line part 3. |
| TB-8 | fixed | `test_laws.py::test_a_falsy_held_store_is_still_handed_through_the_laws_view`. Plant `view = held and HeldFor(...)` in `physics.py::Physics.run_tick`: 1 red (watched). |
| TB-9, the `L_us` ceiling half | deferred, condition met | Same paragraph: "an agent intent's `L_us` gets a contract ceiling where a model first sets it (TB-9)". Trigger: agent line part 4. |
| N1 | fixed | `digest.py::check_digest` echoes `shown(match["scheme"])`; `test_refusals.py::test_a_refused_digest_echoes_its_scheme_bounded`. Plant raw scheme: 1 red (watched). The agents-surface closure still holds (`digest` now imports `checks`, which is on the surface; the grimp closure test and the contract test pass). See D2-T1 for a record this made false. |
| N2 | fixed | `test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size` now asserts `(code, None)` and a bounded message with 10**5000; `..._at_or_past_tick_2_53_is_refused[L-10**5000]`. Plants, each 1 red (watched): observed upper bound dropped; observed echoed raw; the ceiling message's `L_us` echoed raw. The third echo (`L_us < 1`) is still unheld: D2-T2. |
| N3 | fixed | `wire.py::read_bound_frame` counts before decoding; the over-long frame test's second case (768 good + 1 "not hex" -> `over_budget`). Plant: decode a `[:MAX_BINDINGS + 1]` slice first: 1 red (watched; `bad_shape`). |
| N4 | fixed (one residue deferred, D2-T3) | `_REPEATED` no longer names `strict_json` for the frame; the repeated-key test is written at part 3 in `checklists.md` ("a repeated key in a frame's or a binding table's document is refused by the codec that parses it, with its test (delta Trust N4)"). |
| N5 | fixed | `receipts.py::_member` echoes `shown(value)`; third case of `test_a_code_or_stage_given_as_its_logged_string_maps_as_its_member` (10**6 chars). Plant `{value!r}`: 1 red (watched). |

Every deferral the delta accepted on condition (TB-6, TB-9's half, N4's test) is now written at its trigger in
`docs/plans/checklists.md`. Conditions met.

## New findings in the fold-2 diff

### D2-T1 BLOCKER under the stop rule (false claim) `docs/design/decisions/sem_stimuli/O270-agent-line-part-1-s-scope-rulings.md`: "`digest`, which imports only `refusals`" is false in the tree

Fold 2 made `core/digest.py` import `simcore.core.checks` (for N1). O270, a live record, still says `AGENTS_SURFACE`
gains `digest`, "which imports only `refusals`". The generated `decisions/sem_stimuli.md` row repeats it. My delta
report flagged that this sentence would need updating with the N1 fix; the fold did not update it (the checklist's
surface line and `sem_stimuli.md`'s table row were updated, so the tree now disagrees with itself).

Failure scenario: a reader of O270 takes `digest` as a refusals-only leaf and judges a later import into it (or
reasons about the surface's closure) on that basis. The safety argument still holds today, because `checks` is itself
a surface member and the grimp closure test passes, so the impact is small; but under the owner's stop rule a false
claim blocks. It is the only blocking item, and the fix is one clause.

Fix (unverified; text only): amend the clause to "which imports only `checks` and `refusals`, both on the surface
(delta 1, Trust N1)", then regenerate the index with `scripts/records.py index`. I did not run `lint_ids` or the
records lint.

### D2-T2 NIT, deferred `src/simcore/core/stimuli/timing.py::apply_tick`: the `L_us < 1` echo has no guard

`apply_tick`'s three messages all use `shown`, but only two are now held. `test_an_agent_intent_with_l_us_below_one_is_refused`
uses 0 and -1 only. Plant `got {shown(latency)}` -> `got {latency}`: 87 passed (run). With the plant, `L_us = -10**5000`
raises an uncoded `ValueError` from building the message. The code is correct today and no test claims this echo, so
it is not a false claim or a broken gate. Fix (verified): add `-(10**5000)` to that test's parameters with
`ids=["0", "-1", "-10**5000"]` (an id is needed: pytest cannot repr the integer) and assert `len(str(caught.value)) < 200`.
Passed on the tree (88), and with the plant 1 red. Deferred by me. Trigger: agent line part 4, where TB-9's `L_us`
ceiling edits these messages.

### D2-T3 NIT, deferred `scripts/gate_rows_agents.py::_REPEATED`: the binding table's reason names part 3, but its logged path is parsed by `strict_json`

`read_binding_table` shares `_REPEATED`, which now says a repeated key is refused by "the codec that parses its
document (agent line part 3)". Once part 4 puts a table in the intent log's `join`, that document is parsed by
`simcore.protocol.strict_json.decode`, which already refuses repeated keys; only the worker's copy goes through part
3's codec. "Partial" stays honest and `read_binding_table` has no caller yet, so nothing ships wrong. Fix
(unverified): give the table its own reason naming both parsers. Deferred by me. Trigger: agent line part 4, when
`join` carries a table.

### Diff read, no finding

- `body/store.py`: `found()` refuses while narrowed; `narrow`'s `finally` resets `_narrowed`, so `Points.commit`
  (which now takes rows through `found()`) and `simulation.py:401` (taken before laws run) never hit the refusal.
- `test_stimuli_wire.py::_builds_a_bound_frame` and EX-6's privacy are the Executor reader's; not judged here.
- `test_tissue.py` and `test_warmth.py` changes take `found()` outside the narrowing, matching §4.1.

## The author's claims on this lens (`delta_fold.md`)

- Plants "each turned its test red, one failure each": for the eight on this lens (scheme raw, observed bound dropped,
  observed echo raw, `L_us` ceiling echo raw, strays raw, falsy held, decode-before-count, `_member` raw) I reran each:
  1 red each. Holds. The `found` and `BoundFrame` alias plants are the Executor reader's; not rerun.
- "both echoes are tried with 10**5000": holds for the observed tick and the ceiling's `L_us`; the third echo is D2-T2,
  which the table does not claim.
- "TB-6 and N4 (part 3)... TB-9's `L_us` ceiling (part 4)... each now written at its trigger": holds.
- The corrected counts (`BINDING_TABLE_VERSION = 2` 39 tests, `MAX_BINDINGS = 767` 2 red): not rerun; outside the
  narrow scope.

## Verdict

Every Trust finding from round 1 and delta 1 is fixed or deferred at its trigger. Each fix is held by a test that I
watched go red under its plant. One item blocks under the stop rule: D2-T1, O270's now-false "imports only
`refusals`", a one-clause amendment plus an index regeneration. D2-T2 and D2-T3 are NITs, deferred by me with
triggers. With D2-T1 folded, the Trust lens has nothing open.

Counts: fixed 7 (TB-5, TB-8, N1, N2, N3, N4, N5), deferred 2 (TB-6, TB-9's half; conditions met), open 0, rejected 0.
New: 1 blocking (D2-T1, false claim), 2 NIT deferred (D2-T2, D2-T3).
