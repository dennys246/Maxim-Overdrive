**O106 delta round 1: Executor, Trust boundary and Architecture lenses on `git diff ce58286 bf7fa97` (head bf7fa97)**

**One correction first.** The fold account says `evidence/rule1_stage1.json` is the output of `measure_rule1.py`. That isn't true at bf7fa97. I reran the tool on a scratch copy and the two cost upper bounds came out different. The committed values match the earlier linear-interpolated percentile, from before `method="higher"` was added (new SF-1 below).

**What ran**
- **Scratch copy.** `git archive bf7fa97`, committed as its own repo under `<scratchpad>/review/o106delta1/`. The worktree was never touched, and both trees were clean (`git status --porcelain`) at the end.
- **Whole package.** `spikes/specgen1b/tests` ran once on the scratch copy with the worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider -p no:hypothesispytest`: **383 passed in 75.7 s**. No regression.
- **Mutations.** 25, each a single exact replace, run against the targeted scorer and runs tests and then restored. Script: `<scratchpad>/review/mutate_o106d1.py`.
- **Exact bound against scipy.** `exact_lower(11,43)` gives 0.1112148 and `beta.ppf(0.00625, 11, 33)` gives 0.1112148. For (6,32): 0.0532766 both ways.
- **Word counts** (`wc -w`). Brief 2,495, within 2,500 (ce58286 had 2,494). Plan 2,257.

## Status table (read from the tree)

| Id | Status | Evidence |
|---|---|---|
| Arch B1 | fixed | Cost is Σ attempts / Σ C1 candidates (`scorer._calls_and_deliveries`). Its upper bound must not pass `C_max` = 10 (owner). The "five calls" gloss and every `r_min` are gone (grep). M6 and M8 red. The upper bound itself isn't guarded (SF-2). |
| Trust 1 | fixed | `runset._one_file_per_cell` refuses a model outside `arms.yaml`'s engine models before anything keys by it. The test covers `r`, `../runs/R` and `Q`. M11 red. |
| Exec SF1 | fixed | `stats.exact_lower` / `stats.precision` give the Clopper-Pearson bound, matching scipy. M1 and M2 red. |
| Arch S1, Wire W1 | fixed | O106 has `amends: [O56]`, the index shows "amended by O106", and plan §1 cites O106. |
| Arch S2 | fixed | Brief §8 defines precision and cost, `instrument.yaml` holds the numbers, and plan §6, the README and the docstrings cite them. O106 restates both, which is the ruling's record. |
| Arch S3, Trust 5, Exec SF3a | fixed | `drift.compare` reads `Outcome.klass/code` and `ctx.a3_dev_attempts`. Stage 1's side goes through the shared `outcomes.a3_verdict`. M15, M22 and M23 red. |
| Trust 2 | fixed | A second file of one (model, arm, split, iteration) is refused. M12 red. |
| Trust 3 | fixed | The two-hash-seed `--check` run set now includes a dev A3 replay, and the test asserts its result (5, 4, 1). |
| Wire W2, Exec N4 | **open** | The tool and the evidence exist, but the evidence doesn't reproduce (SF-1). The denominators are named in O106 and the numbers there still round correctly. |
| Exec SF2 | fixed | A test-split A3 rerun is never replayed. M13 red. |
| Exec SF3b | fixed | The overflow reading is shared in `a3_verdict`. M22 red. |
| Arch N1, Wire W4 | fixed | Class and refusal code, in code and docs. The f06 test covers it. M15 red. |
| Arch N2 | fixed | "Reported and decides nothing" is in O106, plan §4, the README and the drift docstring. |
| Arch N3 | fixed | The README separates `provenance.drift` from the replay. |
| Arch N4 | fixed | Returns `{"models": {}, "why": …}`, and a test holds it. |
| Arch N5 | fixed | A test reads R's committed file through its pin. |
| Arch N6, Wire W7 | fixed | O106 names brief §5, §7 and §8 and plan §1, §4, §6 and §7. Plan §7 lists the pins. Further unnamed brief edits: NIT-4. |
| Trust 4 | fixed (code) | `type(h) is str and fullmatch`. The integer half is guarded (M20 red). The trailing-newline half isn't (M21 survived): NIT-2. |
| Wire W3 | fixed | Precision reports `yes` and `candidates`. |
| Wire W5 | fixed | The seed comes from `inst.seeds["sample"]`. M17 red. |
| Wire W6, Exec N5 | fixed | A prompt stage 1 lacks gives `FileRefused`. M16 red. |
| Wire W8 | fixed | README line 13. |
| Exec N1 | fixed | `rule1_arm` refuses unlabelled candidates. M7 red. |
| Exec N2 | fixed | Test: an arm that delivers nothing gives (None, None, False). M5 red. |
| Exec N3 | fixed | `stats.py` docstring: four arms, each two bounds. |

## New findings

### SHOULD-FIX 1: the committed evidence isn't what the committed tool produces
`spikes/specgen1b/evidence/rule1_stage1.json` against `spikes/specgen1b/measure_rule1.py::measure` (via `stats.calls_per`)

- **What I got.** `python -m specgen1b.measure_rule1` on bf7fa97 gives cost `hi` R = 6.1117647058823525 and S = 15.648401826484019. The committed file has 6.110215067656457 and 15.647738718775182.
- **Why.** With `method="higher"` removed I reproduced the committed file byte for byte. It was generated before the order-statistic change and never regenerated.
- **Failure scenario.** O106 and the fold account cite this file as the derivation of the ruling's numbers. Anyone checking it gets a different file. It's the same class of defect W2 was opened for: a number without a reproducible source.
- **Guard.** No test ties the tool to its output. Each run takes about 1 to 2 min.
- **What doesn't change.** The prose in O106 rounds the same (6.1, 15.6). Precision, counts and calls all match.
- **Fix (verified by my rerun).** Regenerate the file at the head. Optionally, add a test that reruns `measure` and compares it with the file.

### SHOULD-FIX 2: nothing tests that the cost bar reads the upper bound rather than the point rate
`spikes/specgen1b/scorer.py::rule1_arm`, `cost["hi"] <= rule["C_max"]`

- **Mutation M10 survived.** Replacing `hi` with `rate` (and the `None` check with it) leaves all 26 targeted tests green.
- **Why no test catches it.** In the test, the only arm whose cost bound passes `C_max` while its rate doesn't (B1 "rare", rate exactly 10.0) already fails on precision: 6 of 6 gives an exact lower bound of 0.43. So it can't tell the two readings apart.
- **Failure scenario (computed with the scratch copy's `stats`).** 178 prompts, 45 delivering, all yes, 2.2 calls per sample:
  - precision `lo` = 0.893, which passes;
  - cost rate = 8.70, which is ≤ 10;
  - cost `hi` = 12.63, which is > 10.
  - The shipped code rejects this arm. The mutant makes it the caller candidate. The guard asked for by "prove a guard by deleting what it guards" is missing on the bar that Arch B1 was opened over.
- **Fix (unverified as a test; the numbers above are verified).** Add an arm like this one to `test_rule_1_needs_both_precision_on_delivery_and_an_affordable_cost`.

### NIT 1: `exact_lower` overflows past about 1,030 candidates, and its stated limit isn't enforced
`spikes/specgen1b/stats.py::_tail_at_least` / `exact_lower`

- `exact_lower(550, 1100, 0.9875)` raises `OverflowError: int too large to convert to float`. n = 1000 works.
- The docstring says "n here is at most the test set's 178". That holds on the shipped path (one sample per prompt and arm, plan §2), but nothing checks it. A reuse such as measure_rule1 over all 8 seeds would crash with a traceback rather than a refusal.

### NIT 2: the trailing-newline half of Trust 4 is fixed but not guarded
`spikes/specgen1b/instrument.py::read_instrument`

`fullmatch` → `match` (M21) survives. No parametrized case gives a pin that ends in `\n`.

### NIT 3: an infinite cost bound reaches the decision JSON as `Infinity`
`spikes/specgen1b/scorer.py::main` (`json.dumps`, default `allow_nan`)

- With k delivering prompts out of 178, P(a resample delivers nothing) ≈ e^-k. That passes the 0.625% tail for k ≤ 5, so `hi` = inf.
- The written result then contains `Infinity`, which isn't JSON; strict readers refuse it. The `stats` test covers inf, but no CLI test does.
- It's deterministic and doesn't change the decision.

### NIT 4: brief edits that O106 doesn't name
`docs/design/research/specgen_spike/stage1b_brief.md` (title and §1)

- The title changes "round 1 and delta 1 folded, rounds closed" to "reviewed".
- §1 drops "landing with `phase6/specgen-labels`".
- §1 changes "after all 218 labels were in" to "after labelling". This loses the fact that the post-hoc tagging came after every label, which is what makes it post hoc.
- These are word-budget cuts with no ruling named.

### NIT 5: latent, the model gate will refuse C2 once C2 is wired
`spikes/specgen1b/runset.py::_one_file_per_cell`

- The gate admits only `arms.yaml`'s engine models (R, S). A C2 run's `model.id`, once `run.py c2` is set up (plan §9; it refuses today), would be refused unless C2 records R or S.
- **Trigger:** C2's setup.

## Equivalent survivors (not findings)
- **M14:** dropping the replay's `what == "a3-rerun"` filter. Only A3 reruns have split `dev`.
- **M25:** `precision_value`'s `o.key not in lab` branch. It's unreachable now that `rule1_arm` refuses unlabelled candidates first.

## Docs against code
- Brief §8 defines rule 1 once: precision by an exact lower bound ≥ `P_q`, cost (model calls per C1 candidate) by an upper bound ≤ `C_max`. The code agrees: `>=` and `<=`, both at 98.75%.
- Plan §6 cites the brief and names Clopper-Pearson. It doesn't say the cost bound is an order statistic (`method="higher"`); that is a mechanism detail I'm not counting as a finding.
- The bars live once, in `instrument.yaml`.
- O106 and the README match the code, apart from the evidence file (SF-1).

## Tally
- **Mutations:** 25 run, 21 red, 4 survived. Two survivors are real gaps (M10 → SF-2, M21 → NIT-2) and two are equivalent (M14, M25).
- **Round 1 statuses:** 30 findings in 25 rows. 29 fixed, 1 open (W2 and Exec N4, one row). None deferred or rejected.
- **New findings:** 0 BLOCKER, 2 SHOULD-FIX, 5 NIT.
