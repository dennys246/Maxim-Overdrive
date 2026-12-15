# Executor and Trust boundary, delta 1: stage 1c step 3 (80e8e22..7929305)

Lens: Executor, plus Trust boundary. Delta round 1, on the fold diff `step3_fold1.diff`. Tree: an export of 7929305
(`rv3_d1_exec`), checked after the work by `cmp` of every tracked file under `spikes/specgen1c/` against
`git show 7929305:` (all identical; my temporary probe file deleted).

## Correction to the fold's claim, first

The fold table's preamble says the round 1 survivors are "all red, except the three geometry-grammar mutants and the
`DECLINED` one, whose code the fold removes", and that the three new survivors it found are closed. The grammar code is
not removed: it became the literal `grammar=True` at two call sites in `t2.run_geometry`, and both inversions survive
the whole suite. Two more mechanisms the fold names are unguarded too (the refusal "by flags", and the feedback order
the plan states). Five new survivors in all, two of them equivalent. Details in the mutation section; none is a
BLOCKER.

## What I ran

- Suite: `PYTHONDONTWRITEBYTECODE=1 <venv>/bin/python -m pytest -q -p no:cacheprovider spikes/specgen1c/tests
  --cov=spikes/specgen1c --cov-branch` from the export: **472 passed**. Every module of the package is at 100% branch
  coverage; the total reads 99.97% because of `tests/conftest.py` 9->12, as round 1's N4 said. Imports resolve to the
  export (`specgen1c/t2.py`, `specgen1b/loop.py` and `specgen/generate.py` all under `rv3_d1_exec/spikes`).
