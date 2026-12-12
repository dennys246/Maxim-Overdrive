# Stage 1c brief, round 1: the author's folds

Round 1 reviewed `stage1c_brief.md` at ad6ad9a on six lenses (`round1_*.md`). This file is the author's account of
each fold. The delta reviewers set each status from the tree (O25). The owner's rulings taken here are O156: D36 (3)
stands, T1's baseline is B3, the adoption rule is a one-sided 95% lower bound above zero at 80% power for Δ_min 0.10,
and latency is reported with no ceiling. J0's contract moved to its own brief, `stage1c_j0.md`, to keep the stage's
brief inside the 2,500-word plan budget.

| Finding | Author's fold | Status (reviewer) |
|---|---|---|
| AR-1, BF-1, WI-1 (item 3), TB (none): the view feeds back voxel survival, against D36 (3) | O156 (1): item 3 dropped; §1 and §5 say the view never states what the world holds | |
| DR-1, EX-1, DR-12: no adoption rule, α, power or futility | O156 (3), brief §7 "The rule"; α per test, the family uncontrolled and said | |
| DR-2: ±0.10 sizing gives about half the power at Δ_min | §7: sized for 80% power at Δ_min | |
| DR-3, EX-13: "stage 1b's ICC" is stage 1's and moot at m = 1; which pair | §7: the ICC dropped; the smallest adjacent-pair correlation on R, or the dev slice's | |
| EX-2, DR-5, AR-8, WI-9 (bar): 0.80 measures only not-yes stability; prevalence | `stage1c_j0.md` §3: κ on R's C1 candidates; the bar is a fresh 60-item owner retest; 0.80 not used | |
| EX-3, WI-9 (renderer): no renderer; O100 | `stage1c_j0.md` §1: the label page's own scene, captured headless at four views; a 20-render check | |
| DR-6: judge tuned on the validation labels; not replayable | `stage1c_j0.md` §2: frozen before labels; 100-item development part; one run; every reply recorded | |
| DR-7, EX-2 (20%): the audit has no consequence or blinding | `stage1c_j0.md` §4: blind, seeded, fallback to the owner in full | |
| TB-7: the judge's boundary | `stage1c_j0.md` §1: input fields, `judge-1` schema, unreadable replies, `hosted.py`'s ledger | |
| EX-10: J0's population isn't the one the judge labels | `stage1c_j0.md` §3: scored on R's C1 candidates | |
| WI-10: `diag-r/labels.jsonl` uses a set name its reader refuses | not folded here: J0 no longer reads `diag-r`; the file is on #122, read only by `draw_diag_r.py`'s widened reader | |
| EX-4, AR-4, WI-5: the manifest check changes M1 | §3, §4: the list check runs after step 5 and decides no M1 or C1 verdict; it only blocks a loop pass. T2 tests call and check together | |
| TB-1, WI-4, EX-5, EX-6 (list): no failure paths; two copies of the plan; `on` vs `rests_on`; names | §4: `parts-1` with r1's name pattern and `on` as 1–4 names; three refusal codes; 3 retries; a failed list fails M1 in every denominator; `r1p` and code-inserted parts | |
| AR-11, BF-5: "m1" collides with M1; "manifest" with Maxim's scene manifest | renamed: the parts list, `parts-1` | |
| TB-2, WI-6, EX-6 (loop): no scored-object or current-object rule; `done` has no format | §5: replace only if M1 holds with no more faults; the scored object is the current one; `done-1` | |
| TB-4: the loop could start from an M1 failure | §5: the loop runs only on a sample whose scored attempt passed M1 | |
| TB-3, BF-2, WI-1 (model text): model text fed back; stage 1b's fence dropped | §3 "The fences" (O57, stage 1b §4, the one exception); §5: re-serialized spec without `name` or `intent`, code-built round lines | |
| DR-10, WI-7: the view's order and contact rule | §5: a pure ordered function, tested under two hash seeds; step 5's contact rule; `view-1` | |
| AR-3: T3 depends on T2 | §2, §5: coverage reads r1's plan parts when T2 isn't adopted | |
| TB-5, EX-7, WI-8: the cap doesn't fit the context; the context is frozen | §6: the cap set from the dev slice; `engine-2` sized to the longest prompt plus the cap; both arms under it | |
| TB-6: no contract for thinking text | §6: kept apart, recorded, never parsed, fed back or shown; a dev-slice precondition | |
| DR-9: the engine replay check is dropped | §6: the new harness reproduces a stage 1b dev B3 run at stage 1b's configuration | |
| DR-4, EX-12, WI-8 (NIT): no seed schedule; "100k" | §3 and §7 "Seeds": disjoint ranges per role; pairing by prompt only | |
| WI-2, WI-3, WI-11: the key can't tell the arms or prompt sets apart; unnamed formats | §9: `specgen1c-run` v1 keyed by pipeline digest and prompt-set hash; `specgen1c-labels` v1; `specgen1c-panel` v1 | |
| DR-8, EX-9: one test set or several; the dev procedure | §7: one sealed set per test, spent at its decision, hash in the instrument; stage 1b's dev procedure by default | |
| AR-5, BF-4: no exit check; latency unweighed | O156 (4); §6 reports, §7 "The stage's exit"; T1's lengths go to OD-I12 | |
| AR-2: B3 overrides rule 3 | O156 (2); §2 says so | |
| AR-6: S1 has no roadmap step | §1, §10: said, and put to the owner | |
| AR-7, EX-8: T4's trigger has no measure | §2, §7: a required main reason per not-yes, owner's labels only; the quarter is the owner's trigger, not a bar | |
| AR-9: where a shipped mechanism lives | §9 last paragraph | |
| AR-10: T4 squeezed into this brief | §2: T4 gets its own document and review | |
| BF-3: O58 fences dropped; §10 reopens O58 uncited | §3 "The reference"; §10 names O58 | |
| EX-11, DR-11: the panel's selection; blinding | §7: strata except `impossible`; three chosen by the owner; a test's arms only after its labels close; no C2 | |
| WI-12, EX-14 (citations): cited files not on the base | this branch merges after #122, and takes #122's head before hand-off | |
| WI-13, EX-14 (figures): restatements; medians; 21 + 13 | §3 links `imagination.Budget`; §1's figures corrected (B3's median, about 1,830, the semantic count's overlap) | |
| EX-15, TB-8: `source` is not enforced | §4: recorded, not enforced | |
