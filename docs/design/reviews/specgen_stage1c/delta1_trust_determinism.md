# Stage 1c brief, delta 1: Trust boundary; Determinism and replay (with statistical soundness)

I read the brief, `stage1c_j0.md` and O156 at the tree (HEAD 1733a20; the fold is 5a7de34). I checked them against `spikes/specgen1b/` (instrument.yaml, pack_04.yaml, stats.py, hosted.py, labelpage.py, labels/test/), O58 and O154. I did not open `_durable/`. I ran no model and no network call.

## Statuses

| Finding | Status | Evidence |
|---|---|---|
| TB-1 | **fixed** | §4: "`parts_read` (truncated or unparsable), `parts_ref` (a duplicate name, a name `floor`, an `on` naming no part or its own, or no chain to the floor), `parts_budget` (more than 12 parts, or counts summing past 32…)… A sample whose list never passes makes no geometry call and fails M1, in every denominator." The list-to-r1 mismatch can no longer happen: "`r1p`: r1 without `parts`. Code inserts the list". A primitive whose `part` index points past the list is still step 3's `plan_ref` (pack_04.yaml comment, l.85–86). |
| TB-2 | **fixed in part** | §5 states both rules: "replaces the current object only if it passes M1 and has no more step 5 and list faults than the current object. **The scored object** is the current one when the loop ends". Left: "no more step 5 and list faults" can be read as a sum, and under that reading the stated guarantee is false (NF-1). |
| TB-3 | **fixed** | §5: "re-serialized from its parsed spec without `name` or `intent`… at most five lines built by code from fixed sentences". §3: names are "held to r1's part-name pattern… inside the generator's loop only. Step 2 strips them before `place`". |
| TB-4 | **fixed** | §5: "The loop runs only on a sample whose scored attempt passed M1". The view's size is stated: "at most 30 × 30 each". |
| TB-5 | **fixed in part** | §6 fixes the cap/context contradiction ("The context must hold the longest prompt plus the cap"), versions the engine (`engine-2`) and reports overflow per call. Left: the context is sized from stage 1b's prompts, and only T1's arms are bound to one engine. T2 and T3 prompts are longer and unbounded (NF-5). |
| TB-6 | **fixed** | §6: "kept apart from the reply (`reasoning_content`)… recorded in full, never parsed, never fed back, and never shown". There is a dev-slice precondition that the reply has thinking and parses. |
| TB-7 | **fixed** | j0 §1 names the input fields and the excluded ones, the `judge-1` schema, and that "malformed… decline… empty… another model" is unreadable. It reuses `hosted.py`'s ledger. Each unreadable reply counts as a disagreement in J0 (§3) and goes to the owner in a test (§4). |
| TB-8 | **fixed** | §4: "`source` is recorded, not enforced". |
| DR-1 | **fixed in part** | §7 "The rule" gives the statistic, the one-sided α, the power, the futility rule and per-test α. Left: the two-look procedure contradicts the stated bound, and no interval method is named (NF-2). |
| DR-2 | **fixed** | "sized for 80% power at Δ_min = 0.10". |
| DR-3 | **fixed in part** | The ICC is dropped and the adjacent-pair correlation is named. Left: "or the dev slice's, if lower" can't be computed under the dev procedure the brief keeps (NF-3). |
| DR-4 | **fixed** | §7 "Seeds": geometry `s`, list `10000+s`, round k `20000+1000k+s`, each +100·attempt. instrument.yaml has `retries: 3`, s < 100, k ≤ 3, so the ranges are [0,399], [10000,10399] and [21000,23399]: **disjoint** (and still disjoint for attempt ≤ 9). Pairing is "by prompt only". Small gap: whether a round retries inside itself is unclear (NF-8). |
| DR-5 | **fixed in part** | j0 §3 drops 0.80, measures κ, names the population and the pass rule. Left: the rule as written is a superiority test against a noisy point, and the retest sample's class mix is ambiguous (NF-4). |
| DR-6 | **fixed in part** | j0 §2: development/validation split, one run, every reply recorded. Left: the freeze order contradicts itself (NF-6). |
| DR-7 | **fixed** | j0 §4: seeded, blind to the judge's label, with a fallback to labelling by the owner in full. The audit's weakness is NF-7. |
| DR-8 | **fixed** | §7: "its own sealed test set… spent at its decision. The set's hash is in the test's frozen instrument, and the arms freeze before the set is unsealed." |
| DR-9 | **fixed in part** | §6: "the new harness reruns a stage 1b dev B3 run at stage 1b's configuration, and its replies must be identical". The thinking text is recorded and both T1 arms run under `engine-2`. Left (NIT): no reply-identity check runs under `engine-2` or with thinking on, so drift in the arm being tested goes unseen. Records make rescoring possible without a rerun, so this is low severity. |
| DR-10 | **fixed** | §5: "a pure function of the spec: parts in index order, contacts in index-pair order, the lowest part index taking a shared grid cell… tested for one output under two `PYTHONHASHSEED`s". §9: "each round's message digest in its record". |
| DR-11 | **fixed** | §7: "A test's arms enter the panel only after that test's labels close." B3 is on the panel before T1, but the owner already labelled B3 in stage 1b, so nothing new leaks. |
| DR-12 | **fixed** | "α is per test, and the family T1 to T4 is not controlled; … which the report says." |

