# O106 review, round 1 fold: the author's account

Four readers (`o106_round1_*.md`) read origin/main..ce58286, the first build of O106 (rule 1 reads delivery; the dev A3
rerun is replayed against stage 1). **Every status is the author's proposal** (O25). The owner ruled three points while
it was folded (2026-11-30): cost becomes model calls per delivered object with an upper bound of 10, replacing the C1-
candidate rate of at least 0.2 (Architecture B1: the "five calls" gloss of 0.2 was wrong; at stage 1's retry rates it
meant about 8 calls on R and 14 on S); precision takes the exact Clopper-Pearson bound (Executor SF1); and the bars stay
P_q = 0.8 and C_max = 10.

## How fixes were checked

Each code fold has a test. Every guard was proven by deletion on the mini, with caches removed and bytecode writing off:
20 mutations, 19 red, plus one equivalent (an arm with no cost bound has no precision bound either, so it fails rule 1
on precision whatever the cost check reads). The package's 383 tests pass on the mini. The exact bound matches scipy's
`beta.ppf` to six decimals in the tests.

| Id | Kind | Fold | Proposed |
|---|---|---|---|
| Arch B1 | BLOCKER | Cost is calls per delivered object (every attempt over the C1 candidates), bootstrap upper bound ≤ `C_max` = 10 (owner); the wrong gloss is gone from O106, `instrument.yaml` and the scorer | fixed (owner ruling) |
| Trust 1 | BLOCKER | `runset` refuses a run whose model isn't one of the engine's (`arms.yaml`), before anything keys by it; tested with `r`, `../runs/R` and `Q` | fixed |
| Exec SF1 | SHOULD-FIX | `stats.precision`: the exact Clopper-Pearson lower bound (owner); tested against scipy | fixed (owner ruling) |
| Arch S1, Wire W1 | SHOULD-FIX | O106 `amends: [O56]`; plan §1 says rule 1 reads delivery at O106's bars | fixed |
| Arch S2 | SHOULD-FIX | Brief §8 defines precision and cost; `instrument.yaml` holds the bars; plan §6, O106, the docstrings and the README cite them | fixed |
| Arch S3, Trust 5, Exec SF3a | SHOULD-FIX | `drift.compare` reads the scorer's own outcomes and the attempts `runset.load` validated (`Context.a3_dev_attempts`); stage 1's side is read through `outcomes.a3_verdict`, the one reading of an A3 verdict; it compares class and refusal code, as the docs now say | fixed |
| Trust 2 | SHOULD-FIX | `runset` refuses two files of one run (model, arm, split, iteration) | fixed |
| Trust 3 | SHOULD-FIX | The two-hash-seed test's run set holds a dev A3 rerun, so `--check`'s digest covers `drift_vs_stage1` | fixed |
| Wire W2, Exec N4 | SHOULD-FIX | `measure_rule1.py` (unfrozen tool) and `evidence/rule1_stage1.json` give O106's stage 1 numbers, each denominator named | fixed |
| Exec SF2 | SHOULD-FIX | Test: a final-test A3 rerun is never replayed | fixed |
| Exec SF3b | SHOULD-FIX | The overflow reading is `outcomes.a3_verdict`'s, shared; its test covers both sides | fixed |
| Arch N1, Wire W4 | NIT | Class and refusal code, in code and docs; a test (stage 1's f06, refused both ways with different codes) | fixed |
| Arch N2 | NIT | O106 and plan §4: the replay is reported and decides nothing | fixed |
| Arch N3 | NIT | The README separates the tree check (`provenance.drift`) from the replay (`drift.py`) | fixed |
| Arch N4 | NIT | No dev A3 rerun gives `{"models": {}, "why": ...}` | fixed |
| Arch N5 | NIT | A test reads R's committed file through its pin (all 150 prompts), as one already did S's | fixed |
| Arch N6, Wire W7 | NIT | O106 names brief §5, §7 and §8 and plan §1, §4, §6 and §7; plan §7 lists the pins | fixed |
| Trust 4 | NIT | Pins held as `str` with `fullmatch`; tested with an integer pin | fixed |
| Wire W3 | NIT | Precision reports `yes` and `candidates`, not `prompts` | fixed |
| Wire W5 | NIT | Stage 1's reference is read at the instrument's sample seed | fixed |
| Wire W6, Exec N5 | NIT | A prompt stage 1 lacks is refused, not a `KeyError` | fixed |
| Wire W8 | NIT | README line 13 names `P_q`, `C_max` and the pins | fixed |
| Exec N1 | NIT | `rule1_arm` refuses an unlabelled candidate instead of dropping it | fixed |
| Exec N2 | NIT | Test: an arm that delivers nothing is no candidate | fixed |
| Exec N3 | NIT | `stats.py`'s docstring: four arms, each two bounds | fixed |

## Delta round 1

The delta reader (`o106_delta1_executor_trust_architecture.md`) set 29 of round 1's 30 findings to fixed and W2 open:
the committed evidence was generated before the cost bound became an order statistic, so it didn't reproduce. Its
findings, as the author folded them:

| Id | Kind | Fold | Proposed |
|---|---|---|---|
| SF-1 (W2) | SHOULD-FIX | `evidence/rule1_stage1.json` regenerated at the head; it now matches the reader's own rerun (R 6.1117647, S 15.6484018); O106's rounded figures are unchanged. No test reruns the tool (1 to 2 min a run); a regeneration is part of any change to `stats` | fixed |
| SF-2 | SHOULD-FIX | Test: an arm right on all it shows whose cost rate is within `C_max` but whose upper bound isn't (178 prompts, 45 delivering, 2.2 calls a sample) is no candidate | fixed |
| NIT 1 | NIT | `stats._tail_at_least` sums its terms in log space; tested at 550 of 1,100 | fixed |
| NIT 2 | NIT | A pin ending in a newline is refused; tested | fixed |
| NIT 3 | NIT | An unbounded cost bound is reported as `hi: None, unbounded: true`, never JSON's `Infinity` | fixed |
| NIT 4 | NIT | O106 names the brief's title, §1 and §7 cuts; §1 again says the tags came after all labels | fixed |
| NIT 5 | NIT | The model gate admits the engine's models; C2's hosted model id is added to what the gate admits when C2's client is built. Trigger: C2's setup (plan §9); its run refuses today | deferred |
