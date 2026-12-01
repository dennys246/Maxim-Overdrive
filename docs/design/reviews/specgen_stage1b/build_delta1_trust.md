# Stage 1b build, delta round 1: Trust boundary

Reviewed: the fold 04837f2..1de3889. Lens: Trust boundary: model output into `place` and the step 5 laws, and every
stage 1b file reader.

**Bottom line:** the TB1 crash is gone: no hostile reply crashed a check in about 12,000 tries. Two problems remain. The
new fuzz test reaches much less of the r1 path than the commit claims, and nothing would notice if its reach dropped
(TD1). A reader the fold added crashes the scorer on a wrongly typed header field (TD2).

## What ran

On copies of the round 1 scripts in `<scratchpad>/review/delta/trust/`, read-only against the worktree's package, with
`PYTHONDONTWRITEBYTECODE=1`, from the scratch directory. The worktree's `.hypothesis/` and `tests/__pycache__/` changed
during the round, from in-place pytest runs (other readers'), not this one's.

| Script | What it does | Round 1 | Now |
|---|---|---|---|
| `probe1.py` | 20 hand-made hostile replies, B0 and B1 | 6 crashes | 0 crashes: the 4,400-digit integer is `parse_failure`; ±10^400 and 10^305 are step 2 `out_of_range`, cause `domain`; deep nesting is `parse_failure` |
| `probe_d.py` (new) | 87 cases: huge ints in metre keys, nested lists in cm keys, mixed huge int and float, a 3-item `z_cm`, -10,000 and -10,001 cm, huge `part`/`rests_on`/`material`/`kind`, non-object replies | n/a | 0 crashes; the domain edge is exact: -10,001 gives `domain`, -10,000 reaches `place` as `outside_extent` |
| `fuzz2.py` | 8,000 near-valid replies, grammar on and off | 22 crashes | 0 crashes, 0 model names in any feedback message; step 5 ran on 1,061 B0 attempts and only 42 r1 (B2 29, B3 13); `plan_ref` ended 3,835 attempts, `plan_form` 1,469 |
| `fuzzrun.py` | 3,000 single-field mutations of a run file, through `read_run` and `outcome` | 286 crashes | 0 real crashes: 1,843 accepted, 1,151 refused (its 6 `KeyError 'x'` are the harness's prompt lookup; `runset.load` refuses that case properly) |
| `fuzzset.py` (new) | mutations through `runset.load`, the scorer's real path: 3,000 on any row, 2,000 on the header | n/a | 26 crashes (12 and 14), every one `spike_tree` (TD2); 2,903 accepted, 2,071 refused |
| `hdr.py` (new) | targeted header and key mismatches | n/a | 3 `spike_tree` crashes; a B2 run file relabelled `run.what` = `a3-rerun` or `c2` is accepted in context dev or test (TD3) |
| `labels_probe.py` | key, labels, items, test-prompt and freeze readers, plus 23 new cases | 9 crashes | key, labels, test prompts, freeze manifest: every case refused; items: 2 still crash, 2 accepted silently (TB6) |
| `pg.py` | `probe_grammar.check_reply` | 2 crashes | 0 crashes: a 5,000-digit integer, 200,000-deep nesting and bad JSON each a violation |

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| TB1 | fixed | `reply.read` catches the digit-limit `ValueError`; `reply._beyond` and `_domain_fault` refuse any whole value with abs > `limit_cm` (10,000 cm) before `protocol.convert`. `probe1.py`, `probe_d.py`, `fuzz2.py` (8,000): 0 crashes. Proven by deletion: with `_beyond` returning False the fuzz test went red 3 of 3 times; with the `ValueError` catch removed the fuzz test stayed green 3 of 3, but `test_an_integer_past_pythons_digit_limit_is_a_parse_failure_not_a_crash` went red. Both guarded. The boundary test is loose (TD4) |
| TB2 | fixed for crashes; reach is TD1 | `test_specgen1b_fuzz.py` holds "a verdict for any reply" and feedback carrying no model text; it catches the overflow class. Weak on the r1 path, no reach check, no B1, not derandomized: TD1 |
| TB3 | fixed | `_check_header`, `_sample_key` and `_check_attempt` type every field round 1 named; `fuzzrun.py` 0 crashes in 3,000. The remaining crash is in fold-new code (TD2) |
| TB4 | fixed | list id, `weight: "abc"`, `seed: "0"`, `seed: true`, `weight` 0.5, inf or true, a dict `label_set`, a bad `cut`: each a `FileRefused` (`labels_probe.py`) |
| TB5 | fixed | `pg.py` cases all violations; truncated replies counted apart |
| TB6 | open | Fixed: `kind`, an int `version`, `label_set` held to `^(test|k[0-9]{2})$` (the injection case refused), `main` catching `FileRefused`/`FileNotFoundError`. Open: `_prims_ok` checks each primitive's key set, not its values: a cylinder with `"r": "x"` beside another cylinder raises `TypeError` in `build` (`float + str`), which `main` doesn't catch (traceback); a box with `"min": "x"` builds a broken page silently; duplicate item ids accepted. Low risk: the scorer writes this file itself |
| TB7 | fixed | a list id and a non-list `expect` refused |
| TB8 | fixed | a second `prompts_test` line raises `FreezeRefused` |
| TB9 | fixed | `_reach_cm` checks `_whole(r)`; a test pins it |

## New findings

### SHOULD-FIX

**TD1. `tests/test_specgen1b_fuzz.py::test_every_reply_gets_a_verdict_and_every_fault_fed_back_has_its_sentence`: it
reaches far less of the r1 path than the commit implies, and nothing would catch a loss of reach.** The commit reports
reach measured on 4,000 examples ("step 5 on 612"); the test runs 600, and that total hides that almost all step 5 runs
are B0. At 600 (the committed strategy, three runs, counting every `check_attempt`): step 5 on r1 (B2/B3) 1, 0 and 4;
on B0 106, 87 and 66; in one run step 5 never ran on any r1 arm, so H2's path (step 5's faults on an r1 plan fed back,
carrying no model text) ran 0 to 4 times. At 4,000: step 5 ran 577 times, 14 of them r1 (0.35%). Most r1 examples stop
at `plan_ref`: random `rests_on` and `part` values (0 to 3) don't match the length of `parts` (1 to 4). Step 4's
`out_of_range` and `not_finite` never appear at 600; at 4,000 `not_finite` was missing; `place`'s `missing_field`,
`not_int`, `space_taken`, `unknown_material` never appear; "every step 4 code place returns" means the 7 it reached.
`ARM_OF` maps only B0, B2, B3; B1 never runs (the same as B2 inside `check_attempt`, a different branch in
`loop.ends`/`loop.fed`). No `derandomize=True`; the repo's precedent (`tests/test_extremes.py`, step 3b's Trust fold)
derandomizes and counts reach inside the test. Failure scenario: a change that makes every r1 reply stop at step 2 or 3
leaves this test green, and the r1 step 5 feedback path goes untested unnoticed. Fix (unverified): build `rests_on` and
`part` from `range(len(parts))` so near-valid r1 replies pass step 3; add B1; `derandomize=True`; count reach with
`event()` or a module counter and assert minimums (r1 step 5 at least N, each step 2 and 3 cause seen); restate the
reach in the docstring at the example count the test runs.

