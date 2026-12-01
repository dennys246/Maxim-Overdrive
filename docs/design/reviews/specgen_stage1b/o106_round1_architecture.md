# Architecture lens: `origin/main..ce58286` (O106, rule 1 split and drift.py)

## BLOCKER

**B1. The "about five model calls per delivered object" reading of r_min = 0.2 is wrong by 1.6x to 4x.** Locations: `docs/design/decisions/npcs_and_sem/O106-*.md` (body, "(at most about five model calls per delivered object)"), `spikes/specgen1b/instrument.yaml::rule` (comment: "at most about 1/r_min calls per object") and `spikes/specgen1b/scorer.py::rule1_arm` (docstring: "about 1/rate calls per delivered object").
- **Why it's wrong:** cost is the C1-candidate rate per *sample*. A sample is one run of the loop, which makes up to 1 + `retries` = 4 model calls (brief §4; `instrument.yaml::retries: 3`). So 1/r_min = 5 is five loop runs, not five calls.
- **Measured:** I read the committed stage 1 files `spikes/specgen/runs/{R,S}-A3-dev.jsonl` at seed 0 (150 prompts each). The mean attempts per sample are 1.61 for R and 2.90 for S. At r = 0.2 that is about 8 calls per shown object for R and about 14.5 for S, with a ceiling of 20.
- **Failure scenario:** the owner set r_min = 0.2 as "what the game can tolerate" (O106's own words). If the tolerance in mind was five calls, the frozen bar admits an arm costing up to four times that. Once the instrument is frozen, the bar can't be corrected without re-freezing.
- **Why BLOCKER:** this is the recorded meaning of a pre-registered bar, it is false, and it has already been copied into three places.
- **Fix (unverified):** go back to the owner with the measured numbers. Either the gloss is corrected to "loop runs (1 to 4 calls each)", or the owner re-rules r_min. That choice is the owner's, not a reviewer's.

## SHOULD-FIX

**S1. O106 changes O56's product bar without recording an amendment, and plan §1 is now stale.** Locations: `docs/design/decisions/npcs_and_sem/O106-*.md` (frontmatter) and `docs/design/research/specgen_spike/stage1b_plan.md` §1.
- **The record:** O56 holds "the product bar is P = 0.8", read on the good-spec rate. O106 replaces that, for stage 1b, with two bars on different quantities (P_q on precision, r_min on cost). Its frontmatter has no `amends: [O56]`. O97, which also refined O56 for stage 1b, does carry `amends: [O56]`.
- **Consequence:** status is derived from these fields (`records_layout.md` §4), so the generated index shows O56 as live and unamended.
- **Plan §1** still says "Stage 1's P = 0.8 stands (O56), and the brief reads it on C1." After this diff nothing reads P on C1: `instrument.yaml` has no `P` key, and rule 1 reads P_q on precision.
- **Failure scenario:** a reader of plan §1 or of O56's status takes rule 1 to be C1 ≥ 0.8. That is exactly the old rule this ruling removed.
- **Fix (unverified):** add `amends: [O56]` to O106 and correct the plan §1 sentence.

**S2. One owner per contract: rule 1's definition and numbers are restated in about seven places, and the contract's own owner defines neither.** Locations: `stage1b_brief.md` §8, `stage1b_plan.md` §6, O106, `instrument.yaml::rule` (comment), `scorer.py` (module docstring), `scorer.py::rule1_arm` and `scorer.py::precision_value` docstrings, `spikes/specgen1b/README.md`.
- **The brief** owns "the final rule (§8)", per the plan's header. Brief §8 now only says "precision and cost lower bounds reach their bars (O106)". It never says what precision and cost are.
- **The plan** says in its header that it "restates none of the brief's contract". Plan §6 nevertheless restates the definitions (yes among C1 candidates; the C1-candidate rate) and the bars (0.8, 0.2).
- **O106** states both as well.
- **The code** restates the definitions in three docstrings, the `instrument.yaml` comment and the README.
- **Failure scenario:** B1 already shows the cost of this. One wrong gloss is now in three copies, and a fold that corrects one copy leaves the others stale. The same applies to any later re-ruling of a bar.
- **Fix (unverified):**
  - The brief §8 defines precision and cost.
  - The numbers live once: in `instrument.yaml`, the frozen value, with plan §6 citing it, or the other way round.
  - O106 records the ruling.
  - The docstrings cite plan §6 instead of re-deriving it.

**S3. `drift.py` has a second copy of how the A3 rerun is classified.** Location: `spikes/specgen1b/drift.py::_m1_class` and `drift.py::compare`, against `outcomes.py::_a3_outcome`.
- **The duplicate:** `_m1_class` repeats `_a3_outcome`'s logic: last attempt, `context_overflow` mapped to `"length"`, then `protocol.classify(..., A3_RERUN, arms_yaml)`. The copy uses lax defaults (`last.get("finish")`, `str(last.get("raw", ""))`) where `outcomes` indexes strictly.
- **The bypass:** for the stage 1b side, `compare` re-reads the run files with `read_run`, independently of `runset.load`. Yet `Outcome.klass` and `Outcome.code` already carry the scorer's class for every rerun sample.
- **Failure scenario 1:** a later fix to how the rerun is classified in `outcomes.py`, such as overflow handling, leaves `drift` reporting class agreement under the old rule. The report's drift and its C0 then disagree about the same samples.
- **Failure scenario 2:** a record missing `finish` raises in `outcomes` but is quietly classed with finish None in `drift`.
- **Fix (unverified):** for stage 1b's side, `drift` reads the outcomes the scorer already derived. Only stage 1's reference replies are classified in `drift`, through one shared helper.

## NIT

- **N1. `drift.py::compare` compares `(klass, code)`, but plan §4 and O106 say "the same M1 class".** Two failures with the same class and different codes count as disagreeing in the code but agreeing under the text. One of the two should be brought into line with the other.
- **N2. Drift has no pre-registered reading.** Plan §4 and brief §5 say what is counted. Nothing says what a count means: whether it is reported only, or whether a low agreement halts something. O105 wrote "no decision reads the missing values" for C0; the same sentence, or a bar, is absent here.
- **N3. "Drift" now means two things.** `provenance.drift` is the drift of the code tree. `drift.py` is the drift of model replies. The README row for `provenance.py` still calls it "the drift check". A reader can't tell which one a report key means.
- **N4. `drift.py::compare` returns `{}` with no reason** when the run set holds no dev A3 rerun (every test scoring, and any tuning scoring without the rerun file). The scorer's convention elsewhere (`estimable`) is None plus a reason.
- **N5. Only S's pin is tested.** `test_the_a3_rerun_is_held_to_stage_1s_seed_0_replies_prompt_by_prompt` runs against the committed S file and checks S's pin. No test checks R's pin against `spikes/specgen/runs/R-A3-dev.jsonl`. I checked both with `shasum -a 256` and both match today. But `instrument.yaml` is frozen, so a wrong R pin would only surface at the first scoring after the freeze.
- **N6. Bookkeeping.**
  - O106 names brief §5 and §8 as changed; the diff also edits brief §7 (the cost clause, trimmed for the word budget).
  - Plan §7's frozen list doesn't name the stage 1 pins. They are covered only implicitly, through `instrument.yaml`.
  - O106's stage 1 measurements (cost 0.33 and 0.24; precision 0.26, n = 43, and 0.19, n = 32) cite no committed derivation, so I could not reproduce them. This needs an Executor check.

## Checked and found sound

- **Root cause, not a band-aid:** rule 1 now reads what the game's caller shows, which is what the caller bar is about. The rule itself is not a patch.
- **The "no further correction" claim** is stated correctly. A two-bound rule is an intersection-union test: an arm passes only if both nulls are rejected. The overall error rate is then no larger than either component test's, whatever the dependence between them, so no correction within an arm is needed. The Bonferroni correction over four arms is kept: `stats.level(len(rule1_arms))` gives 98.75%. The brief's change from "four lower bounds" to "four arms" is right, now that there are eight bounds. Precision and cost use separately named bootstrap streams, so each interval is marginal, as the test requires.
- **The precision estimand** matches "yes among C1 candidates": `stats.rate` pools Σ yes / Σ candidates over prompts. Prompts with no candidate drop out of precision but stay in cost.
- **Layer and owner:** `drift.py` is a reasonable separate module. `scorer.score` stays a list of named steps, with one added line. `scorer.decision` hands rule 1 to `rule1_arm`. `scorer.py` is 413 lines.
- **Freeze:** `drift.py` is added to `FROZEN`, and `scorer` imports it, so it must be frozen. `test_specgen1b_runs.py` asserts that FROZEN and UNFROZEN together cover every root file.
- **The stage 1 pin:** `instrument.yaml` is the right and only owner. Stage 1's own `freeze.sha256` covers its inputs, not its run files. The run files are committed (`git ls-files`), and both pins match them.
- **O106 against the owner's ruling:** the split rule, P_q = 0.8, r_min = 0.2, both bounds at 98.75%, and the reply-by-reply drift check over 150 dev prompts per model are all recorded as ruled. The one exception is the five-calls gloss in B1.
- **Word budgets:** the brief is 2,494 words (main has 2,499, so it shrank). The plan is 2,231 words (main has 2,165), under its 2,500 limit.
- **No leftover reader of the old key:** nothing in `spikes/specgen1b/` reads `rule["P"]`. Stage 1's `score.py` keeps its own `P_BAR`.

## Counts

1 BLOCKER, 3 SHOULD-FIX, 6 NIT.