- `ruff check` and `ruff format --check` on `spikes/specgen1c`: clean. `python -m mypy` (the gate's config): no issues
  in 189 files.
- Mutation: `scratchpad/d1mut/mut.py` applies one mutant (one or more exact-string replacements, each asserted to occur
  once), runs `test_specgen1c_t2.py`, `test_specgen1c_texts.py` and `test_specgen1c_view.py` with `-x`, and restores
  the file; one mutant at a time, sequentially. Every survivor was rerun against the **whole** suite (472 tests).
- Probes: a temporary `tests/test_zz_d1probe.py` (deleted after) holding the three proposed tests below, rerun against
  the survivors; and a one-off parametrized probe to find a geometry reply that carries both a stage 1b step 5 fault and
  a `parts_count` (a leg 2 cm into the seat: `parts_overlap` then `parts_count`; a step 2 fault such as `plan_rest`
  stops before the list check, so it can't carry both).
- `wc -w` on the plan at both commits: 2,500 at 80e8e22, **2,499** at 7929305 (budget 2,500: holds).

## Mutation results

Round 1's 16 survivors, where their code still exists (12 rerun; `budget-count-any-role` and `geo-ends-no-declined`
have no code left; the five grammar and schema mutants are rerun in their inverted form below):

| Mutant | Result | Killed by |
|---|---|---|
| list-overflow | RED | `test_a_list_call_past_the_context_ends_the_list_call` |
| geo-overflow | RED | `test_a_geometry_call_past_the_context_ends_the_geometry_call` |
| fed-frozen-sentences | RED | `test_a_stage_1b_fault_is_fed_back_in_stage_1c_s_sentences_and_the_conversation_grows` |
| fed-no-1b | RED | same |
| geo-faults-no-1b | RED | `test_the_budget_count_counts_only_list_calls_budget_refusals` (and S1's test) |
| geo-no-append | RED | S1's test |
| scored-last | RED | `test_an_m1_pass_short_of_its_count_stays_scored_when_later_attempts_fail` |
| budget-count-any | RED | the budget count test |
| verdict-keys (drop `verdict`; drop `diagnostics`, two mutants) | RED, RED | `test_the_inserted_r1_runs_steps_1_to_5_and_a_pass_is_scored` |
| list `schema = None` (was list-schema-always) | RED | `test_a_list_that_never_passes...[unread]` |
| geometry `schema = None` (was geo-schema-always) | RED | the inserted-r1 test |
| geometry `insert(..., grammar=False)` (was geo-grammar-true) | **SURVIVES** (whole suite) | none |
| geometry `check_attempt(..., grammar=False)` (was geo-check-grammar-true) | **SURVIVES** (whole suite) | none |

The fold's new mechanisms:

| Mutant | Result |
|---|---|
| refusal without `hosted` / without `form != R1` / without `not h3` | RED, RED, RED (each flag test) |
| refusal moved after the list call | RED (`...refused_before_any_call[B0]`: bodies not empty) |
| refusal by name (`t.arm.name != "B3"`) | **SURVIVES** (whole suite) |
| warning seed: format `at seed 0`; call passes 0; call passes the attempt's list seed | RED ×3 |
| budget count over the first call only | RED |
| `scored` fixed at the first geometry call | RED |
| `_ends` without `TRUNCATED` | RED |
| `_ends` with `"declined"` put back | SURVIVES: equivalent (unreachable: every hosted arm is refused first) |
| count sentences dropped from `fed_back` | RED |
| `fed_back` with the count sentences **before** stage 1b's | **SURVIVES** (whole suite) |
| `fed_back` without `sorted(..., key=step)` | SURVIVES: equivalent (`loop.fed` already returns one fault, or step 5's faults in order) |
| list loop: conversation never grows | RED |

So the fold's own claims check out for every mechanism it tested; the survivors are in code the fold changed but
didn't test (the literals), a property the docstring asserts ("judged by its flags"), and an order the plan states.

## Findings

### SHOULD-FIX

**D1. `t2.fed_back`: the plan's order, stage 1b's faults then each `parts_count`, is unguarded.** Plan step 3:
"a pass also needing no `parts_count`, whose sentence is appended after stage 1b's in step order"; `t2`'s docstring
says the same. Swapping the two lists survives all 472 tests, because no test has one attempt with both kinds (round
1's S1 named this "stronger version" and left it unwritten; the fold didn't write it). Failure scenario: a refactor
builds the turn as `counts + ours`; every test stays green, and every T2 retry that carries a step 5 fault and a missing
part tells the model the count first, a silent change to what T2's model reads, which the plan fixed as a rule.
Fix (verified: passes on 7929305; turns `fed-order-swapped` red against the targeted modules and the probe):
```python
TALL = hbox([0, 0, 0], [4, 40, 32], 1)  # one leg, 2 cm into the seat: parts_overlap (step 5) and parts_count

def test_stage_1bs_faults_come_before_the_count_in_one_turn() -> None:
    model = Model(answer(parts_text(*STOOL)), answer(r1p(SEAT, TALL)), answer(r1p(SEAT, LEG_A, LEG_B)))
    sample = run(model)
    g = sample.calls[1]
    assert [f["code"] for f in g["faults"]] == ["parts_overlap", "parts_count"]
    assert g["fed_back"].index("parts_overlap:") < g["fed_back"].index("parts_count:")
    held_as_a_record(sample)
```
(It also pins the record's fault order, stage 1b's then the count's.)

### NIT

**D2. `t2.run_geometry`: `grammar=True` at `insert` and `check_attempt` is unguarded.** Either literal set to `False`
survives the whole suite. The fold's rationale (both calls decode under a grammar, so every reply is read as A3) is
sound and the record needs no flag; but the A3 reading is now a constant no test can see. Failure scenario: someone
re-adds an unconstrained option (the hosted lane the final test may need) and passes `False` through on the local
path; fenced or prose replies are then extracted leniently (A0) and pass on T2 while the record still implies a grammar.
Low stakes on llama.cpp, whose grammar can't emit a fence, hence NIT. Fix (verified: passes; turns both literal mutants
red):
```python
def test_a_fenced_geometry_reply_is_read_as_a3_and_refused() -> None:
    fenced = "Here:\n```json\n" + r1p(SEAT, LEG_A, LEG_B) + "\n```"
    sample = run(Model(answer(parts_text(*STOOL)), answer(fenced), answer(r1p(SEAT, LEG_A, LEG_B))))
    assert sample.calls[1]["klass"] == "parse_failure" and sample.scored == 2
```

**D3. `t2.run_sample`: the refusal "judged by its flags" is not held; a by-name check survives.** `if t.arm.name !=
"B3"` passes every test, because the each-flag test renames the arm to `X`, which a by-name rule also refuses. The
docstring and S5's fix say "by flags" (stage 1b's W16 rule: "derived from the flags so a new arm can't join by its
name"). Failure scenario: the check is "simplified" to B3's name; a later arm with B3's flags (another model, a B3
variant) is refused for its name. Loud, so NIT. Fix (verified: passes; turns `refuse-by-name` red): run one passing
sample on `dataclasses.replace(B3, name="B3-renamed")` and assert `scored == 1`.

**D4. `listcall.budget_warning` (round 1 N3, Arch NIT6): naming the seed does not name the sample.** Brief §7: "Each
prompt runs at seeds 0, 1 and 2", so in a 30-sample batch ten samples share `at seed 0`. The warning still can't be
tied to its sample without the record, which was N3's point. Fix (unverified): name the prompt as well (`run_sample`
has it), or have the runner prefix the sample key; either way a test pins it.

**D5. `stage1c_plan.md` step 3 "Files":** (a) a sentence starts in lower case: "in step order). both calls decode
under their schema's grammar"; (b) it still says the refusal "is counted per sample and per step in the record",
while the fold puts the per-step count with step 5's runner and neither count is a record field (the per-sample one is
derived by `budget_refusals`). The plan now says both things. Fix (unverified): "counted per sample from the record,
per step by the runner (step 5)".

