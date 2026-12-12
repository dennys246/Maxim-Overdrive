# Stage 1c brief design review: Determinism and replay (plus statistical soundness)

Scope: `docs/design/research/specgen_spike/stage1c_brief.md` at ad6ad9a (the only file in `git diff origin/main...HEAD`), checked against stage 1b's frozen code and the results branch. I ran no model and no network call. I did not read the sealed test-prompt directory.

## Findings

**DR-1, BLOCKER. `stage1c_brief.md::§7 Sizing` and `§2`: the adoption rule is missing.**
§2 says "a test that adopts its mechanism makes it part of the next test's baseline", but the brief never says what "adopts" means. Candidates include a point Δ ≥ Δ_min, an interval excluding 0, or a lower bound ≥ Δ_min. The brief also gives no α, no sidedness and no power. Stage 1b's brief held its rule in §8, as contract. Here §7 defers to "each test's plan" only "the bound and the maximum n".
*Failure scenario:* T1 ends with Δ = +0.08 [−0.01, +0.17]. "Adopt" can then be argued either way after the data are seen, and that choice sets T2's baseline. The sequence becomes a garden of forking paths, which is exactly what O154's "one question, pre-registered" line was meant to close.
*Fix (unverified):* state the rule in the brief: the statistic, α (per test, and whether the family T1–T4 is controlled), sidedness, and adoption as a function of the interval and Δ_min.

**DR-2, SHOULD-FIX. `§7 Sizing`: "the smallest Δ worth adopting" combined with stage 1b's half-width sizing gives about 50% power at that Δ.**
Stage 1b sized for a ±0.10 half-width (stage1b_plan §2). If the stage 1c plan copies that method with Δ_min = 0.10, a true effect of exactly 0.10 is detected about half the time. Stage 1b's own result shows the cost: Δ ≈ 0.07 with intervals reaching zero, "by two prompts in 178". At p = 0.5 and r = 0.3, n is about 134 for a ±0.10 half-width at α = 0.05, but about 274 for 80% power at Δ = 0.10.
*Failure scenario:* T1 has a real +0.10 effect and has a coin flip's chance of rejecting it. A two-look group-sequential design with a futility stop makes this worse, because "a clear null" is undefined without a power target.
*Fix (unverified):* name the power, and define the futility boundary against Δ_min.

**DR-3, SHOULD-FIX. `§7 Sizing`: "stage 1b's measured ICC" does not exist, and at m = 1 it plays no part.**
The ICC in stage1b_plan §2 (0.331) was measured on stage 1's paired set (30 prompts, 4 seeds, A3, C0), not in stage 1b. Stage 1b's test ran at m = 1. In the sizing formula the ICC enters only through (1 + (m − 1)ρ), which equals 1 at m = 1.
The between-arm correlation r is the number that matters, and which pair it comes from matters a lot. I measured the per-prompt phi of the scored attempt's C1-candidate status on R's test runs, which is a proxy because the C1 labels are not in the results tree:
- B0–B1: 0.357
- B1–B2: 0.299
- B2–B3: 0.477
- B0–B3: 0.255

With (1 − r) in the variance, the choice of pair moves n by a factor of 1.43 (about 100 to 143 at z = 1.96, ±0.10).
Those stage 1b pairs shared seed 0, an almost identical pack and the same output length regime. T1's two arms differ in thinking, so the same seed drives a different token stream from the first token (see DR-4). T1's r is plausibly lower than any stage 1b pair.
*Failure scenario:* the plan takes r = 0.48 from B2–B3, and T1 is undersized by about 30%.
*Fix (unverified):* drop the ICC from the brief. Take r conservatively, as the minimum over stage 1b's adjacent R pairs on labelled C1, or measure it on the dev slice for the test's own arms.

**DR-4, SHOULD-FIX. `§3 The engine` and `§7 The seeds`: no seed schedule is given for the new call roles.**
Stage 1b had one call role per attempt, with seed s and retries at 100k + s (verified: `spikes/specgen/protocol.py::retry_seed`, `arms.yaml` `100 * attempt + seed`). Stage 1c adds a manifest call (T2) and up to 3 revision rounds (T3), and each round can retry. The brief does not say which seed each call gets. A natural reuse is "round k uses 100k + s", which collides with retry k's seed.
Separately, the panel's note ("pairing comes from its prompts") is honest. But §7's decision tests also rely on "paired Δ" with no statement that their pairing is likewise by prompt only. Same-seed pairing gives no common-random-numbers coupling once the thinking text, the manifest turn or a round changes the token count before the answer.
*Failure scenario:*
- Two implementations of the T3 harness (dev and frozen) seed rounds differently, and the frozen run cannot be replayed from the brief.
- Or the sample key (pack, model, arm, prompt, seed) no longer identifies a call uniquely, because two roles share a seed.

