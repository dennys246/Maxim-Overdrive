# Stage 1c brief, round 1: the author's folds

Round 1 reviewed `stage1c_brief.md` at ad6ad9a on six lenses (`round1_*.md`). This file is the author's account of
each fold. The delta-1 reviewers set each status from the tree at 5a7de34 (O25), copied here from `delta1_*.md`, which
hold the evidence. The owner's rulings taken here are O156: D36 (3)
stands, T1's baseline is B3, the adoption rule is a one-sided 95% lower bound above zero at 80% power for Δ_min 0.10,
and latency is reported with no ceiling. J0's contract moved to its own brief, `stage1c_j0.md`, to keep the stage's
brief inside the 2,500-word plan budget.

| Finding | Author's fold | Status (reviewer) |
|---|---|---|
| AR-1, BF-1, WI-1 (item 3), TB (none): the view feeds back voxel survival, against D36 (3) | O156 (1): item 3 dropped; §1 and §5 say the view never states what the world holds | AR-1 fixed; BF-1 fixed; WI-1 fixed |
| DR-1, EX-1, DR-12: no adoption rule, α, power or futility | O156 (3), brief §7 "The rule"; α per test, the family uncontrolled and said | DR-1 fixed in part; EX-1 fixed; DR-12 fixed |
| DR-2: ±0.10 sizing gives about half the power at Δ_min | §7: sized for 80% power at Δ_min | DR-2 fixed |
| DR-3, EX-13: "stage 1b's ICC" is stage 1's and moot at m = 1; which pair | §7: the ICC dropped; the smallest adjacent-pair correlation on R, or the dev slice's | DR-3 fixed in part; EX-13 fixed |
| EX-2, DR-5, AR-8, WI-9 (bar): 0.80 measures only not-yes stability; prevalence | `stage1c_j0.md` §3: κ on R's C1 candidates; the bar is a fresh 60-item owner retest; 0.80 not used | EX-2 fixed; DR-5 fixed in part; AR-8 fixed; WI-9 fixed in part |
| EX-3, WI-9 (renderer): no renderer; O100 | `stage1c_j0.md` §1: the label page's own scene, captured headless at four views; a 20-render check | EX-3 fixed; WI-9 fixed in part |
| DR-6: judge tuned on the validation labels; not replayable | `stage1c_j0.md` §2: frozen before labels; 100-item development part; one run; every reply recorded | DR-6 fixed in part |
| DR-7, EX-2 (20%): the audit has no consequence or blinding | `stage1c_j0.md` §4: blind, seeded, fallback to the owner in full | DR-7 fixed; EX-2 fixed |
| TB-7: the judge's boundary | `stage1c_j0.md` §1: input fields, `judge-1` schema, unreadable replies, `hosted.py`'s ledger | TB-7 fixed |
| EX-10: J0's population isn't the one the judge labels | `stage1c_j0.md` §3: scored on R's C1 candidates | EX-10 fixed |
| WI-10: `diag-r/labels.jsonl` uses a set name its reader refuses | not folded here: J0 no longer reads `diag-r`; the file is on #122, read only by `draw_diag_r.py`'s widened reader | WI-10 rejected (moot here; residual on #122) |
| EX-4, AR-4, WI-5: the manifest check changes M1 | §3, §4: the list check runs after step 5 and decides no M1 or C1 verdict; it only blocks a loop pass. T2 tests call and check together | EX-4 fixed; AR-4 fixed in part; WI-5 fixed |
| TB-1, WI-4, EX-5, EX-6 (list): no failure paths; two copies of the plan; `on` vs `rests_on`; names | §4: `parts-1` with r1's name pattern and `on` as 1–4 names; three refusal codes; 3 retries; a failed list fails M1 in every denominator; `r1p` and code-inserted parts | TB-1 fixed; WI-4 fixed; EX-5 fixed; EX-6 fixed in part |
| AR-11, BF-5: "m1" collides with M1; "manifest" with Maxim's scene manifest | renamed: the parts list, `parts-1` | AR-11 fixed; BF-5 fixed in part |
| TB-2, WI-6, EX-6 (loop): no scored-object or current-object rule; `done` has no format | §5: replace only if M1 holds with no more faults; the scored object is the current one; `done-1` | TB-2 fixed in part; WI-6 fixed in part; EX-6 fixed in part |
| TB-4: the loop could start from an M1 failure | §5: the loop runs only on a sample whose scored attempt passed M1 | TB-4 fixed |
| TB-3, BF-2, WI-1 (model text): model text fed back; stage 1b's fence dropped | §3 "The fences" (O57, stage 1b §4, the one exception); §5: re-serialized spec without `name` or `intent`, code-built round lines | TB-3 fixed; BF-2 fixed; WI-1 fixed |
| DR-10, WI-7: the view's order and contact rule | §5: a pure ordered function, tested under two hash seeds; step 5's contact rule; `view-1` | DR-10 fixed; WI-7 fixed in part |
| AR-3: T3 depends on T2 | §2, §5: coverage reads r1's plan parts when T2 isn't adopted | AR-3 fixed |
| TB-5, EX-7, WI-8: the cap doesn't fit the context; the context is frozen | §6: the cap set from the dev slice; `engine-2` sized to the longest prompt plus the cap; both arms under it | TB-5 fixed in part; EX-7 fixed; WI-8 fixed |
| TB-6: no contract for thinking text | §6: kept apart, recorded, never parsed, fed back or shown; a dev-slice precondition | TB-6 fixed |
| DR-9: the engine replay check is dropped | §6: the new harness reproduces a stage 1b dev B3 run at stage 1b's configuration | DR-9 fixed in part |
| DR-4, EX-12, WI-8 (NIT): no seed schedule; "100k" | §3 and §7 "Seeds": disjoint ranges per role; pairing by prompt only | DR-4 fixed; EX-12 fixed; WI-8 fixed |
| WI-2, WI-3, WI-11: the key can't tell the arms or prompt sets apart; unnamed formats | §9: `specgen1c-run` v1 keyed by pipeline digest and prompt-set hash; `specgen1c-labels` v1; `specgen1c-panel` v1 | WI-2 fixed; WI-3 fixed; WI-11 fixed in part |
| DR-8, EX-9: one test set or several; the dev procedure | §7: one sealed set per test, spent at its decision, hash in the instrument; stage 1b's dev procedure by default | DR-8 fixed; EX-9 fixed |
| AR-5, BF-4: no exit check; latency unweighed | O156 (4); §6 reports, §7 "The stage's exit"; T1's lengths go to OD-I12 | AR-5 fixed in part; BF-4 fixed |
| AR-2: B3 overrides rule 3 | O156 (2); §2 says so | AR-2 fixed |
| AR-6: S1 has no roadmap step | §1, §10: said, and put to the owner | AR-6 fixed |
| AR-7, EX-8: T4's trigger has no measure | §2, §7: a required main reason per not-yes, owner's labels only; the quarter is the owner's trigger, not a bar | AR-7 fixed; EX-8 fixed |
| AR-9: where a shipped mechanism lives | §9 last paragraph | AR-9 fixed |
| AR-10: T4 squeezed into this brief | §2: T4 gets its own document and review | AR-10 fixed |
| BF-3: O58 fences dropped; §10 reopens O58 uncited | §3 "The reference"; §10 names O58 | BF-3 fixed |
| EX-11, DR-11: the panel's selection; blinding | §7: strata except `impossible`; three chosen by the owner; a test's arms only after its labels close; no C2 | EX-11 fixed; DR-11 fixed |
| WI-12, EX-14 (citations): cited files not on the base | this branch merges after #122, and takes #122's head before hand-off | WI-12 fixed; EX-14 fixed |
| WI-13, EX-14 (figures): restatements; medians; 21 + 13 | §3 links `imagination.Budget`; §1's figures corrected (B3's median, about 1,830, the semantic count's overlap) | WI-13 fixed in part; EX-14 fixed |
| EX-15, TB-8: `source` is not enforced | §4: recorded, not enforced | EX-15 fixed; TB-8 fixed |

