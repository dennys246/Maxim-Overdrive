# Stage 1b brief, delta round 1: Wire integrity

Reviewed: the fold `7d85f2d..cf532fb` (`stage1b_brief.md`, O97, `fold1.md`), read at `cf532fb`. The worktree also
held staged, uncommitted edits to the brief, O97 and its index (items 3 and 5 marked ruled, "40 renders per
iteration"). They are not part of this round and were not reviewed; statuses below are read from `cf532fb`.

Cited rules checked against `docs/design/subcell_solids.md` §2.1, §2.2, §4.1, §4.2, §8.4, §11.2, §11.3, §12 and
D36, D37 at the same commit. Runs (read-only, the spike venv, `-I`, explicit `sys.path` to `src` and
`spikes/specgen`): `protocol.classify` on an r0 reply carrying `format`; the cm to µm exactness of `v / 100`; and a
60-line integer script (`<scratchpad>/d1w/ov.py`, not committed) applying §4.2's overlap and §8.4's base rule to the
last attempt of every M1 pass in stage 1's `runs/R-A3-dev.jsonl`, `S-A3-dev.jsonl` and `R-A2-dev.jsonl`.

## Summary

The fold settles most of round 1. The
citations to `subcell_solids.md` say what the brief relies on. But the new loop leaves B1's treatment undefined
(a plan fault fails M1 and forces a retry, yet only H2 arms get step 1 feedback), and the check order puts the plan
check before parsing and conversion, which it needs. Applying the cited rules to stage 1's own outputs shows a large
effect the brief never states: `parts_overlap` fires on 643 of R-A3's 1,125 dev M1 passes (57%) and 325 of S-A3's
683, so the A3 rerun, run "unchanged" with instructions that say parts "may touch or overlap", is held to a rule it
was told the opposite of. The minimum-thickness clause and the tolerances can't change any outcome on whole-centimetre
geometry. Statuses: 52 fixed, 1 deferred, 5 open. New: 1 BLOCKER (D1), 6 SHOULD-FIX (D2 to D7), 4 NIT (D9 to D12; D8 is unused).

## 1. Round 1 statuses

Read from the brief at `cf532fb`, not from `fold1.md`.

### Wire integrity (W)

| Id | Status | Reason |
|---|---|---|
| W1 | fixed | §4 step 1 is the one site, before conversion; plan faults fail M1 |
| W2 | open | (a), (c), (d), (e) answered. (b) is not: a step 1 fault in B1 fails M1 and continues the loop, but step 1 feedback exists only in H2 arms, so B1's retry message is undefined (D1) |
| W3 | fixed | §6: B0 comes from the same pack; the A3 rerun is the separate drift reference |
| W4 | fixed | §3: a stage 1b conversion strips `format`, `parts`, `part`; stage 1's `convert` unchanged. B0's route is new (D7) |
| W5 | fixed | §3: conversion refuses a far corner past 300 cm as `out_of_range`. Boxes only; cylinders' window is D11 |
| W6 | fixed | Index references; `plan_ref` covers out-of-range indices, duplicate names, self-rest. Names are never echoed, so the length-with-pattern caveat no longer carries a contract |
| W7 | fixed | §3: a part has no material; densities are stage 1's table; overlap is now a fault, so the double count is moot |
| W8 | fixed | B0 has no plan; step 1 doesn't apply, step 3 does |
| W9 | fixed | `pack.yaml` with `version: 1`, hash in header and sample; the instrument is frozen outside the pack |
| W10 | open | Fixed for B arms (the key has the pack hash). Not for the A3 rerun: it has no pack and reuses stage 1's A3 dev keys, and §8 relabels "the same per-iteration mix's A3 samples", which `score.py::read_labels` refuses as labelled twice |
| W11 | open | Versions and the `failures` field and vocabulary are named. The labelling page's output format and the reader that refuses an unknown `failures` value still have no owner section. Mechanism: may move to the build step that writes the page |
| W12 | fixed | Header says the labelled numbers land with `phase6/specgen-labels`, not yet on main; test prompts carry `family` and stage 1's fields |
| W13 | fixed | §6: C2's schema route and header fields; it reads in no rule, so M1 comparability doesn't decide anything |
| W14 | fixed | §3: key order is contract, checked at the build step |
| W15 | fixed | §4: a fixed sentence per code with the index, every fault in one message; bounded, no model text |
| W16 | deferred | Mechanism: arm names hard-coded in stage 1's code. Trigger: the build step that writes `spikes/specgen1b/` (stage 1's code stays read-only, so the new module must carry B0 to B3 and C2 itself) |

