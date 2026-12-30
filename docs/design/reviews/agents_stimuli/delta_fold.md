# Agent line part 1, delta round 1: the author's folds

The delta round read `5f57d17a`, the round-1 fold, through the same six lenses (the `delta_*.md` reports here). Each
reviewer set the statuses of its own round-1 findings there. The delta found 1 BLOCKER, 3 SHOULD-FIX and 8 NIT. The
BLOCKER was graded SHOULD-FIX by Trust and NIT by Executor; under the testing rule a test that cannot fail is a BLOCKER,
and the author graded it too low when reporting (coordinator, 2026-12-29). Round-1 findings that the delta found open
are folded here too.

The owner ruled on this fold ("agreed on all four", 2026-12-29): one more fold, a narrow check by the Executor and
Trust readers, and then 3b's stop rule. After it, a round blocks only on a false claim, a broken gate or a defect in
shipped behaviour; anything else is deferred by its reviewer. **The statuses are the reviewers' to set (O25)**; the
column below is the author's claim, to be checked in the tree.

| Finding | The author's action | Where |
|---|---|---|
| Trust N2, Executor D-EX-1 (BLOCKER) | the observed tick's refusal is told from the applied tick's by its field (none, against `L_us`), and both echoes are tried with 10**5000 | `test_stimuli_rows.py::test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size`, `::test_an_agent_intent_that_would_apply_at_or_past_tick_2_53_is_refused` |
| Trust N1 (SHOULD-FIX) | the digest pattern bounds a scheme's parts (16, 16 and 6 characters), so a scheme echoed by name is short and a longer one is `bad_shape`, unechoed; the fold had routed the frame through `check_digest` and lost wire's own bound. Echoing through `shown`, the narrow check's version, quoted the scheme and broke a committed spec-gen 1c test that matches the message, found by the pre-slot run; the pattern keeps every message as it was | `digest.py::_DIGEST`; `test_refusals.py::test_a_refused_digest_echoes_its_scheme_bounded` |
| Wire N-WI-1 (SHOULD-FIX) | deferred to agent line part 4 on the reviewer's condition: O268 now says the `join` line's budget bounds a table too and that part 4 refuses an over-long one on §3.2's logged path | `O268`; `checklists.md`, the agent line's part 1 state |
| Executor EX-6 (open) | `PointsDraft`'s rows are private (`_rows`); `found` refuses while the store is narrowed; the store's commit takes the rows through `found` | `body/store.py::PointsDraft`; `test_laws.py::test_a_narrowed_store_hands_no_law_its_rows_whole` |
| Trust TB-5 (open) | a test sends 256 stray sites and holds the echo bounded | `test_stimuli_rows.py::test_a_binding_naming_many_stray_sites_is_refused_with_a_bounded_echo` |
| Trust TB-8 (open) | a test hands a falsy held store and holds that the law still reads it through its view | `test_laws.py::test_a_falsy_held_store_is_still_handed_through_the_laws_view` |
| Trust N3 (NIT) | `read_bound_frame` counts the values before decoding any | `wire.py::read_bound_frame`; the over-long frame test's second case |
| Trust N5 (NIT) | `_member` echoes a value it can't map through `shown` | `receipts.py::_member`; the logged-string test's third case |
| Executor D-EX-2 (NIT) | the scan refuses an alias of `BoundFrame`, a `replace` by any name in a module that imports it, and covers `scripts/` | `test_stimuli_wire.py::_builds_a_bound_frame` |
| Trust N4 (NIT) | the gate rows' reason names the codec that parses a document, part 3, not `strict_json`; the repeated-key test is part 3's | `scripts/gate_rows_agents.py::_REPEATED`; `checklists.md` |
| Bio-faithful D-BF-1 (NIT) | `closes_at` compares within the dataset's ramp and detection time | the quantum gap |
| Architecture NEW-1, NEW-2 (NIT) | deferred by the author (the reviewer left both to the author): 2**53 named once in `checks` when part 4 next touches a tick bound; `_deep_frozen` beside `readonly.frozen` at that module's next change | `checklists.md` |

Deferrals the delta accepted on a condition, each now written at its trigger (`checklists.md`): TB-6 and N4 (part 3,
the codec), EX-5 (part 4, whose start the reviewer named in place of part 8), TB-9's `L_us` ceiling (part 4), ARCH-6
(the tissue row's bullet) and BF-3 (warmth's evaporative cap, O288).

The fold commit's message corrects the round-1 fold's: `BINDING_TABLE_VERSION = 2` reddens 39 tests split 31/7/1 at
`5f57d17a`, not 32/6/1; `MAX_BINDINGS = 767` reddens 2 (the second is `schemas.txt`'s), not 1; and "a valid table" of
257 bindings is valid as a type, never run through `validate_bindings`.

Each code fold's plant, run with `PYTHONDONTWRITEBYTECODE=1` and restored: the scheme echoed raw, the observed bound
dropped, the observed tick and `L_us` echoed raw, the strays echoed raw, `found` open while narrowed, the view built on
the held store's truth, decoding before counting, `_member` echoing raw, and a `BoundFrame` alias, an aliased
`replace` and a plain `replace` planted in `adapters/agents/streams.py`: each turned its test red, one failure each.
The aliased `replace` first stayed green, and the scan was widened until it went red.

## The narrow check, and what followed it

The Executor and Trust readers checked this fold, staged on `5f57d17a` (`delta2_executor.md`, `delta2_trust.md`), and
set their statuses there. Executor: 3 fixed, 1 deferred. Trust: 7 fixed, 2 deferred, with each condition met at its
trigger. The check found one blocking finding, folded after it. The statuses in this section are the author's, marked
as such; the rounds stop here under 3b's rule.

| Finding | The author's action | Where |
|---|---|---|
| Trust D2-T1 (a false claim) | O270 said `digest` imports only `refusals`, false once the N1 fix imported `checks`. The pre-slot run then moved N1's fix into the pattern (row above), so `digest` imports only `refusals` again and O270 stands as it was, true | `digest.py`; `O270` unchanged |
| Trust D2-T2 (NIT, deferred by its reviewer to part 4) | folded instead, since the reviewer's fix was verified: the `L_us < 1` echo is tried with -(10**5000). Plant: the echo made raw (1 red) | `test_stimuli_rows.py::test_an_agent_intent_with_l_us_below_one_is_refused` |
| Executor D2-EX-1 (NIT, deferred by its reviewer) | the scan's docstring now claims only the names an import gives; the runtime check stays the reviewer's deferral | `test_stimuli_wire.py::_builds_a_bound_frame` |
| Executor D2-EX-2 (NIT) | the tissue row's bullet has its full stop again | `checklists.md` |
| Trust D2-T3 (NIT) | deferred by its reviewer to part 4, where `join` carries a table and `strict_json` parses it | `delta2_trust.md` |

The N1 row's change after the narrow check was rechecked by the Trust reader before signing, at the owner's condition
(`delta2_trust_addendum.md`): N1 fixed, D2-T1 fixed, its statuses there superseding `delta2_trust.md`'s N1 row. The
owner's other condition: every test module that imports `simcore.core.digest` or tests its scheme strings, 18 outside
the sealed set, run serially (5,162 passed, 7 skipped, 2 xfailed, none failed), and `spikes/specgen1b/tests` by path
(449 passed, 2 skipped, 1 failed: the spike refusing an uncommitted `src`, an artifact of the staged tree).