## Delta 1's findings and the author's folds

Delta 1 (`delta1_executor_wire.md`, `delta1_architecture_biofaithful.md`, `delta1_trust_determinism.md`) found no
BLOCKER. The owner ruled J0's margin (O156 (5)). The author's folds, whose status no reviewer has set:

| Finding | Author's fold |
|---|---|
| Exec NF-1, Trust NF-1: the replacement rule can lower C1 candidates (M2; a summed fault count) | §5: no M2 flag the current object lacks, and step 5 and list faults counted separately |
| Exec NF-2, Arch NEW-3, NEW-4: §3 contradicts §4; the list check's `on` clause can't fire | §3: the list reaches M1 through its refusals and step 3; §4: the check is `count` only (`parts_count`), codes in stage 1c's `feedback.yaml` |
| Exec NF-3, Trust NF-4, Arch NEW-7: J0's bar fails a judge as good as the owner | `stage1c_j0.md` §3: non-inferiority on κ_judge − κ_owner by a bootstrap over both, margin 0.10 (O156 (5)); proportional retest draw |
| Exec NF-4, Arch NEW-1: the grid's occupancy; `view-1` names two texts | §5 item 4: any positive overlap marks a cell, nearest the viewer then lowest index; `view-1a` without item 4 |
| Exec NF-5, Trust NF-2: the two looks and the 95% bound | §7 "The rule": normal interval; one interim at half; Lan–DeMets O'Brien–Fleming; non-binding futility; the author's additions marked apart from O156 (3) |
| Trust NF-3: the dev slice's correlation is undefined | §7: r = 0.41 (B0–B1 labelled C1), the dev clause dropped |
| Trust NF-5, Exec NF-12: the context sized for T1 only | §6: each test's arms under one engine configuration sized on its dev slice |
| Trust NF-6: J0's freeze order contradicts itself | `stage1c_j0.md` §2: two freezes |
| Trust NF-7: the audit can't catch arm-dependent judge error; whose label counts | `stage1c_j0.md` §4: the owner's label is scored on the audit; a per-arm yes-rate check |
| Exec NF-6: the round's object form and reply format | §5: the arm's form; `r1p` under T2 |
| Exec NF-7, Trust NF-8: do rounds retry; "five lines" | §5, §7: one call per round, never retried; one line per earlier round |
| Exec NF-8: `hosted.py` is text-only and prices by characters | `stage1c_j0.md` §1: a new caller module, images priced by the provider's image-token rule |
| Exec NF-9, Trust NF-9: `reason` on a yes; `not_yes` spelling; unreadable in κ | `stage1c_j0.md` §1, §3; brief §9 uses `not_yes` |
| Exec NF-10: the history-line example names a code | §5: lines name no code |
| Exec NF-11: "the same 30 keys" | §7: prompt and seed pairs |
| Exec EX-11 residual: who picks the panel's other prompts | §7: drawn by a seed in the instrument |
| Exec WI-9 residual: κ 0.04 uncited | `stage1c_j0.md` preamble |
| Exec WI-13 residual, contract table: restatements (Budget's 32; retry rule; J0 fallback in two places; T4 trigger in three; J0 cap in two) | §4 links Budget; §3 links `protocol.retry_seed`; brief §8 links J0; the trigger stays in brief §7 only; J0's cap in J0 §5 only |
| Arch NEW-2: "four of the six lenses" | O156: three, named. The author had told the owner four, too, and corrected it |
| Arch NEW-5: the no-examples rule is O97's | §3: (O58, O97) |
| Arch NEW-6: T4's trigger on a small count | §7: the adopted arm's (or baseline's) owner labels, with the count and its interval |
| Arch AR-5 residual: tests under both hosted-caller answers | §10: T1 to T4 stand under either answer |
| Arch BF-5 residual: Maxim's list-then-design sites uncited | not folded: a NIT for the Phase 6 design (the reviewer's own suggestion) |
| Trust DR-9 residual: no replay under `engine-2` or thinking | not folded: a NIT; records allow a rescore without a rerun (the reviewer's reading) |
| Exec WI-10: `diag-r` labels under a set name the reader refuses | not folded here: J0 no longer reads them; residual for #122's session |

The rounds stop here (CLAUDE.md, "Review finds; it doesn't design"): delta 1 found no blocker, and its should-fixes
are folded above for the owner's review rather than a second paper round.
