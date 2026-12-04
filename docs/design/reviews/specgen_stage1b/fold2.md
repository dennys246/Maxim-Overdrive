# Stage 1b brief, fold 2: the author's account of delta 1 (the last fold)

Delta 1's two reports (`delta1_wire.md`, `delta1_architecture.md`) read the brief at `cf532fb`. They set round 1's
statuses and found new contract blockers in text that fold 1 had added. So the owner accepted the stop rule on
2026-11-29: this fold takes in the contract findings, and no further paper round reads it. The mechanism findings
moved to `docs/plans/checklists.md`, "Spec generator stage 1b". The pre-registered plan and its code get a full review
round, and that round reads this fold. **Every status below is the author's proposal** (O25); the plan's review
sets them.

The two readers each numbered their findings from D1, so this account prefixes them: DW for Wire, DA for Architecture.

| Id | Fold | Proposed |
|---|---|---|
| DW1, DA6 (B1's retry after a plan fault) | §4 "Feedback": plan faults are fed back in every r1 arm, as part of H1, so B1 and B2 differ only in step 5. | fixed |
| DA1, DW4 (two meanings of "part") | §3: plan and primitive indices, both 0-based. A primitive index is the converted spec's part index. Step 5 feedback names both. | fixed |
| DW2, DA8 (check order; `floor`) | §4: read, convert, plan on converted geometry, the world, then step 5. Conversion's 300 cm refusal is a step 2 spec fault. `"floor"` is §8.4's base (§3). | fixed |
| DW3, DA2 (`outside_extent`) | §4: world outcomes are never fed back, in any stage 1b arm. A step 4 world outcome gets one sentence that names no code. The A3 rerun keeps stage 1's protocol exactly (§6). | fixed |
| DW5, A6 (first refusal or every fault) | §4: in steps 1 to 4 the first refusal ends the checks. Step 5 reports every fault, and S2 counts each one. | fixed |
| DW6, DA5 (the new rules' size; comparability) | §1 gives D6's numbers. §5 defines two composites, C0 (stage 1's) and C1, reported for every arm. The rule reads C1; drift reads C0. | fixed |
| DA3 (`subcell_solids.md` §11.2, §12; O97's relation) | O97 now amends O56 and says §12's spike row binds stage 1b. `subcell_solids.md` §11.2 and §12 now read stage 1b, a word-for-word swap that doesn't grow the document. Every arm says "may touch" (§6). | fixed |
| DA4 (the preview's revision) | §4 step 5: the pre-registration names the `subcell_solids.md` commit and the values it copies, and the run headers carry them. §8: verdicts are conditional, and the report rescores them once `src/` lands. The cross-check test is on the checklist. | fixed |
| DA6, H2's extra attempts | §2 and §4: H2 is the retry loop on step 5 faults together with its feedback, and the report counts the attempts it uses. | fixed |
| DA7 (one pack, fair arms) | §6: one common instruction text plus a declared delta per hypothesis. The same four example objects appear in every form, and the objective is the mean over the four B arms. | fixed |
| DW7 (the `format` key) | §3: B0 answers in r0 under stage 1b's loop. The A3 rerun is stage 1's schema exactly, and `format` appears only in r1. | fixed |
| W10 (the A3 rerun's keys) | §7: rerun keys carry `stage1-a3`, and labels are keyed by (label set, item id). | fixed |
| E3 (wording) | §1 now reads "some of the rest". | fixed |
| DW9 (thickness clause can't fire) | Dropped from step 5. | fixed |
| DW10 (the `function` list's home) | §3 and §7: the instrument holds the list, not the pack. | fixed |
| DW11 (cylinders past 300 cm) | §4 step 2: every primitive past 300 cm on any axis is refused, cylinders included. | fixed |
| DW12 (citation) | §4 cites §11.3 for the classes. | fixed |
| DA9 (what M1 means) | §5: M1 is v0's acceptance, not a rate a deployed loop would reach. | fixed |
| DA10 (O97's parenthesis) | O97 now cites §11.3 and §12 instead of paraphrasing them. | fixed |
| DA11 (the base the plan stands on) | §11: the pre-registration's base carries stage 1's labelled results. | fixed |
| W11 (labels format), W14 (grammar order), W16 (arm names), E14 and W15 (sentence texts), D6's cylinder approximation | Moved to the build checklist. | deferred (build step) |

The brief is 2,486 words, under the 2,500-word plan budget.
