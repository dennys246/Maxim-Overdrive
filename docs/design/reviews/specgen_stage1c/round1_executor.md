# Stage 1c brief design review: Executor

Reviewed `docs/design/research/specgen_spike/stage1c_brief.md` at `ad6ad9a` (the diff adds only that file; 1,933 words, inside the 2,500-word plan budget). I checked the brief's claims against main's `spikes/specgen1b/` and `spikes/specgen/`, `src/simcore/core/imagination.py` and the results branch (`stage1b_results.md`, `spikes/specgen1b_diag/`, `runs/test*`, O154, `docs/roadmap.md`). I read nothing under `_durable/`.

**Summary.** Almost every number in §1 and §3 matches its source. The defects are in what a builder would have to invent:
- No test has a decision rule.
- J0's bar is derived from a sample that cannot support it, and J0's renderer is unnamed.
- The manifest check, as placed, changes M1, which §3 says stays stage 1b's.
- The manifest's `on` does not fit r1's `rests_on`.
- T1's token cap does not fit the context on long retries.

## Findings

**EX-1, BLOCKER. `stage1c_brief.md::§7 Sizing` and `§2`: no test has a decision rule.**
- The brief says each test "is decided alone" and that a mechanism is "adopted". It never says what adoption means: the interval's lower bound above 0, the point Δ at or above the owner's minimum Δ, or a lower bound at or above it.
- It also gives no confidence level, no power target, and no definition of a "clear null" for the futility look.
- Stage 1b held its rules in its brief (§8). Here everything is deferred to "each test's plan", yet the brief is the contract each plan answers to.
- Failure scenario: T1's plan sizes n for a ±0.10 half-width, the way stage 1b's plan did. Then T1 measures +0.07 with an interval of [−0.01, +0.15]. That is stage 1b's H1 result over again: nothing in the brief says adopt or reject, and the ambiguity stage 1b's report had to concede comes back.
- Fix (unverified): state the rule in §7, for example "adopt if the one-sided lower bound at α > 0; stop for futility if the upper bound < Δ_min", with α and power named.

**EX-2, BLOCKER. `§8 The bar`: J0's 0.80 is not an agreement figure of the kind J0 measures.**
- Every one of the 60 diagnostic items was not-yes in the test labels; the draw selected only partly and no. I recounted the key against `labels.jsonl`:

  | Test label → re-label | Items |
  |---|---|
  | partly → partly | 30 |
  | no → partly | 15 |
  | partly → yes | 6 |
  | no → yes | 6 |
  | no → no | 2 |
  | partly → no | 1 |

- So 48 of 60 is the rate at which a not-yes stays not-yes on items chosen for being weak. It says nothing about how stable the owner's yes is. The diagnostic's README itself calls it "not a clean test-retest".
- J0 instead measures judge-against-owner agreement on 934 items, 509 of them yes (54%).
- Failure scenario 1: a judge that answers not-yes to everything scores 1.00 against the source sample's design but 0.455 on J0's set. The two numbers do not measure the same thing, so passing or failing 0.80 tells you nothing about whether the judge can replace the owner.
- The pass condition is also unstated: point estimate or lower bound, raw agreement or kappa. The interval is "stated" but not used. For 48/60 the Wilson 95% interval is about [0.68, 0.88], from my own arithmetic.
- §8 also never says what happens when the agreement on the 20% check sample falls below the bar, or whose labels count on that 20%.
- Failure scenario 2: a judge passes J0, agrees 0.70 with the owner on T2's 20%, and the brief gives no rule for what to do next.
- Fix (unverified): re-derive the bar from a quantity measured on both classes, name the statistic and its bound, and add a rule for the 20% check.