## New findings

**NF-1. SHOULD-FIX. `stage1c_brief.md::§5` (the replacement rule) contradicts "the loop never lowers… C1 candidates".**
- §3 and §4 say the list check "decides no M1 and no C1 verdict", so a C1 candidate may carry list faults.
- Failure scenario under the sum reading of "no more step 5 and list faults":
  - the current object has 0 step 5 faults and 2 list faults, so it is a C1 candidate;
  - a revision has 1 step 5 fault and 0 list faults (total 1 ≤ 2), so it replaces the current object;
  - the scored object is no longer a C1 candidate. T3's arm loses candidates, and the claim in the brief is false.
- The guarantee holds only if each count is compared separately: no more step 5 faults, and no more list faults.
- Fix (unverified): say "no more step 5 faults and no more list faults".

**NF-2. SHOULD-FIX. `stage1c_brief.md::§7 The rule`: the two-look procedure isn't pre-registrable as written.**
- "Adopts… if the one-sided 95% lower bound on Δ is above zero" conflicts with "at most two looks with O'Brien–Fleming bounds". With two looks, the OBF boundaries at one-sided α = 0.05 are about z = 2.54 at the interim and about 1.66 at the final, not 1.645.
- The brief leaves unsaid:
  - which bound decides at each look;
  - when the interim look happens (the information fraction, for example at n/2 of the labelled prompts);
  - whether the futility stop is binding;
  - which interval is used. Stage 1b's `stats.paired_delta` is a two-sided percentile bootstrap, and a bootstrap percentile has no stated mapping to OBF nominal levels.
