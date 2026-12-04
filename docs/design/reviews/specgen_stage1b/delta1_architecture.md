# Stage 1b brief, delta 1: Architecture

Reviewed: the fold `7d85f2d..cf532fb` (`stage1b_brief.md`, O97, `fold1.md`), read against the brief at `cf532fb`,
`subcell_solids.md` §2.1, §3.2, §4.1, §4.2, §8.1 to §8.4, §11.2, §11.3 and §12, O56, O58, `records_layout.md`
("Decisions") and `spikes/specgen/arms.yaml`. Statuses are set from the tree, not from `fold1.md`. Staged, uncommitted edits
to the brief and O97 (items 3 and 5) are outside this delta and weren't reviewed.

## Summary

O97 turns round 1's worst architectural problem into a sound one: stage 1b now previews the spec faults
`subcell_solids.md` §11.3 owns, instead of inventing a rival support rule, and after S1 `place` itself emits them.
Step 3 cites §4.1, §4.2 and §8.4 and restates none of their laws. The single check order, the scored-attempt rule
and the shared pack close A1, A3, A5 and most of A2. What remains lies in the seams: "part" means two things (D1),
step 2 feeds back a world outcome the brief forbids (D2), the owner design still gives v1 scoring to stage 2 (D3),
the preview pins no revision (D4), and the composite's change against stage 1 is unstated (D5).

Counts: 22 of 23 round 1 findings fixed, 1 open (A6). New findings: 1 BLOCKER, 6 SHOULD-FIX, 4 NIT.

## Round 1 statuses (Architecture and Bio-faithful)

| Id | Status | Reason, read from the tree at `cf532fb` |
|---|---|---|
| A1 | fixed | §4 step 1 runs `plan_ref` before conversion, and it fails M1. That is one site and one class. B0 meets no step 1 because it has no plan. The leftover, what B1's retry carries after a step 1 fault, is new finding D6 |
| A2 | fixed | §6: every B arm, B0 included, comes from one pack that is revised together, and the A3 rerun is a separate drift reference. A residual is new finding D7 |
| A3 | fixed | §4 step 3 runs also when `place` refused only `too_small`. §5's S1 denominator is every M1 pass. §4's pass rule continues the loop on a step 3 fault in H2 arms |
| A4 | fixed | O97 and §4 step 3 replace the provisional rule with `subcell_solids.md`'s own spec faults. Wall-mounted prompts are excluded (§7, §10). Residual drift is new finding D4 |
| A5 | fixed | §4: "first that passes; else the last that passed M1; else the last" |
| A6 | open | §4 opens with "The first refusal ends the attempt's checks" and ends with "Each fault in an attempt is fed back, in check order, in one message". Under the first rule an attempt has one fault, so S2's "counts per code" is again set by the order. Whether `plan_ref` stops `plan_rest`, and `parts_overlap` stops `parts_disconnected`, is unstated. Step 3's own exception for `too_small` shows that the opener is meant literally |
| A7 | fixed | Contact is §4.1's and connectivity §8.4's, by citation. The world's parts are primitives, so connectivity is judged per primitive. This depends on D1 being resolved |
| A8 | fixed | §7: the checks, the tolerances and the scorer are frozen at pre-registration and kept out of the pack. `function` is fixed at pre-registration, and nothing checks it any more |
| A9 | fixed | §3: "A part has no material; its primitives carry it" |
| A10 | fixed | §8 rule 2 reads each hypothesis on its adjacent pair, so H3 is conditional on H1 and H2 by construction. H3 is read on M1 overall |
| A11 | fixed | §3 adds a `format` field, and §10 says decomposition adds a new reply format |
| A12 | fixed | O97 records the rulings. C2 is in §6 and §8 and runs only at the final test |
| A13 | fixed | `spikes/specgen1b/` is new, and stage 1's `protocol.convert` is unchanged (§3, §11). The premise residual is NIT D11 |
| A14 | fixed | The "only law" sentence is gone |
| A15 | fixed | `upside_down` is gone |
| A16 | fixed | The reply format is r1, explicitly distinguished from spec v1 (§3) |
| A17 | fixed | §8: rule 1's four lower bounds are Bonferroni-adjusted, with no "best arm" selection |
| SF-1 | fixed | §4 "Feedback": the findings live only in the generator's loop, never in a `RefusalCode`, `agent_text` or anything an NPC reads, and "adopt" means into that loop |
| SF-2 | fixed | The codes are now the world's own (`parts_overlap`, `parts_disconnected`, `out_of_range`) with the world's laws by citation. `loose`, `unstable` and `role` are gone, and `function` is declared not to be `role` |
| SF-3 | fixed | §6: C2 "can't meet rule 1 (O58)", and its outputs never become examples, prompts or training data. It isn't in rule 2's pairs. O97 cites O58 |
| N-1 | fixed | §11 routes a positive H1 result to O57's deferred question |
| N-2 | fixed | §10: decomposition's brief says whose budget its calls spend |
| N-3 | fixed | O97 exists. Its relation to O56 is new finding D3 |