**D6. Unlisted fold change: step 2's "Deferred here (prompt review S-3)" became "S-3 (done)".** True (O165d records
the merge and the spacing), and it is what keeps the plan at 2,499 words, but the fold table lists every other edit and
not this one, and step 2's exit test still says "and S-3 below", now pointing at a done note. Add a row.

**D7. `test_the_budget_count_counts_only_list_calls_budget_refusals`: the name describes the filter the fold removed.**
The test shows the count ignores other codes (a `parts_ref` and a `plan_rest` beside one `parts_budget`); it cannot show
"only list calls", since no other role can carry the code. Rename ("counts only budget refusals"). Related, with a
trigger: `budget_refusals`'s docstring says "only a list call has one"; step 4's "Deferred here" counts a revised
list's `parts_budget` "as the list call's", after which a round call has one. The roleless count is then what step 4
wants, but the docstring goes stale; trigger step 4.

No trust-boundary defect found in the fold. The refusal message echoes `t.arm.name`, which comes only from the arm
table or the caller's `Arm`, never from a model; the new warning echoes `seed`, an int the schedule already refused
outside 0 to 99 (`call_seed` runs before the first POST); list feedback names still come only from `read_parts`'s
pattern-checked list. Removing `constrained` and `DECLINED` breaks no caller: `grep` finds no other user of
`t2.Setting`, `run_list` or `budget_warning`, and `chat.py`'s own `constrained` is T1's and untouched. Every sample the
new tests build passes `records.check_sample`.

## Status of round 1's rows

| Id | Reviewer status | Reason |
|---|---|---|
| S1 | fixed | The S1 test is in the tree; fed-frozen-sentences, fed-no-1b, geo-faults-no-1b and geo-no-append all red; `scored == 2` asserted. The order rule left open is D1, a new finding. |
| S2 | fixed | Both overflow tests present; both overflow mutants red; the list test asserts `parts_read truncated`. |
| S3 | fixed | The test is in the tree; scored-last red (and `scored` fixed at 0 red elsewhere). |
| S4 | fixed | budget-count-any red; the role filter is gone and could not change the count today; plan step 5's "Deferred here" names the per-step count (O164). Wording leftovers are D5(b) and D7. |
| Arch SF3 | fixed | As S4. |
| S5 | fixed | Each flag condition red on its own, refusal before any call red, B0/B1/B2/C2 refused with nothing sent; `constrained` is gone and the brief §4 "under a grammar from its schema" supports it. The literals it left are unguarded (D2) and "by flags" is unguarded (D3), both NIT. |
| Arch SF1 | fixed | As S5's arms. |
| Arch SF2 | fixed (flag); deferred (hash) | No free grammar value remains to record. Hash: deferred, reason "the brief's pipeline names three text files", trigger step 5's runner; plan step 5's F1 now names `formats.yaml`. |
| Det SF-1 | fixed; deferred (hash) | As SF2. |
| N1 | fixed | `DECLINED` removed, docstring says why; putting it back is an equivalent mutant, as it should be. |
| N2 | fixed | `verdict` and `diagnostics` asserted; dropping either is red. |
| N3 | open | The warning names the seed, but seeds 0 to 2 are shared by every prompt (brief §7), so it still doesn't name the sample (D4). |
| Arch NIT6 | open | As N3. |
| N4 | rejected | Reproduced: 99.97% from `conftest.py` 9->12, not from this diff; every module at 100%. The hand-off must say "every module", not "100%". |
| Arch NIT4 | rejected | Checked: `loop.ends` returns on `loop.passes`, which T2's count overrules, so reusing it would end an attempt short of a count. |
| Arch NIT5 | rejected | `chat.py`'s `constrained` and docstring are T1's harness (plan step 2); T2 doesn't use it. Concur. |
| Arch NIT7 | fixed | `PACK_4` defined once, in `_support1c.py`; the three modules import it. |
| Det NIT1 | deferred | As SF2: trigger step 5's runner; plan F1 names it. |
| Det NIT2 | fixed | `formats.yaml`'s header and `parts._COPIES`'s comment say pack 5; no "pack 4" left in step 3's non-test code. |
| Det NIT3 | rejected | `seeds.RETRIES = load_instrument().retries`, one source. Concur. |
| Det NIT4 | deferred | `replay` refuses stage 1c records today; trigger as stated (any reuse of `compare` on stage 1c calls). |

New in this round: D1 (SHOULD-FIX), D2 to D7 (NIT). No BLOCKER.