### Architecture (A)

| Id | Status | Reason |
|---|---|---|
| A1 | fixed | Plan faults are one site and fail M1; the asymmetry with B0 is now stated by construction |
| A2 | fixed | §6: all four B arms tuned together from one pack |
| A3 | fixed | §4 step 3 runs on `too_small`-only refusals; S1 counts every M1 pass |
| A4 | fixed | O97 rules the upcoming spec rules; the spike implements `subcell_solids.md`'s codes and `src/` replaces it, so no second support rule; wall-mounted prompts are out |
| A5 | fixed | §4: the scored attempt |
| A6 | open | "The first refusal ends the attempt's checks" and "each fault in an attempt is fed back" (S2 counts per code) still disagree within step 3 (D5) |
| A7 | fixed | Contact and the base are §4.1 and §8.4's, whose "part" is each primitive |
| A8 | fixed | §7: checks, tolerances, scorer frozen and outside the pack (the `function` list's double home is D10) |
| A9 | fixed | §3: a part has no material |
| A10 | fixed | §8: adjacent pairs, H3 on M1 overall, Bonferroni |
| A11 | fixed | §10: decomposition's brief adds a new reply format |
| A12 | fixed | O97 filed; C2 in §6 and §8 |
| A13 | fixed | Citation flagged as not on main; code in `spikes/specgen1b/` |
| A14 | fixed | Sentence removed |
| A15 | fixed | `upside_down` removed |
| A16 | fixed | r1, distinct from spec v1 |
| A17 | fixed | Rule 1 is "any B arm", Bonferroni over four lower bounds |

### Executor (E)

| Id | Status | Reason |
|---|---|---|
| E1 | fixed | As A3 |
| E2 | fixed | The header names the branch the numbers land with |
| E3 | open | §1: "most of the rest are detached parts that each stand on the floor (E3)". E3 says "some are grounded but detached" and "others have face contact the owner still read as floating"; "most" is not in the source. NIT-sized |
| E4 | fixed | 13 to 20 of the 86 |
| E5 | fixed | §1 no longer asserts the cause |
| E6 | fixed | Three example forms |
| E7 | fixed | Pairs per hypothesis |
| E8 | fixed | C2 in §6 and §8 |
| E9 | fixed | As W1, W6 |
| E10 | fixed | As W5 |
| E11 | fixed | Target is the owner's; ρ measured at pre-registration |
| E12 | fixed | Ten themes |
| E13 | fixed | r050's line removed |
| E14 | fixed | Fixed sentences are new contract, not stage 1's |
| E15 | fixed | Removed |
| E16 | fixed | 44 h for four arms |
| E17 | fixed | 38 of 150 |
| E18 | fixed | Removed |
| E19 | fixed | No "stage 1's B0" remains |

### Bio-faithful (SF, N)

| Id | Status | Reason |
|---|---|---|
| SF-1 | fixed | §4: never a `RefusalCode`, `agent_text` or anything an NPC reads; "adopt" means into the loop |
| SF-2 | fixed | Codes are `subcell_solids.md`'s by citation; `function` is not `role` |
| SF-3 | fixed | O58 cited; C2 can't meet rule 1; outputs never examples or training data |
| N-1 | fixed | §11 routes H1 to O57 |
| N-2 | fixed | §10 |
| N-3 | fixed | O97 |

## 2. The citations

- **§4.1** defines contact (separation ≤ `contact_tolerance_um`, overlap above it along each face axis): area
  contact, as §1 and E3 need. **§4.2** makes within-spec overlap or containment `parts_overlap` and says it changes
  v0. **§8.4** defines the base (every part whose lowest point is within the tolerance of the spec's lowest point)
  and `parts_disconnected`, in the spec's own frame. **§11.3** owns all three as spec faults, fed back with the
  part's index. **D37 (1)** is the 3 mm minimum. All say what the brief relies on.
- **Units.** The thresholds are integer µm (§2.1, §11.1). Whole centimetres through `v / 100` and §2.1's
  rint(v · 10⁶) give exactly v · 10⁴ µm for every v in 0 to 600 (verified). So "authored geometry in metres" is
  exact, but the brief should say the judging is in µm, as §2.1 requires of "the scorer".
- **They are inert or near-inert on r0.** Every authored edge is 0 or ≥ 1 cm (10,000 µm), so the 1 mm tolerance
  never decides a box contact, and the 3 mm thickness clause can't fire (D9). What does bite is §4.2 (D6).
- **Where the brief departs from them** without saying so: §11.2 line 428 and §12's row "The spec generator spike's
  stage 2 design" give v1 scoring to stage 2 and list what it changes, including "the A3 loop feeds back spec faults
  only" and "the scene places at z = 0". O97 moves v1's rules to stage 1b; the owner section wasn't updated, and the
  brief keeps A3's feedback of a world outcome (D3) and stage 1's z offset of 0.003 m.

## 3. New findings

### BLOCKER

**D1. `stage1b_brief.md` §4 "The loop" and "Feedback", §6 B1: B1's retry after a plan fault has no message.**
Contract. Step 1 faults fail M1 (§4 step 1). In B1 (no H2) an attempt passes when it passes M1, so a `plan_ref` or
`plan_rest` attempt doesn't pass and the loop continues. But "A spec fault from steps 1 and 3 is fed back in H2
arms"; step 2's faults are fed back as A3's, through `feedback_template`'s `{agent_text}`, which a plan fault doesn't
have. Failure scenario: B1 on R, attempt 0 has `plan_rest` on part 2. One build sends the fixed sentence for
`plan_rest` (B1 now has half of H2, and H2 = B2 − B1 shrinks by whatever plan feedback buys); another sends a bare
retry with no fault named; a third ends the loop and scores attempt 0, an M1 failure. B1 reads differently under
each, and it is both H1's later arm and H2's earlier one, so §8 rule 2's two pairs depend on a choice the brief
doesn't make.

### SHOULD-FIX

**D2. `stage1b_brief.md` §4 steps 1 and 2, §3 "Conversion": the one check order isn't one.** Contract. (a) Step 1
runs first, but truncation and the parse are in step 2 (and the parse isn't listed at all); a truncated or unparsed
reply has no plan to check. (b) Step 1 is "before conversion", yet `plan_rest` needs contact "as step 3 defines
it", on geometry in µm, which for H3 boxes exists only after `at + size` is converted. (c) Conversion's
`out_of_range` (far corner past 300 cm) sits in no step: its M1 class is implied, but whether it is fed back as a
step 2 fault (`agent_text`) or as a spec fault with an index (§11.3 classes `out_of_range` as one) is not said, and
B3 against B2 is read on M1. (d) `plan_rest`'s `"floor"` has no definition in the cited rules: §8.4 defines the base
(the spec's lowest point), `arms.yaml`'s instructions define the floor as z = 0. They differ when an object's lowest
point is above 0: 10 of R-A3's 1,125 dev M1 passes and 1 of S-A3's 683 (verified), each an M1 verdict in B1 to B3.
Failure scenario: two builds of the spike put conversion on either side of the plan check and give B3 different M1.

**D3. `stage1b_brief.md` §4 "Feedback": `outside_extent` is both never fed back and fed back.** Contract. The
sentence lists `outside_extent` as a world outcome that is never fed back, then says step 2's faults are fed back
"as in stage 1's A3". Stage 1's A3 feeds the scorer's bounds refusal back as `agent_text` `outside_extent`
(`arms.yaml::protocol.a3_scorer_refusals`, `protocol.classify`). D36 (3) and `subcell_solids.md` §12's row say a
generator is fed spec faults only. Failure scenario: an R reply in B2 puts a cylinder at centre 290, radius 70;
one build feeds back `outside_extent`, one feeds nothing and the retry is undefined as in D1. The same §12 row and
§11.2 still give v1 scoring to stage 2: the owner section needs O97's change, or the brief must say which of the
row's four changes it adopts.

**D4. `stage1b_brief.md` §3, §4 "Feedback": "the part's index" names two things.** Contract. In r1 a part is a plan
entry owning several primitives; in `subcell_solids.md` §4.2, §8.4 and §11.3 a part is each primitive. Step 3 runs on
the converted r0 spec, after `part` is stripped (§3), so its faults carry a primitive index. Unstated: whether H2
feeds back the primitive's index, maps it to the r1 part (two overlapping boxes of one leg would read "part 3
overlaps part 3"), or both; and whether indices are 0- or 1-based, which the model must read the same way as the
schema it writes. Failure scenario: the pack's sentence says "part 4" meaning primitive 4 while the reply's part 4 is
a shelf; the model edits the wrong part and H2 reads as weaker than it is.

**D5. `stage1b_brief.md` §4 opening and "The loop", §5 S2: first refusal or every fault, within step 3.** Contract
(A6 open). "The first refusal ends the attempt's checks" means a `parts_overlap` spec is never checked for
`parts_disconnected`; "each fault in an attempt is fed back, in check order" and S2's "counts per code" mean it is.
With overlap at 57% of R-A3's M1 passes (D6), the reading decides most of S2 and most H2 messages. Failure scenario:
under the first reading S2 sees `parts_disconnected` only on the specs without overlap; under the second, on all
(137 of R-A3's 1,125 in D6's count), so the mix measures the order, not the faults.

**D6. `stage1b_brief.md` §4 step 3, §5, §6 "Stage 1's A3 is rerun once, unchanged": the new rules' size is
unstated, and the drift reference is held to a rule it was told the opposite of.** Contract. Applying §4.2 and §8.4
to the last attempt of every dev M1 pass (verified with the script above; cylinders approximated):

| Run | M1 passes | `parts_overlap` | `parts_disconnected` (area contact, §8.4 base) | either |
|---|---|---|---|---|
| R-A3 dev | 1,125 | 643 (57%) | 137 (12%) | 713 (63%) |
| S-A3 dev | 683 | 325 (48%) | 30 (4%) | 345 (51%) |
| R-A2 dev | 814 | 453 (56%) | 109 (13%) | 514 (63%) |

The A3 rerun keeps `arms.yaml`'s "Primitives may touch or overlap", yet "r0 arms get step 3 too" and §5 makes a step
3 fault not good. So the rerun's good-spec rate falls by construction, and it no longer measures drift against
stage 1's A3 on stage 1's composite. The brief says neither which composite the rerun is read on nor that "good"
here is not stage 1's (§5 says "Stage 1's metrics apply unchanged" two lines above the redefinition). §1's rates
were measured on the old composite, so the gap to P is larger than §1 shows. Failure scenario: the rerun's good-spec rate drops from 0.167 to under half
of it, and the report reads it as model drift.

**D7. `stage1b_brief.md` §3 "Every reply carries `format`", §6: B0's and the rerun's replies.** Contract. `arms.yaml`'s
schema has `additionalProperties: false` without `format`, so the "unchanged" A3 rerun can't carry it. A B0 r0 reply
with `format` sent through stage 1's `protocol.convert` is refused `unknown_field` (verified: `classify` on a valid
stool with `"format": "r0"` gives `refused, unknown_field`; without it, `accepted`). §3 says only that stage 1b's
conversion strips `format` "and hands `place` an r0 spec", in a sentence about r1. Failure scenario: B0 routed
through stage 1's `convert` fails M1 on every attempt, and H1 = B1 − B0 is huge.

### NIT

**D9. `stage1b_brief.md` §4 step 3, "`out_of_range`'s thickness clause (D37 (1))".** It can't fire on r0: the
thinnest authored dimension is ≥ 1 cm (10,000 µm) whenever step 2 accepts, and zero or inverted extents are already
step 2's `out_of_range`. The same code then has two feedback channels (step 2's `agent_text`, step 3's sentence and
index). Mechanism.

**D10. `stage1b_brief.md` §3 and §7: the `function` list is "fixed at pre-registration" and also carried in each
pack.** Nothing says packs must carry the same list or what refuses one that doesn't. Mechanism.

**D11. `stage1b_brief.md` §3 conversion: only boxes lose the 301 to 349 cm window.** A cylinder's centre plus radius
still reaches 450 cm, accepted between 300 and 349 (round 1, W5). Stage 1's gap, unrecorded here.

**D12. `stage1b_brief.md` §4 "Feedback", "(D36 (3))".** "The part's index" is §11.3's text; D36 (3) gives the classes
and "never world outcomes". Cite §11.3.

## 4. Checked and sound

r1's index references (bounded by the grammar, then `plan_ref`); `at + size` in integers before `v / 100`; the
scored attempt, which for the A3 rerun equals stage 1's "last"; step 3 on authored geometry in the spec frame (§2.1);
S1's denominator; the pack-keyed sample for B arms; C2's fences (O58, O97).

Contract findings: D1 to D7, W2, W10, A6. Mechanism: D9, D10, W11, W16. Text: D11, D12, E3.