## New findings

### BLOCKER

**D1. `stage1b_brief.md` §3 ("Parts are referred to by index") and §4 ("Feedback… the part's index (D36 (3))",
step 3): "part" names two different things, and the feedback contract uses it for both. Contract.**
Defect: in r1 a part is a group of primitives (`parts[]`, referenced by `"part": index`). In the world's v1 spec,
which step 3 applies, a part is one primitive (`subcell_solids.md` §11.2: `{version, name, parts}` with each part a
box or a cylinder). §4.2's `parts_overlap` is "two of one spec's parts", §8.4's base and `parts_disconnected` are
per part, and D36 (3)'s "part's index" is "a number the world writes", which means the primitive's index in the
converted spec. The brief's feedback rule is "its code, a fixed sentence per code and the part's index", and it
cites D36 (3). It never says which index space step 3's faults use, or how a world part maps to an r1 part.
Failure scenarios:
- An R reply under B2 has part 2 `leg` built from primitives 5 and 6, which overlap where they join. Step 3 reports
  `parts_overlap` at world parts 5 and 6, which sit inside one r1 part. If the feedback says "part 5", the model
  reads it as r1 part 5 (say the `top`) and edits the wrong thing. If the builder maps back to r1 part 2, the
  message says that a part overlaps itself.
- Primitive 6 floats while primitive 5 stands. `parts_disconnected` names world part 6. `plan_rest` for r1 part 2
  passes, because one of its primitives makes contact.

H2 is the treatment this stage measures, so a feedback channel whose index is ambiguous leaves B2 and B3 undefined.
S2's per-part reading is ambiguous too.
Fix (unverified): name the two index spaces apart in §3 (say "plan part" and "primitive"). State that step 3's
faults carry the primitive's index in the converted spec, and whether the feedback sentence also names the plan part
that primitive belongs to. Both are numbers the generator writes, so D36 (3) holds either way.

### SHOULD-FIX