Records key on the seed, so the schedule is contract.
*Fix (unverified):* state seed = f(base seed, role, round, attempt) with disjoint ranges. State that pairing is by prompt only.

**DR-5, SHOULD-FIX. `§8 J0`: the 0.80 bar comes from a mismatched sample, and the brief has no pass statistic.**
The 60 diagnostic items are all R items the owner first labelled partly or no (37 partly, 23 no; results branch: `spikes/specgen1b_diag/README.md`). The 48/60 agreement therefore measures only how often a not-yes stays not-yes, under a task framed as "finding reasons". That README itself says "this isn't a clean test-retest". J0 instead scores agreement on the 934 items, where 509 are yes (prevalence 0.545). Raw agreement depends on prevalence, so the judge's agreement on 934 items and the owner's self-agreement on 60 all-not-yes items are different quantities.
The bar's own 95% Wilson interval is [0.68, 0.88] (computed). The brief says only that "J0's plan states it". It does not say whether J0 passes on the point estimate or on a bound, or whether the statistic is raw agreement or kappa.
*Failure scenario:* a judge at 0.81 raw agreement on the 934 items passes, while its yes/not-yes errors on the stage 1c distribution are worse than the owner's.
*Fix (unverified):* add a like-for-like comparison, running the judge on the same 60 diagnostic items against both owner labellings. Also name the statistic and the pass rule (point or lower bound) in the brief.

**DR-6, SHOULD-FIX. `§8 J0`: judge development can peek at the validation set, and a pass cannot be replayed.**
Nothing freezes the judge's model snapshot, prompt, rubric text or image renderer before J0 reads the 934 labels. Nothing forbids iterating the prompt on those labels and rerunning J0 until it passes. The 50-item cost slice is also drawn from the 934 items, so it is a look at the labels.
A hosted vision model takes no seed and is not reproducible. The brief does not require the judge's raw reply per item, the model id and version, or digests of the rendered images to be recorded. Stage 1b recorded C2's replies, but §9 covers "each test", not J0 or the judge's bulk labels.
*Failure scenario:*
- The judge prompt is tuned three times against the 934 labels and passes. The 0.80 bar is then met by selection.
- Later, a rescore or an audit of a test's judge labels needs a live call to a model that may be retired, and gets different labels.

*Fix (unverified):*
- Freeze the judge (model snapshot, prompt and rubric, renderer digest) before J0.
- Split the 934 items into a development part and a validation part, or allow one J0 run.
- Record every judge reply, so labels rescore with no live call.

**DR-7, SHOULD-FIX. `§8 If J0 passes`: the 20% owner audit has no consequence and no stated blinding.**
"The test reports the agreement on that 20%" sets no threshold and gives no fallback. The brief also does not say that the owner labels the audit items blind to the judge's label, or that the audit seed is fixed in the frozen instrument.
*Failure scenario:* on T1's thinking-on objects, which come from a different distribution than J0's stage 1b items, audit agreement is 0.65. The decision still stands on the judge's labels, because no rule says otherwise.
*Fix (unverified):* set an audit bar, derived before measurement, with a fallback to owner labels for the test. Require the audit to be blind and its seed fixed.