**TD2. `provenance.py::drift` (new in the fold): a non-mapping `spike_tree` in a run header crashes the scorer.**
`head.get("spike_tree", {}).get("stage1")` raises `AttributeError` when `spike_tree` is a string, list, number, bool or
null. `records._check_header` holds the key's presence (`exact_keys`), not its type; `scorer.main` catches only
`FileRefused` and the freeze errors, so a traceback, not a refusal: TB3's class in a reader the fold added. Measured: 26
of 5,000 mutations through `runset.load`, all the crashes. Fix (unverified): in `_check_header`, require `spike_tree` to
be a mapping with text `stage1` and `stage1b`; type `src_tree`, `lockfile` and `data_sha256` too, since `drift`
compares them; add a test.

### NIT

**TD3. `runset._context`, `records._check_header`: a header's `run.what` isn't checked against its arm or pack.** A B2
tuning file whose header is edited to `what: a3-rerun, split: dev` is accepted as the dev A3 rerun (verified, `hdr.py`);
its samples still go down the B-arm path (`key.pack` isn't `stage1-a3`). Edited to `what: c2, split: test`, it's accepted
into a test scoring. The fold's run-set context depends on `what`; `run.header` always writes a consistent one, so only
a hand edit or a bug gets here. Fix (unverified): refuse unless b-arms means the arm is in `B_ARMS`, a3-rerun means arm
A3 with pack `stage1-a3`, c2 means the arm is in `HOSTED`.

**TD4. `tests/test_specgen1b_checks.py::test_a_value_beyond_the_coordinate_domain_is_out_of_range_before_anything_converts_it`:
its "just past §2.1's 100 m domain" case is 10^6 + 1 cm, 10 km.** The limit is 10,000 cm (`coordinate_limit_um` 10^8 //
10,000). Mutating `Instrument.limit_cm` to `// 100` (a 10 km domain) leaves all 283 tests green (verified on a copy). The
overflow guard still holds under it; what changes is whether a value between 100 m and 10 km gets step 2's `domain`
sentence or step 4's `outside_extent`. Fix (verified reachable: `probe_d.py`, 10,001 gives `domain`, 10,000 doesn't):
test 10,001 and 10,000 cm.

### Checked, no finding

Model text still reaches no feedback (the `domain` and `plan_form` sentences are fixed text; `fuzz2.py` asserted the
model's names never appear over 8,000 replies). The page escapes `</` as `<\/` for an item's material and prompt text.
Steps 4 and 5 run only on what `place` validated (unchanged). A far negative minimum within the domain goes to `place`,
which refuses it `outside_extent` (correct). `outcomes.outcome` takes `stratum`, `family` and `seen` from the run file,
not the prompt pool, without cross-checking; a hand-edited file could retag seen and unseen; it predates the fold, noted,
not raised.

Counts: 0 BLOCKER, 2 SHOULD-FIX (TD1, TD2), 2 NIT (TD3, TD4). TB6 stays open; the other eight round 1 findings fixed.

Scripts: `<scratchpad>/review/delta/trust/` (`probe1.py`, `probe_d.py`, `fuzz2.py`, `fuzzrun.py`, `fuzzset.py`, `hdr.py`,
`labels_probe.py`, `lp2.py`, `pg.py`, `reach_committed.py`; mutation copies in `mut/`).