**D2. `stage1b_brief.md` §4 ("Faults from step 2 are fed back as in stage 1's A3" against "never a world outcome
(`too_small`, `outside_extent`)"): the brief feeds back `outside_extent` and forbids it in the same section.
Contract.**
Defect: stage 1's A3 never feeds back only `too_small` (`arms.yaml::a3_never_fed_back`). It maps the scorer's
outside-world refusal to `outside_extent` (`a3_scorer_refusals`) and feeds that back. Step 2 is fed back "as in
stage 1's A3", so every arm feeds back `outside_extent`. §11.3 classes `outside_extent` as a world outcome, D36 (3)
says a generator is never fed one, and §12's spike row says "the A3 loop feeds back spec faults only". The
parenthesis in §4 scopes the ban to steps 1 and 3, but O97 adopts D36 (3) for the stage without that scope.
Failure scenario: the builder follows A3, and H2 arms feed back a world outcome while the brief claims to follow
D36 (3). Or the builder follows D36 (3), and B0 is no longer "stage 1's order", so the A3 rerun and B0 differ in
their step 2 feedback, which nothing records.
Fix (unverified): state which of the two holds for step 2. If `outside_extent` stays fed back, note it as a
departure from D36 (3) that O97 covers.

**D3. `subcell_solids.md` §11.2 and §12 (the spike row), and O97's front matter: the owner design still assigns v1
scoring to stage 2, and O97 doesn't mark the record it refines. Contract (records).**
Defect: §11.2 says "Stage 1 is scored under v0, as frozen, and v1 scoring is stage 2's (§12)". §12's revision row is
addressed to "the spec generator spike's stage 2 design". It lists four edits: "may touch or overlap" becomes "may
touch", M2's connectivity becomes §8.4's, the scene places at z = 0, and the A3 loop feeds back spec faults only.
O97 moves v1 scoring to stage 1b, and neither the brief nor O97 says that §12's row now binds stage 1b. The brief's
§4 picks up two of the four edits (§8.4, spec faults) but not the instruction change. `arms.yaml`'s B0 instructions
still say "Primitives may touch or overlap" (line 110), so B0 and the A3 rerun are told that overlap is allowed and
are then judged by `parts_overlap`.
Separately, O97 says it "refines O56's 'no hosted model'", but its front matter has no `amends: [O56]`
(`records_layout.md`, "Decisions": relations are held by the later ruling, and status is derived from them). The
generated index therefore shows O56 as plainly `live`.
Failure scenario: a reader of O56 or `subcell_solids.md` §11.2 concludes that stage 1b can't use a hosted model or
v1's rules. And B0 loses composite points to `parts_overlap` for following its own instruction, which deflates
B0's baseline: H1's Δ (B1 − B0) picks up an instruction effect.
Fix (unverified): add `amends: [O56]` to O97, and have O97 or the brief name `subcell_solids.md` §12's spike row as
binding on stage 1b. Whether the pack removes "or overlap" from every arm is then an explicit choice. The edit to
`subcell_solids.md` §11.2 is that design's owner's, and it can be listed as a revision there.

**D4. `stage1b_brief.md` §4 step 3 ("stage 1b implements, spike-side and ahead of `src/`… when the S steps land,
`src/` replaces this module and the report says which judged") and §7 ("frozen at pre-registration"): the preview
has no pinned source revision and no named keeper. Contract.**
Defect: the module copies values and laws that `subcell_solids.md` still holds as design, not data.
`contact_tolerance_um` and `min_part_thickness_um` enter `limits.yaml` only at S1 (§11.1). §2.1's micrometre
quantization is a rule that "`scene`, `place`, the scorer and any client tool share", and the spike becomes another
implementation of it. Freezing at pre-registration protects stage 1b's internal validity. It doesn't say which
revision of the contract was frozen, or what happens when S1's review changes a law (a contact test, the base's
definition, a tolerance) after stage 1b's results exist. "`src/` replaces this module" is only true of a rescoring.
H2's effect was produced by feedback from this module's law, and that effect can't be rescored.
Failure scenario: S1 lands with the base redefined, for example to anchor-relative instead of lowest point, and
some `parts_disconnected` outcomes change. Phase 6 adopts H2 into the loop on stage 1b's Δ, and part of the gain no
longer exists under the rule `place` actually emits. No record says which revision stage 1b judged.
Fix (unverified): the pre-registration names the `subcell_solids.md` commit and every value it copies, and each run
header carries them. The report rescores M1, S1 and the composite under `src/` when S1 lands, and states that H2's
Δ is conditional on the previewed revision. A cross-check test against `src/` at S1 belongs in the build checklist.

**D5. `stage1b_brief.md` §5 ("Stage 1's metrics apply unchanged… A spec with a step 3 fault is not good in this
stage") and §6 and §8 (the A3 rerun, rule 1's P): the primary outcome changes, and what that does to comparability
is unstated. Contract.**
Defect: stage 1's 0.167 and 0.058, and the P = 0.8 bar O56 set, were judged on v0's composite, where overlapping
primitives are legal and, by `arms.yaml`'s instruction, invited. Stage 1b's composite adds "no step 3 fault", so the
same reply can be good in stage 1 and not good here. The brief changes the composite in the sentence after it says
the metrics apply unchanged. It doesn't say on which composite the A3 rerun is read as a drift reference, or that a
stage 1b rate can't be set beside stage 1's.
Failure scenario: B1 reports 0.15 on the test set and is read as "no better than stage 1's 0.167", while under
stage 1's composite it is 0.25. Or the drift check compares the A3 rerun's v1-composite rate with stage 1's v0 rate
and reports a drop that is only the rule change.
Fix (unverified): report every arm, and the A3 rerun, on both composites (stage 1's and stage 1b's), read drift
only on stage 1's composite, and state that rule 1's P is read on stage 1b's composite as an O97 change.

**D6. `stage1b_brief.md` §4 ("The loop") and §8 rule 2 (H2 on B2 − B1): H2's Δ measures extra attempts as well as
feedback, and B1's retry after a step 1 fault is undefined. Contract.**
Defect: in B1 an M1 pass ends the loop. In B2 an M1 pass with a step 3 fault continues for up to three more draws,
and the scored attempt prefers any later pass. B2 − B1 is therefore "feedback content plus up to three extra
samples". §2 states H2 as "feeding back the check's spec faults fixes", and rule 2 adopts it on that reading. A
step 1 fault in B1 fails M1, so B1 retries, but §4 feeds step 1 faults back only in H2 arms, and step 2's rule
doesn't cover them. What B1's retry message says is unstated.
Failure scenario: a blind resample would have fixed as many step 3 faults as the feedback did. Rule 2 still adopts
"structure feedback" and pays longer prompts for a gain that came from best-of-four. Or B1's builder sends an empty
retry after a step 1 fault while B2 sends the code, so part of B2 − B1 comes from the step 1 channel rather than
step 3.
Fix (unverified): state H2 as "the retry loop on spec faults, with feedback", or add an arm that retries on the same
faults without their content. Define B1's message after a step 1 fault.

**D7. `stage1b_brief.md` §6 ("each iteration revises all four B arms' instructions and examples together") and §7
(the pack): one pack doesn't by itself make the arms differ only by their hypothesis. Contract.**
Defect: the pack holds instructions and three example forms, four each, for all arms. Nothing says the arms share
one instruction text, with only the hypothesis's delta added (the plan section for B1, the feedback sentences for
B2, the H3 box form for B3), or that the three example forms encode the same four objects. Revising four separate
texts together still lets the iteration's objective (and the tuner's attention) favour B2 and B3.
Failure scenario: iterations chase B2's S1, and B1 to B3's shared instructions gain "build legs as one box flush
with the seat underside" while B0's text lags. B1 − B0 again includes tuning (round 1's A2 scenario, reduced but not
removed).
Fix (unverified): state that the arms' instructions are one common text plus a declared per-hypothesis delta, that
the example forms are the same objects in each form, and name the iteration's objective (for example, the mean over
the four arms).