**DR-8, SHOULD-FIX. `§7 Prompts`: one test set or one per test, and when is it spent?**
"A fresh sealed test set for its decision" (per test) conflicts with "a separate session draws the new test set" (singular). If one set is reused across T1–T3:
- the owner has seen and labelled its items during T1, so it is no longer sealed for T2 (stage 1b's own standard: public means spent);
- T2's dev work can be shaped by T1's test outcomes.

The brief also does not restate the ordering for stage 1c: the test prompts' hash enters the frozen instrument, and the arms freeze before the runner reads the set. Stage 1b's `freeze.py` held this, with `prompts_test`. §9's "follow stage 1b's records" only implies it.
*Fix (unverified):* "one sealed set per test, spent at its decision; its hash is in that test's frozen instrument, and the arms freeze before it is unsealed."

**DR-9, SHOULD-FIX. `§9 Files and determinism`: the engine replay check is dropped, and thinking-on reproducibility is unmeasured.**
Stage 1b's only evidence that the engine is bit-for-bit stable is `drift_vs_stage1`: 150/150 identical replies per model, on every scoring (I checked `scores/k01` to `k04`). That was measured with thinking off, `--parallel 1` and `-c 16384`, as recorded in the run header.
Stage 1c changes four things:
- the harness, which replaces `serve.py`;
- thinking, which is new;
- possibly the context (§6: "the context rises before the test runs");
- the T3 view text that enters the prompt.

The brief carries no replay check. It also does not say that T1's thinking-off baseline runs under the same server flags as the thinking-on arm. Stage 1b's loop records only `reasoning_chars`, not the thinking text (`spikes/specgen1b/loop.py::attempt_record`), so the replay cannot cover the thinking text and the truncation diagnosis in §6 has nothing to read.
*Failure scenario:* the context is raised to 24k for the thinking arm only. Δ then mixes thinking with a server change, and no check shows whether B3's replies still match stage 1b's.
*Fix (unverified):*
- Keep a reply-identity replay: rerun a stage 1b dev B3 run on the new harness and require identical replies.
- Run both T1 arms under one set of server flags.
- Record the thinking text, or at least its digest.

**DR-10, SHOULD-FIX. `§5 The text view`: "the same for every round and arm" is not the same as reproducible.**
The view is generated by code and becomes prompt text, so any variation in it changes the sample. The contact graph and the "chain to the floor" are natural set or graph traversals over part names, and string-set iteration order varies with `PYTHONHASHSEED`. The 10 cm character grids need a tie-break for which part's letter wins a shared cell. The "five lines saying what earlier rounds changed and why" have no named author: if R writes them, they are model output re-entering the prompt, and if code writes them, they need the same determinism.
*Failure scenario:* a frozen T3 run is replayed in a new process, the contact lines come out in a different order, every round's prompt differs, and the run does not reproduce. The scorer's two-hash-seed digest (§9) does not cover generation.
*Fix (unverified):* make the view a pure, ordered function of the object. Record each round's message digest. Test the view under two hash seeds.

**DR-11, NIT. `§7 The evolution panel`: the blinding is nominal, and the panel can leak into test labelling.**
"Side by side in stage order" reveals which pipeline is which, whatever key is hidden. The bigger concern: the panel runs "each test's arms", so the owner sees what each arm's objects look like before or while labelling that test's items "blind to arm". A recognizable style, such as thinking-on objects with more parts, partly unblinds the decision labels.
*Fix (unverified):* show a test's arms on the panel only after that test's labels are closed.

**DR-12, NIT. `§2`, the chain of decisions: family-wise error is not addressed.**
Each test is "decided alone". Three or four sequential tests at α each have roughly a 1 − (1 − α)^k chance of adopting at least one null mechanism into every later baseline. This is acceptable if it is declared, but the brief should say per-test α is intended (it ties to DR-1).

## What I checked

- **Brief word count:** 1,933 words, within the 2,500-word plan budget. Held.
- **Decoding claim (§3):** temperature 0.7 with top_k 0, top_p 1.0, min_p 0, repeat_penalty 1.0 (`spikes/specgen/arms.yaml`). Retry seed is 100·attempt + seed (`protocol.py::retry_seed`). Held. Panel seeds 0–2 do not collide with retry seeds 100–302. Held.
- **Engine reproducibility:** run header `--parallel 1 -c 16384`, build 10621. `drift_vs_stage1` shows replies identical 150/150 for R and S in every k-score file. Held for thinking off only (DR-9).
- **Reasoning recorded:** `loop.py::attempt_record` keeps `reasoning_chars` only (DR-9).
- **§1 token claims**, over all R test attempts (B0–B3):
  - max prompt tokens 10,082: held;
  - max completion 1,268, so none reached 4,096: held;
  - median completion 348, "about 350": held;
  - every finish is `stop`.
- **"Stage 1b's measured ICC":** the ICC is stage 1's (stage1b_plan §2). Not held (DR-3).
- **Between-arm correlation:** computed the phi of C1-candidate status on R's test runs per arm pair: 0.255 to 0.477 (DR-3). Labelled C1 correlation was not computed, because the test labels are not in the results tree.
- **The 0.80 bar's source:** the diag README says 60 R items, all first labelled partly or no; 48/60 kept yes/not-yes; "not a clean test-retest". Wilson 95% interval [0.68, 0.88]. J0 prevalence 509/934 = 0.545 (DR-5).
- **Stage 1b freeze order:** `freeze.py` includes `prompts_test`. Held for 1b; the brief only implies it for 1c (DR-8).
- **Scorer determinism (§9, two `PYTHONHASHSEED`s, one digest):** carried over from 1b (results digest `abc981fa…`). Held as a contract. It does not cover generation (DR-10).
- **Hosted C2 recording:** 1b records replies and drops sampling parameters (`hosted.py`). The brief says C2 "decides nothing". Acceptable; J0 is not covered (DR-6).
- **Paired design on the same items:** implied by "paired Δ" and B3 rerun on the new set. Held in intent, though the seed coupling does not hold (DR-4).