**EX-3, BLOCKER. `§8 The test`: J0's "rendered images" have no named renderer, and the brief does not address O100.**
- O100 retired the SVG renderer: in stage 1, 135 of 218 items showed the wrong part's pixels (O98).
- O100 made the interactive 3D page (`labelpage.py`, built from stage 1's `build3d.py`) "the only labelling instrument". The owner's 934 labels were all given on that page.
- The brief names no renderer, no set of views, no resolution and no render check. A builder would have to write a new static renderer, which is exactly the instrument O100 rejected, or screenshot the 3D page in a headless browser.
- Failure scenario: J0 runs on renders with a painter's-order bug of the O98 kind. The judge's disagreements then mix judging errors with renderer errors, and J0 passes or fails for the wrong reason.
- §7's panel page ("objects side by side") has the same gap.

**EX-4, BLOCKER. `§4 The manifest check` against `§3 The checks`: the check, as placed, changes M1.**
- The brief puts the check "as a new step after step 3". In `check.py::check_attempt`, steps 1 to 4 stop at their first refusal, and a step 3 fault returns `verdict=None`, so `m1_pass` is False.
- A manifest step in that chain therefore turns every manifest fault into an M1 failure in T2's arm only. §3 says "every test reports M1, S1, C1 candidates and C1 as stage 1b defined them".
- If the check is meant to run like step 5 instead (after `place`, without deciding M1), the brief says neither that nor whether a manifest fault blocks the C1 candidate or the loop's `passes`.
- Failure scenario: T2's arm and its baseline are scored on different C1 definitions. Δ then partly measures the definition change, for example by dropping objects the owner would call yes because the manifest over-counted a part.

**EX-5, SHOULD-FIX. `§4 What a manifest is` and `The geometry call`: the manifest does not map onto r1.**
- r1's plan part has `rests_on`, a list of 1 to 4 indices or "floor" (`pack_04.yaml` schemas; `reply.PlanPart`). The manifest's `on` is a single part name or "floor". A shelf on two side panels cannot be written.
- Names are resolved by name in the manifest and by index in r1, and nothing says the names are unique.
- The manifest's "short snake_case" does not match r1's part-name pattern `^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$`. C2's 14 retries in stage 1b were all failures on this pattern.
- The brief does not say whether the geometry call re-types the parts, with a check that they equal the manifest, or code fills r1's `parts` from the manifest.
- Failure scenario: R writes r1 parts that differ from the manifest (renamed, reordered, a different `rests_on`). The manifest check compares by index against the wrong parts and reports faults that misname them.

**EX-6, SHOULD-FIX. `§4` and `§5`: the new calls' failure paths, scored object and seeds are unspecified.**
- The manifest call: what happens on a parse failure, on more than 12 parts or a count sum above 32, and whether it retries and counts against the 3 retries.
- The manifest faults' codes and feedback sentences. Stage 1b froze these in `feedback.yaml` (O103), and the brief names none.
- T3: which object is scored after the loop (the last revision, the last that passed M1, or the best), whether the loop starts from an object that failed M1, and what happens to a revision that passes M1 but adds step 5 faults.
- The seeds for the manifest call and for each T3 round.
- Failure scenario: the builder picks "the last revision is scored". A round that turns a C1 candidate into an object with a step 5 fault then lowers T3's C1, the same feedback-lowers-the-score problem stage 1b's W2 rule existed to stop.

**EX-7, SHOULD-FIX. `§6`: the 12,288-token cap does not fit the 16,384-token context on long prompts, and raising the context is not just a setting.**
- The cap fits only when the prompt is at most 4,096 tokens. I measured R B3's test attempts: 14 of 515 had prompts above 4,096, and the largest was 10,082, the brief's own figure. That leaves about 6,300 tokens for output.
- T2's manifest adds prompt tokens on top of that.
- A truncated reply ends the loop (`loop.ends`), so truncation lowers the thinking arm's C1 directly.
- "The context rises" requires a new frozen engine configuration: stage 1's `generate.check_server` refuses any `n_ctx` other than `FROZEN_N_CTX`, contradicting "the engine is stage 1b's" in §3. The brief also does not say whether the thinking-off baseline moves to the new context with it; if not, the two arms differ in two ways.
- The 5% truncation threshold has no derivation.

**EX-8, SHOULD-FIX. `§2 T4`: the trigger has no measurement.**
- The trigger is "placement accounts for at least a quarter of the misses". Stage 1c's labels are yes against not-yes with optional themes. Nothing in the brief codes why an item missed; the diagnostic's coding was a post-hoc, single-coder pass over notes.
- Failure scenario: after T3 nobody can compute the share, or someone computes it from optional theme ticks (on 35 of 934 labels in stage 1b).
- The quarter has no derivation either. On B3, placement was already 1 of about 12 noted items.

**EX-9, SHOULD-FIX. `§7 Prompts`: the dev procedure and the number of test sets are unspecified.**
- "Dev prompts for its slice" leaves out the slice size, the number of iterations, the pack limit and who tunes. Stage 1b fixed these in `instrument.yaml`: `slice_prompts` 20, `max_packs` 10, seeds 1000+k.
- "A fresh sealed test set" can be read as one for all of stage 1c or one per test (three or four new sets, each from a separate session).
- Failure scenario: two test-set authors produce differently sized sets, or T2 reuses T1's set after its decision was read.

**EX-10, SHOULD-FIX. `§8 The test` and `§7 Labels`: J0's 934 items are not the population the judge will label.**
- The 934 include S's samples, C2's, the A3 rerun's C0 candidates, and the 25% fault sample (weighted ×4).
- In stage 1c the judge labels only R's C1 candidates.
- Agreement on the mixed set may not carry over to the one class the judge will actually label.

**EX-11, SHOULD-FIX. `§7 The evolution panel`: its selection rule cannot be executed as written.**
- "At least three whose stage 1b samples show a missing part": stage 1b's dev labels tick `missing_part` once in all (k02 `r017`; k04 ticks none). "Show" therefore needs a new judgement by someone, which the brief leaves undefined.
- "Each dev family stratum": dev prompts carry `stratum` (furniture, barriers, glass, mixed, impossible), not families. Read literally, one panel prompt must come from the impossible stratum, which stage 1b's tests excluded.
- The brief does not say whether C2 runs the panel ("C2 takes no seed"), or under which spend cap.

**EX-12, NIT. `§3 The engine`: "retries at 100k + seed" reads as 100,000 + seed.** The rule is `100 * attempt + seed` (`arms.yaml`, `protocol.retry_seed`).

**EX-13, NIT. `§7 Sizing`: the ICC is moot at m = 1, and the correlation pair is unnamed.**
- At m = 1 the ICC term (1 + (m − 1)ρ)/m equals 1 (`stage1b_plan.md` §2). Also, stage 1b's ICC was measured on stage 1's paired set (C0), not on stage 1b.
- "Its measured between-arm correlation" does not say which pair of arms.

**EX-14, NIT. `§1`: some figures need a qualifier, and the citations resolve only off main.**
- "C2's median is 1,835": I measured 1,827.5 per attempt, 1,871.5 on first attempts and 1,818 on scored attempts. 1,835 is only the upper middle value.
- "R's median about 350" is B3's figure: 350 per attempt. R's arms range from 243 to 381; R overall is 331.
- "35 semantic: 21 lack a part and 13 read as another object": 21 + 13 = 34, with overlaps, and the 3 wrong-axis and 2 box-versus-cylinder items are unnamed.
- The voxel-survival figures depend on stage 1's offset `(0.503, 0.503, 0.003)`, and §5 item 3 does not name that offset.
- "S1" means both a stage 1b metric and `subcell_solids.md` step S1 in the same bullet.
- `stage1b_results.md` and `spikes/specgen1b_diag/` are not on main. Every §1 citation resolves only once #122 (and #109, which holds the test labels J0 needs) merges.

**EX-15, NIT. `§4 Its sources`: "Nothing else may enter the list" has no check.** No automatic step enforces `source`, so the claim that it "keeps the manifest from reaching beyond the prompt" is a hope. Only the labels (`beyond_prompt`) would show a violation.

## What I checked

These held:
- **R B3, C2 and S's H3 adoption:** R B3's C1 is 0.34 and its precision 0.58 (61/106) against `P_q` 0.8; C2's C1 is 0.89; H1 is +0.067 [−0.011, +0.146] and H2 +0.073 [−0.011, +0.157]; H3 was adopted on S only. Checked against `stage1b_results.md`.
- **C1 candidates and C0 on R:** C1 candidates go from 0.27 to 0.60; C0 stays between 0.41 and 0.46. Checked against the results table.
- **The diagnostic's counts:** 60 items, 48 with notes. Recounting `note_codes.json`: missing part 21, another object 13, placement 14, world types 4, axis 3, shape 2; 35 semantic. Placement per arm, B0 6 to B3 1, from the README.
- **Re-labelling:** 32 of 60 kept their label, and 48 of 60 kept yes against not-yes (recomputed from key and labels). The fact that all 60 started as not-yes is the basis of EX-2.
- **Voxel survival:** 36–78% overall; R 54.5–65.4% (rounds to 55–65); S 36.2–49.4%; C2 77.9%. Recomputed from `voxel_survival.json`; the method comes from `voxel_survival.py`, using stage 1's 4 m scene, its offset and the 0.1 m grid.
- **Token figures:** no local test attempt reached 4,096 (largest 1,407); the 10,082 maximum prompt is R B3's; the 16,384 context and 4,096 cap are in `arms.yaml`. Recomputed from the `runs/test*` JSONL files. C2's median is in EX-14.
- **Decoding:** temperature 0.7 with the other samplers off, seed 0 and thinking off (`arms.yaml`, `loop.request_body`). The retry formula is in EX-12.
- **`imagination.Budget`:** 500 kg, 3.0 m, 32 primitives.
- **The function list:** 16 entries (`instrument.yaml`). r1 allows at most 16 parts, and `rests_on` is a list (`pack_04.yaml`).
- **`plan_rest`'s contact rule:** `plan.py`.
- **The loop:** step order and stops (`check.py`), and the conversation that carries its history (`loop.py`).
- **O154:** its content matches §2 and §10; O100 is the basis of EX-3.
- **Roadmap:** the open items in §9 (B47's exemption of `serve.py`, five tests at 9–34 s) match the Off-the-path row.
- **Data the brief depends on:** the 934 test labels exist on `phase6/specgen1b-labels` and on the results branch's origin, but not on main.
- **Word budget:** 1,933 words.
- **Not checked:** Maxim (outside this lens), whether llama.cpp's thinking mode works for R on build 10621, and which between-arm correlation the plans will use.
