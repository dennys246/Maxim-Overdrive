# Stage 1c brief, delta 1: Executor and Wire integrity

I checked the tree at 5a7de34; 1733a20 only adds the #122 files. I read nothing under `_durable/`. I made no edits.

## Statuses

| Finding | Status | Evidence |
|---|---|---|
| EX-1 | fixed | §7: "adopts its mechanism if the one-sided 95% lower bound on Δ is above zero. It is sized for 80% power at Δ_min = 0.10 … stops for futility when the one-sided 95% upper bound falls below Δ_min". The ambiguity this adds is NF-5. |
| EX-2 | fixed | j0 §3: κ on "R's C1 candidates among the validation part"; the bar is the owner's 60-item retest; "The diagnostic's 48 of 60 (0.80) is not used". The 20% rule is in j0 §4. The bar's own construction is NF-3. |
| EX-3 | fixed | j0 §1: "the label page's own scene … captured headless at four fixed views … the owner checks 20 renders against the page". |
| EX-4 | fixed | §4: "The list check, after step 5 … decides no M1 or C1 verdict". The §3/§4 contradiction it leaves is NF-2. |
| EX-5 | fixed | §4: `"on": 1..4 part names, or ["floor"]`; names follow r1's pattern; `parts_ref` covers duplicates and `floor`; "Code inserts the list as r1's plan parts". |
| EX-6 | fixed in part | The list call's failure paths, the scored object and the seeds are now stated (§4, §5, §7 "Seeds"). Left: the list-check fault codes and sentences have no name or file; whether a round retries is ambiguous (NF-7); "never lowers C1 candidates" is false (NF-1). |
| EX-7 | fixed | §6: "The context must hold the longest prompt plus the cap … (`engine-2` …), and both T1 arms run under it". |
| EX-8 | fixed | §7 Labels: "A not-yes carries one main reason … T4's trigger reads the owner's labels only"; §2: "the owner's trigger to run a test, not an outcome bar". |
| EX-9 | fixed | §7: "a 20-prompt slice, at most 10 packs, the slice drawn with seed `1000 + k`"; "its own sealed test set … spent at its decision". |
| EX-10 | fixed | j0 §3 scores the judge on "R's C1 candidates in the validation part". |
| EX-11 | fixed | §7: "at least one per dev stratum except `impossible`, three of them chosen by the owner … C2 doesn't run it". Who picks the remaining prompts is unsaid (NIT). |
| EX-12 | fixed | §3: "`100 * attempt + seed`". |
| EX-13 | fixed | The ICC is gone; §7 names "the smallest per-prompt C1 correlation among stage 1b's adjacent R arm pairs". |
| EX-14 | fixed | §1: "B3's median reply is about 350"; "C2's median is about 1,830"; "an item may carry several". O154, lesson 63, `stage1b_results.md` and `voxel_survival.json` all resolve in the tree. |
| EX-15 | fixed | §4: "`source` is recorded, not enforced: only the labels show a part beyond the prompt." |
| WI-1 | fixed | The voxel item is dropped. §5: "The view never states what the world holds (D36 (3))". §3 names the one exception: part names on r1's pattern, inside the loop only. History lines are "built by code from fixed sentences". |
| WI-2 | fixed | §9: the key is "(test, pipeline, prompt-set hash, prompt, seed)", and the pipeline digest covers "decoding and engine configuration". |
| WI-3 | fixed | §9: `specgen1c-run` v1; "Every call is recorded with its role … and the scored object is named". |
| WI-4 | fixed | §4: "so the plan is stored once". |
| WI-5 | fixed | Whether a list fault fails M1 is now stated. NF-2 covers the contradiction with §3. |
| WI-6 | fixed in part | `done-1`, the scored object and the round seeds are stated. Left: NF-1 (M2), NF-6 (the round's reply form under T2), NF-7 (retries). |
| WI-7 | fixed in part | Contact is now "step 5's contact rule", and `view-1` is versioned. Left: "T3's plan says whether item 4 enters the view", so one version names two texts (NF-4). |
| WI-8 | fixed | `engine-2` is versioned, the cap and context are sized, and §6 reports "the finish, any context overflow" separately. |
| WI-9 | fixed in part | The renderer, `judge-1`, the rater field in `specgen1c-labels` and the re-derived bar are all in. Left: j0 doesn't cite the earlier local judge's κ 0.04 (`stage1b_plan.md:95`) (NIT). The caller claim is false (NF-8). |
| WI-10 | rejected (moot here; residual on #122) | j0 §3 no longer reads `diag-r`. The defect stands on #122: `diag-r/labels.jsonl` is headed `specgen1b-labels` v1 / `diag-r`, which `labels.SET_NAME` refuses, and `draw_diag_r.py:61` rebinds `labels.SET_NAME` inside its own process. That is a second reader of a versioned format with a different rule. Nothing tracks it; it belongs to #122's session. |
| WI-11 | fixed in part | The labels' fields and values are stated in §9. `specgen1c-panel` v1 is a name only, with no fields. The key-misuse NIT below applies. |
| WI-12 | fixed | Every citation resolves after the 1733a20 merge (O154, O100, lesson 63, `stage1b_results.md`, `subcell_solids.md` §5.1/§8.4, OD-I12). |
| WI-13 | fixed in part | `imagination.Budget` is now linked, and the 21+13 overlap is stated. Left: §4 `parts_budget` restates Budget's 32-primitive cap. C2 still differs between documents: O154 says "Each test runs on R with C2 as the reference", the brief says C2 runs "each adopted pipeline" (NIT). |

## New findings

**NF-1, SHOULD-FIX. `stage1c_brief.md::§5` "So the loop never lowers M1 or C1 candidates" is false.**
- A C1 candidate needs M1, **no M2 flag**, and no step 5 fault (`outcomes.py:55-60`; M2 is `score.Sample.degenerate`: a single primitive, one material where two are expected, or floating).
- The replacement rule checks only "passes M1 and has no more step 5 and list faults".
- Failure scenario: a round turns a two-material clock into a one-material one with no step 5 fault (`b_one_material`). The revision replaces the current object, a C1 candidate becomes a non-candidate, and T3's Δ is biased down by the loop's own rule.
- Fix (unverified): include M2 flags in the replacement comparison, or make the rule "is a C1 candidate if the current one is".

**NF-2, SHOULD-FIX. `stage1c_brief.md::§3` contradicts `§4`, and the list check's `on` clause can never fire.**
- §3 says "Stage 1c's new checks decide no M1 and no C1 verdict". §4 says "A sample whose list never passes … fails M1". Both cannot hold.
- Under T2, code writes the list's `on` into r1's `rests_on`, and every listed part into the plan. Step 3's `plan_rest` and `plan_ref no_primitive` therefore refuse a missing contact or an unbuilt part as an **M1 failure** (`check.py`: the plan fault returns before `_world`).
- So the list check after step 5 only ever sees objects where every `on` holds and every part has at least 1 primitive. Its only live clause is a `count` above 1.
- Failure scenario: a reader trusts §4's "decides no M1" and attributes T2's M1 change to model error, when the list call's `on` is being enforced through step 3. The report misreads T2's Δ.
- The brief should say that T2's list enters M1 through step 3.

**NF-3, SHOULD-FIX. `stage1c_j0.md::§3` J0's pass test compares a lower bound with a noisy point estimate.**
- J0 passes if the judge's κ, with a one-sided 95% lower bound over about 275 items, is at or above the owner's retest κ. The owner's κ comes from 60 items, with a standard error of roughly 0.1, and the test treats it as fixed.
- My count of the population: R's B0–B3 C1 candidates are about 178 × (0.27 + 0.35 + 0.51 + 0.60) ≈ 308, less roughly 11% that fall in the development part.
- Failure scenario: a retest that lands high by chance (κ 0.9), or that memory inflates because the labels are a week old, makes J0 almost impossible to pass. One that lands low passes a weak judge.
- This matters because the bar decides whether the owner labels every test.
- The bar should state how it treats its own sampling error, and say whether a judge equal to the owner's repeatability is meant to pass. CLAUDE.md requires a bar derived from its source's error.

**NF-4, SHOULD-FIX. `stage1c_brief.md::§5` and `§9`: `view-1` doesn't fix the text, and the grid's occupancy rule is missing.**
- "T3's plan says whether item 4 enters the view" means two different texts share `view-1`, so a run header can't say which one R saw.
- "Character grids at 10 cm, one letter per part" gives no rule for when a part fills a character. If the builder uses a centre test, parts thinner than 10 cm vanish from the view.
- Failure scenario: R thickens shelves until they appear. That is a representation leak of the kind O156 (1) removed, done through the view instead of the world.

**NF-5, SHOULD-FIX. `stage1c_brief.md::§7` "The rule": how the two looks interact with the 95% bound is undefined.**
- The brief says "adopts if the one-sided 95% lower bound … above zero" and also "at most two looks with O'Brien–Fleming bounds".
- One builder will use the naive 95% bound at each look (α about 0.08). Another will use O'Brien–Fleming's critical values (about 2.37 at the interim look, 1.68 at the final). Their verdicts differ.
- Whether the futility stop is binding is also unstated.
- O156 (3) states only the 95% bound, so the brief's addition needs its exact reading.

**NF-6, SHOULD-FIX. `stage1c_brief.md::§5` "A round": the object's form and reply format are unstated.**
- B3 writes H3's `at_cm`/`size_cm` (`pack_04.yaml:191`), but the "parsed spec" after step 2 is `min_cm`/`max_cm`. The brief doesn't say which form the round shows.
- Under T2, it doesn't say whether the revision is `r1p` (list fixed) or `r1` (parts may diverge from the list), although §2 promises the round "for both outcomes of T2".
- Failure scenario: R is shown min/max boxes and must reply in at+size, which undoes the form H3 adopted. Or under T2 a revision re-plans its parts and no longer matches the list the list check reads.

**NF-7, NIT. `stage1c_brief.md::§5` versus `§7` "Seeds": do rounds retry?**
- §7 gives round k "plus `100 * attempt` on a retry". §5's history line ("round 2's revision failed M1") implies a round has no retries.
- The same section says "at most five lines … one per earlier round", but with 3 rounds there are at most 2 earlier rounds.

**NF-8, SHOULD-FIX. `stage1c_j0.md::§1` "The caller is stage 1b's hosted path".**
- `hosted.py` is frozen for C2 and handles text only. `request` passes only string `content` (`:93-94`) built from a pack body.
- `Spend.reserve` prices the worst case "at two characters a token". Images aren't characters, so the reservation underestimates an image request, and the owner's cap can be passed before the ledger refuses.
- J0 needs a new caller, or a stated delta to `hosted.py` covering image input and image pricing.

**NF-9, NIT. `stage1c_j0.md::§1` `judge-1` conflicts with `specgen1c-labels`.**
- The schema requires a `reason` on every reply, but brief §7's reasons exist only for a not-yes. A "yes" has no valid reason.
- The label value is spelled `not_yes` in `judge-1` and "not-yes" in `specgen1c-labels` (§9).

**NF-10, NIT. `stage1c_brief.md::§5` history-line example.**
- "failed M1: `out_of_range`" names a code. If an M1 failure is a world outcome (`outside_extent`, `space_taken`, `name_taken`), naming it breaks `feedback.yaml`'s `world_outcome` rule.
- The fence in §3 covers this in general, but the example invites a builder to name the code.

**NF-11, NIT. `stage1c_brief.md::§7` panel and `§9` key.** "On the same 30 keys" doesn't fit, since the key includes test and pipeline. It means the same (prompt, seed) pairs.

**NF-12, NIT. `stage1c_brief.md::§6` context sizing.** `engine-2` is sized before T1, from T1's prompts. T2's list and T3's view (three 30 × 30 grids plus history) lengthen prompts, and the brief doesn't say whether the context is re-sized for them.

## Contract table (the fold's contracts)

| Contract | Owner section | Also stated in | Versioned | Note |
|---|---|---|---|---|
| `parts-1` | brief §4 | none (O154 predates it) | yes (§9) | Its refusal codes are named; the list-check fault codes and sentences have no file. |
| `r1p` | brief §4 (r1 from `pack_04.yaml` without `parts`) | none | yes | Its format tag is not given. |
| `done-1` | brief §5 | none | yes | |
| `view-1` | brief §5 | none | yes, but not a function (NF-4) | |
| `engine-2` | brief §6 | key in §9 | yes; contents "context and flags", measured at build | No file named (NIT). |
| `specgen1c-run` v1 | brief §9 | none | yes | |
| `specgen1c-labels` v1 | brief §9 (fields), §7 (reason vocabulary) | j0 §1 links §7 | yes | `not_yes` vs not-yes (NF-9). |
| `specgen1c-panel` v1 | brief §9 (name), §7 (content) | none | name only | No fields. |
| `judge-1` | j0 §1 | none | yes | Reason on yes (NF-9). |
| `specgen1c-judge` v1 | j0 §2 | none | yes | |
| Seed schedule | brief §7 "Seeds" | **restated:** brief §3 (retry rule, whose owner is `arms.yaml`/`protocol.retry_seed`); brief §7 Prompts restates `instrument.yaml`'s `1000 + k` | via the instrument | Restatement NIT. |
| Adoption rule | brief §7 | O156 (3), the ruling it implements; consistent, but the brief adds the looks (NF-5) | n/a | Acceptable as decision plus contract. |
| "J0 fails or doesn't run → the owner labels every test" | j0 intro | **restated:** brief §8 | n/a | Two places (NIT, B36). |
| "T4's trigger reads the owner's labels only" | brief §7 Labels | **restated:** brief §2, j0 §4 | n/a | Three places (NIT, B36). |
| Stage exit (P_q, C_max, latency) | brief §7 | O156 (4); brief §10 on latency | n/a | Consistent. Whether list and round calls count as "model calls" is unstated (NIT). |

## What I checked

- **Brief and J0 brief.** Read both in full: 2,350 and 603 words, within the plan budget.
- **Fold account and rulings.** Read `round1_fold.md`, O156, and the round-1 Executor and Wire reports.
- **Checks and loop.** Read `check.py` (step order; M1 includes `too_small`), `loop.py` (retries 0–3; the scored rule) and `outcomes.py` with `specgen/score.py` (the C1 candidate includes M2).
- **Formats and instrument.** Read `pack_04.yaml` (r1 fields, `rests_on` anyOf int/floor, the H3 form, `intent`/`name` required), `instrument.yaml` (seeds, retries, contact tolerance, P_q/C_max) and `feedback.yaml` (the world-outcome rule).
- **Records and judge path.** Read `records.py` keys, `generate.py` (`reasoning_chars` only), `hosted.py` (text-only request, character-based reserve) and `labelpage.py`.
- **WI-10.** Read `labels.SET_NAME` and `draw_diag_r.py:61`.
- **Replay feasibility.** `scores/k0*.json` show `replies_identical` 150, so §6's identical-reply replay check is feasible.
- **Earlier evidence.** `stage1b_results.md`'s C1-candidate table, `stage1b_brief.md` §4/§5/§8 and `stage1b_plan.md:95`.
- **Citations.** O154, O100, lesson 63, the OD-I12 row and the `subcell_solids.md` §5.1/§8.4 headings.
- **Not checked.** Maxim, which these lenses didn't need; whether headless WebGL capture of `labelpage.py` works; the 60-item retest's real κ.
