## Wire integrity review: O106 (`origin/main..ce58286`, phase6/specgen1b-rule1-drift)

**What I ran:** I read the full diff and traced each changed value to its readers in `scorer.py`, `drift.py`, `instrument.py`, `labelsets.py`, `runset.py`, `records.py`, `runcell.py`, `outcomes.py`, stage 1's `protocol.py`, `generate.py` and `score.py`, the stage 1 run files, and the docs. I ran `shasum -a 256` on both pinned stage 1 files and parsed `S-A3-dev.jsonl` directly. Targeted tests: `pytest -p no:cacheprovider -p no:hypothesispytest spikes/specgen1b/tests/test_specgen1b_scorer.py -k "rule or a3_rerun or stage_1 or cli_draws or pinned"` gave **18 passed, 64 deselected (427 s)**. `git status` was clean afterwards. I did not recompute O106's measured numbers.

### Findings

**SHOULD-FIX W1: `docs/design/research/specgen_spike/stage1b_plan.md` §1 (line 13) still states the old rule 1.**
- It says "Stage 1's P = 0.8 stands (O56), and the brief reads it on C1." The diff changes §4 and §6 of the plan, but not §1.
- After O106, 0.8 is a bound on precision (yes among C1 candidates), alongside a new cost bar `r_min` = 0.2. It is no longer a bound on the C1 rate over every sample.
- Failure scenario: someone writing the pre-registration or the final report from the plan's opening rulings applies 0.8 to the C1 rate over all samples. That is the old rule, and it can give a different verdict from `scorer.rule1_arm`. The plan now contradicts itself between §1 and §6.
- `spikes/specgen1b/README.md` line 13 is stale in the same way (see W8).
- Fix (unverified): reword §1 to cite O106.

**SHOULD-FIX W2: `docs/design/decisions/npcs_and_sem/O106-*.md`: its measured numbers have no source in the tree.**
- The record justifies the bars with "cost 0.33 for R and 0.24 for S, precision 0.26 for R (n = 43) and 0.19 for S (n = 32)".
- Nothing in the diff or the tree produces these numbers: no script, no `evidence/` file, no scores JSON. I grepped `spikes/specgen1b/` and `docs/design/research/specgen_spike/`.
- They don't hold together as written:
  - 43 / 0.33 ≈ 130 and 32 / 0.24 ≈ 133 samples. Neither matches stage 1's labelled paired set (30 prompts × 4 seeds = 120) or the full dev run (150 prompts × 8 seeds = 1,200).
  - So cost and precision appear to be measured over different populations, and the record doesn't say which.
- Failure scenario: a reviewer or the owner can't check the premise "the gap is the quality of what passes, not the cost" that the bars rest on.
- Fix (unverified): commit the script or its output and name each number's denominator.

**NIT W3: `scorer.py::rule1_arm` (precision): its interval and its `prompts` field don't match what plan §6 says.**
- Plan §6 says intervals are "a plain bootstrap over the 178 prompts".
- `_per_prompt` drops every sample whose value is None. So precision is bootstrapped only over prompts that have a C1 candidate, and `precision["prompts"]` counts those prompts, not the test set. The test asserts `== 40` for a 60-prompt arm.
- At m = 1 this is close in width to the unconditional ratio bootstrap. But a reader of the decision JSON who takes `prompts` as the test-set size will misread it.
- Fix (unverified): one sentence in plan §6 or the README stating that precision's interval resamples the candidate prompts.

**NIT W4: `drift.py::_m1_class` compares at a finer grain than the docs say.**
- It compares `(verdict.klass, verdict.code)`. O106, the plan §4 and the README all say "the same M1 class".
- Stage 1's own M1 breakdown (`score.py:220`) uses `refused:code:field`.
- That makes three granularities for one value. Two refusals with different codes count as `class_differs` although the docs promise only a class comparison.
- Fix (unverified): make the docs say "class and refusal code", or compare `klass` only.

**NIT W5: `drift.py::stage1_replies` and `drift.py::compare`: the seed has two writers.**
- The stage 1 reference is filtered with the literal `r.get("seed") == 0`.
- The rerun samples at `inst.seeds["sample"]`, and `runset._check_prompts` enforces that.
- `compare` never reads `rec["key"]["seed"]`.
- Both are 0 today. If `seeds.sample` ever changes, drift would compare a seed-k rerun against seed-0 replies and report the difference as engine drift.