### NIT

**D8. `stage1b_brief.md` §4 step 1 ("`plan_rest`… as step 3 defines it", "before conversion").** Step 3's contact is
judged on metre geometry, which for H3 boxes exists only after `at + size` is converted, so step 1 can't run "before
conversion". Mechanism. `rests_on: "floor"` means the spec's base (`arms.yaml` puts the minimum corner at the
origin), which a sentence could say.

**D9. `stage1b_brief.md` §4 (the scored attempt).** Sound for the composite: a "last M1 pass" fallback carries a
fault, so it can't be good. After S1 `place` refuses a step 3 fault, so a deployed loop places the first pass or
nothing. M1 here is v0's acceptance and S1 v1's; saying so keeps M1 from reading as a deployable rate.

**D10. O97 (body).** The parenthesis "(no overlapping parts, `parts_disconnected`, spec faults fed back by part
index, never world outcomes: D36 (3))" summarises `subcell_solids.md` §4.2, §8.4 and §11.3. Citing the sections
avoids a second wording; D1 shows "part index" is already ambiguous.

**D11. `stage1b_brief.md` (opening) and §11.** The stage 1 premises (§6 decided, R-A3 0.167) still land only with
`phase6/specgen-labels`. The brief doesn't say that the pre-registration's base must carry them.

## Other questions, answered

- **Citation without restatement:** yes for the laws. The defects are vocabulary (D1) and revision (D4).
- **Preview or second implementation:** a preview, sound because `place` emits the same faults after S1 and
  replaces the module on the shipped path. It drifts unless D4's pin is stated.
- **One pack:** removes most of the confound (D7 is the residual). The A3 rerun is a sound drift reference if
  drift is read on stage 1's composite (D5).
- **Budget:** 2,274 words at `cf532fb` (`wc -w`), under 2,500.
- **The thickness clause** (read from `arms.yaml`'s schema, nothing run): whole-centimetre boxes and cylinders with
  a radius of at least 1 cm can trip D37 (1)'s 3 mm clause only with a zero edge or height, and H3 boxes never
  (`size_cm` ≥ 1). S2's thickness count is in practice a zero-volume count.