- Failure scenario: at the final look the build uses 1.645 (the brief's literal "95%") after an interim at 2.54. Or it picks the interim's timing after seeing the labelling rate. Either way the realized α and the adoption rule are chosen after the data. This is the forking path DR-1 closed.
- Fix (unverified): name the interim fraction, the nominal level at each look, binding or not, and the interval method.

**NF-3. SHOULD-FIX. `stage1c_brief.md::§7 The rule`: "the dev slice's [correlation], if lower" is undefined.**
- The brief keeps stage 1b's dev procedure. Under it each iteration labels four items per cell (instrument.yaml `labels_per_cell: 4`, labels/k02 has 41 rows and k04 has 33), so the dev slice has no per-prompt C1 for both arms.
- Even fully labelled, 20 prompts give a correlation with a standard error near 0.2.
- Failure scenario: the build invents a dev C1 (for example C1 candidates without labels), and n moves by an amount picked after the dev work.
- The other source can be computed. From labels/test, per-prompt labelled C1 on R's 178 prompts:
  - B0–B1: 0.409
  - B1–B2: 0.423
  - B2–B3: 0.502
- So r = 0.41. At p0 = 0.34 and p1 = 0.44 that gives n ≈ 172 before the OBF inflation, about the size of stage 1b's 178-prompt set. The sizing is feasible.
- Fix (unverified): either define the dev measurement (which items, labelled how) or drop the clause.

**NF-4. SHOULD-FIX. `stage1c_j0.md::§3`: the pass rule fails a judge as good as the owner about 75% of the time. The retest's class mix is also ambiguous.**
- J0 passes if the judge's κ has a one-sided 95% **lower bound ≥ the owner's κ point estimate** from 60 items. That point estimate has SD ≈ 0.11.
- Simulation (mine: yes share 0.60, which is R's C1 candidates in labels/test with 185 of 308 yes; about 275 validation items for the judge; large-sample κ standard error) gives these pass rates:
  - a judge with true κ equal to the owner's (0.6) passes 25%;
  - a better judge (0.7) passes 60%;
  - a worse judge (0.5) still passes 7%, through low draws of the owner's κ.
- So the rule is neither non-inferiority ("as good as the owner") nor a controlled test. It compares a bound against an unbounded noisy point.
- Separately, "drawn… across both classes" may mean stratified (for example 30/30). κ depends on prevalence, so a balanced retest isn't like-for-like with a 0.60 population. That reintroduces DR-5's defect.
- O156 did not rule on this bar, so it is open to review.
- Fix (unverified): draw the 60 in proportion to the classes, and state the comparison so that both estimates' uncertainty is in it, with its error rates derived before measurement.

**NF-5. SHOULD-FIX. `stage1c_brief.md::§6 The context`: sized for T1 only.**
- "Stage 1b's longest R prompt was 10,082 tokens" sizes `engine-2`, and only "both T1 arms run under it".
- T2 adds the list to every geometry prompt and its retries. T3's round prompt carries the prompt, the list, the object, a view of up to 3×900 grid characters plus coverage and contacts, and five lines. Neither has a token bound.
- Failure scenario 1: a T3 round overflows. It reads as "a reply that fails to read", so the loop ends silently. That is biased against T3 and shows only as a per-call overflow count.
- Failure scenario 2: T3 needs `engine-3`. The pipeline digest then differs between the arms, and Δ mixes the loop with an engine change, because no rule binds T2's or T3's arms to one engine.
- Fix (unverified): "each test's arms run under one engine configuration, sized to the longest prompt of that test's call kinds plus the cap".

**NF-6. SHOULD-FIX. `stage1c_j0.md::§2`: the freeze order contradicts itself.**
- "Before J0 reads any label, its instrument freezes: … the prompt and rubric text". Then: "The prompt is tuned only on the development part". Tuning reads the development labels, so the prompt can't be frozen before any label is read.
- Failure scenario: the build freezes after tuning and calls that "before any label". Or it freezes first and then tunes outside the freeze. Either way the record no longer shows that the validation labels were unread when the prompt was fixed.
- Fix (unverified): split the freeze. Freeze the snapshot, renderer, views, split seed and draw seeds before any label. Freeze the prompt and rubric after development and before the validation labels are read.

**NF-7. SHOULD-FIX. `stage1c_j0.md::§4`: the audit can't catch the error that moves Δ, and the label used is unstated.**
- The audit is "a seeded 20%" of a test's C1 candidates, roughly 30–40 items. A κ upper bound on that many items sits about 0.25 above the point. The fallback therefore triggers only when the audit κ falls about 0.25 below the bar.
- More important, Δ is paired across arms, so what biases it is judge error that **differs by arm**, for example a judge lenient on thinking-on objects. An overall κ can pass while that error moves Δ by more than Δ_min. §3 reports agreement per arm, but no rule reads it.
- The brief also doesn't say whose label counts on an audited item where the owner and the judge disagree.
- Failure scenario: T1 is adopted on a Δ the judge's arm-dependent leniency produced, with the audit passing.
- Fix (unverified): state which label enters C1 on audited items, and add a per-arm check on the audit, sized before measurement.

**NF-8. NIT. `stage1c_brief.md::§5` and `§7 Seeds`.**
- "A round is a fresh conversation" and the round lines ("round 2's revision failed M1") read as one call per round.
- "Each plus `100 * attempt` on a retry" implies retries inside a round.
- The ranges stay disjoint either way. Say which, because it sets the number of calls per round and the cost figures.

**NF-9. NIT. `stage1c_j0.md::§1, §3`.**
- `judge-1` requires a `reason` from the not-yes reasons even when the label is `yes`.
- "Each unreadable reply counted as a disagreement" in a 2×2 κ needs a definition, for example scoring it as the label opposite the owner's. Otherwise two builders compute different κ.

## What I checked

- **Word counts:** brief 2,350 (plan budget 2,500), j0 603. Held.
- **Seed disjointness:** computed from instrument.yaml (`retries: 3`) and the brief's formulas. Held (DR-4).
- **The `r1p` index path:** pack_04 bounds `part` to 0–15 by grammar, and an index past the list is step 3's `plan_ref`. Covered.
- **Every new model-output path has a bound and a named rejection:**
  - `parts-1` (grammar, the name pattern, the three codes);
  - `r1p` and revisions (r1's grammar and steps 1–5);
  - `done-1` (grammar; a misread reply ends the loop at the current object);
  - the thinking text (bounded by the cap, `truncated`, never parsed);
  - `judge-1` (schema; unreadable is named and counted).
  - Every path held, except the round prompt's size (NF-5).
- **Labelled C1 correlations** and the n they imply: computed from labels/test (NF-3).
- **J0 pass probabilities:** simulated (NF-4); seed and code are in my scratch only.
- **The hosted path:** `hosted.py` has a pinned model, a refusal when another model answers, declines, and the `Spend` ledger. It is C2-specific today (its model is pinned to `c2_model`, and it has a price table). Adapting it for the judge is build work, not contract.
- **The label page** shows no `intent` or `name`. The contract excludes the set and the id from renders, and the build has to make the headless capture honour that.
- **O156:** the fold's §7 matches rulings (3) and (4). Nothing was re-litigated.