**NIT W6: `drift.py::compare`: `reference[pid]` raises a bare KeyError for a prompt stage 1 lacks.**
- On the shipped path this can't happen: `score()` calls `runset.load` first, which holds a dev A3 rerun to exactly the dev pool's ids. I checked that the pinned S file has 150 distinct seed-0 prompts.
- So this is reachable only by calling `compare` directly. Its docstring doesn't state the precondition.

**NIT W7: `stage1b_brief.md` §7 ("An iteration…") changed in this diff, but O106 doesn't name it.**
- The diff drops "(the whole pool at 4 seeds is about 11 h per arm on R)" and points to plan §4 instead.
- O106 says it changes the brief's §5 and §8 only. The §7 edit has no ruling attached.

**NIT W8: `spikes/specgen1b/README.md` line 13 is stale.**
- It still describes the instrument as holding "the rule's arms, pairs and P". The key `P` no longer exists; it is now `P_q`, `r_min` and `stage1_a3_runs`.

### Checks that held
- **Hashes:** `R-A3-dev.jsonl` gives `a73f53b8…ccd6a` and `S-A3-dev.jsonl` gives `5bf312fe…bddb5`, matching `instrument.yaml`. No `.gitattributes` rule touches `spikes/`, so the bytes stay stable on LF clones.
- **Old `rule1` shape:** nothing outside `scorer.py` reads `rule1[a]["lo"]`, `rule1[a]["rate"]` or `rule["P"]`. I searched `spikes/`, `scripts/`, `tests/` and `docs/`. The hits are `spikes/specgen/score.py` (stage 1's own decision), historical scores JSON and review reports. `scripts/records.py:108` "decision" is an unrelated record field. The tests were updated to `["precision"]`.
- **Precision labels:** `labelsets.test_items` draws `"c1"` items by `o.c1_candidate`, and `precision_value` uses the same predicate. Fault-sample items have `step5_faults > 0`, so they are never C1 candidates and stay out of precision. The new test labels them "no" and shows they are excluded (`prompts == 40`). `require_labels` ensures every C1 candidate is labelled before `decision`, so precision's unlabelled→None branch can't drop a candidate on the shipped path. Label values are `yes/partly/no`; `partly` counts as not-yes, consistent with `c1_value`.
- **Drift inputs:**
  - The rerun's attempts come from stage 1's own `generate.run_sample` (`runcell.a3_sampler`).
  - `records._check_attempt` requires `raw`, `finish` and `context_overflow` with their types.
  - The stage 1 records carry the same keys, plus `seed` per record and per attempt. In the S file all 3,344 attempts are `('stop', False)`.
  - Both sides go through `protocol.classify(..., "A3", arms_yaml)`, matching stage 1's `score.py`, since `A3_RERUN == "A3"`. Overflow maps to `"length"` on both sides.
  - Retry seeds match: stage 1 uses `100*attempt + seed`, and the rerun uses the same function.
  - Weights and engine flags come from the same `arms.yaml`, held by `protocol.check_frozen`.

### Wire table

| Value | Writer | Readers | Held? |
|---|---|---|---|
| `rule.P_q` | `instrument.yaml` | `read_instrument` (float in (0,1)), `scorer.rule1_arm`, tests | yes |
| `rule.r_min` | `instrument.yaml` | `read_instrument`, `scorer.rule1_arm`, tests | yes |
| `rule.P` (removed) | none | stale mentions only: plan §1, README:13 | no (W1, W8) |
| `stage1_a3_runs.{R,S}` | `instrument.yaml` | `read_instrument` (exactly R and S, hex64), `drift.stage1_replies` (checks the hash), `compare` (echoes it) | yes; hashes match the tree |
| `decision.rule1[a]` = `{precision, cost, candidate}` | `scorer.rule1_arm` | `decision.candidates`, tests; no other reader | yes |
| `precision["prompts"]` | `stats.rate` via `_per_prompt` | report readers | meaning differs from plan §6 (W3) |
| precision labels | `labelsets.test_items` "c1" items | `precision_value` | yes; fault sample excluded |
| rerun attempts `raw/finish/context_overflow` | `generate.run_sample` → `runcell` → `records` | `drift._m1_class`, `compare` | yes |
| stage 1 attempts and `seed` | stage 1 run files (pinned) | `drift.stage1_replies` | yes; seed literal duplicated (W5) |
| M1 "class" | `protocol.classify` | `drift._m1_class` (klass and code) | finer than the docs say (W4) |
| `drift_vs_stage1` | `drift.compare` via `scorer.score` | CLI JSON, test | yes; `{}` at test scoring |
| O106's measured numbers | none in the tree | O106 | no (W2) |

**Counts:** BLOCKER 0, SHOULD-FIX 2 (W1, W2), NIT 6 (W3–W8).
