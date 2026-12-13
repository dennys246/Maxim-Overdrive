# OD-C18 vision draft, delta round: Executor

**Reviewed:** the fold, `git diff 489f66e 5b28969 -- docs/`, read in the tree at `5b28969`. **Maxim:** `1e5df996e`,
read-only (`git show`, `git grep`, `gh issue view`). Nothing was run.

## 1. Round-1 findings: status from the tree

| Finding | Status | Evidence |
|---|---|---|
| EX1 B | fixed | the venue carries #1810's Q2 forward, with a comment on #1810; the search list names #1810 (one gap: DX2) |
| EX2 B | fixed | §2 and Q1 give the fence, the resume stage and G8's consumer "of provenance"; the trigger is equated with modality resolution's; Q6 asks which consumer comes after GL3.B1 |
| EX3 S | fixed | §2: the encoder is "placed ... in its rev 2"; Stage 0c builds it, on the Reachy |
| EX4 S | fixed | §2 and Q3-Q5 cite modality resolution, placement, `extero_detail`, gaps 8 and 9, §B, rule 1's second sentence |
| EX5 S | fixed | §2: "transcript text carried on a vision-sourced percept" (code-read, stated as such); Q4 asks whether it needs its own issue |
| EX6 S | fixed | "Done when" and "Why now" |
| EX7-EX10 N | fixed | M39 "lands with GL3.B1"; EC modality "an open string"; P4 v1, v2 withdrawn and v3 no lift; the Reachy sentence |

## 2. New factual claims about Maxim

| # | Claim | Verdict | Evidence at `1e5df996e` |
|---|---|---|---|
| N1 | Orienting plan: Phase 2 "VISUAL", P1 (image clustering, Exp 43 prerequisite), 3a with no binding, binding only in 3b | CONFIRMED | `substrate_native_orienting.md` lines 248-262 |
| N2 | It is deferred 2026-09-19 until a second robot body exists | CONFIRMED | its banner |
| N3 | "G4 did not re-key it"; §3: a trigger "G4's own reasoning retired for the three plans it re-keyed" | WRONG | G4: "The robot hardware factory (`second_body_staging.md` Stage B, **the orient line**, the microduck) keeps its physical-robot trigger, because Minecraft is not a `maxim.robots` controller" (`DECISIONS.md` line 845). Relay §9: the orient line is "**Unchanged**". `plans/README.md` line 311 and the plan's status line show "the orient line" is this plan |
| N4 | G4: "the physical trigger conflated two arguments"; five sources already satisfy the perception abstraction | CONFIRMED | `DECISIONS.md` line 974. The same sentence names the robot-factory argument, the one G4 kept for the orient line |
| N5 | Neither the game nor Minecraft can fire the trigger | CONFIRMED | G4 |
| N6 | The fabric's rev 2 is from 2026-08 | CONFIRMED, bounded | rev 2 carries no date; rev 4 is 2026-08-11 |
| N7 | Stage 0c builds the encoder, on the Reachy | CONFIRMED | fabric line 365; relay §9 |
| N8 | Modality resolution revives on GL3.B1; `"vision"` uses the text threshold and is not in `frozen_centroid_modalities` | CONFIRMED | G4; `ec.py:435`, `ec.py:463` |
| N9 | Placement revives on GL3.B1 AND a stage placed across a wire | CONFIRMED | G4 |
| N10 | "A game that renders on its host and runs agents in worker processes puts a stage across a wire" | UNSUPPORTED | a reading of Maxim's trigger (DX3) |
| N11 | `EncoderKind` is closed and persisted, with four members; the payload is JSON-safe values or text; receptors derive from declared sensors | CONFIRMED (planned, not code) | relay lines 673-684, 727, §6 GL3.B1 |
| N12 | G3: an edge inbox; one receptor fans out onto several tracks | CONFIRMED | G3 |
| N13 | A receptor is pushed or pulled | CONFIRMED | relay line 839 |
| N14 | The trace map tags `"vision"` as `sensor`, so 0c's instrument would count text nodes as sensory | CONFIRMED | `ec.py:310-314`; 0c sets `MAXIM_EC_TRACE_ACTIVATIONS` |
| N15 | Detections map to `extero_detail`, "V1→IT" | CONFIRMED | relay line 944 |
| N16 | P4 Stage 3 passed, gated 1.0, and measured class-name retrieval through CLIP | CONFIRMED | `archive/substrate_p4_cross_modal_binding.md` banner |
| N17 | Fabric: "Fixed pretrained encoder ... YES. Already the house pattern" | CONFIRMED | fabric line 123 |
| N18 | Three-factor: "Fixed encoders at the sensory boundary stay fixed" | CONFIRMED | lines 217-218 |
| N19 | Exp 43 Probe 4 quote | CONFIRMED | `43_gaze_operant_substrate.md` line 76 |
| N20 | Rule 4: "the EC's existing modalities are not edited" | CONFIRMED | `latent_forward_model.md` line 174 |
| N21 | The fabric's drift lesson; 0b(ii)'s ~0.11 floor | CONFIRMED | fabric lines 187, 364 |
| N22 | The seam plan's open "operant credit target under MULTIPLE exteroceptive channels" | CONFIRMED | `archive/exteroception_interoception_seam.md` line 66 |
| N23 | §D: per-body calibration | CONFIRMED | §D Layer 2, "per-unit, never shared" |
| N24 | G13: GL5's items, whose "sensed readings and consequences disagree" | CONFIRMED | G13 |
| N25 | G16: `apparatus` is never a training target and never credit | CONFIRMED | G16 |
| N26 | Phase 2's deliverable: "turns toward people" | CONFIRMED | plan line 252 |
| N27 | `attention/gaze_controller.py` exists | CONFIRMED | `ls-tree` |

Totals: 27 new claims; 25 CONFIRMED, 1 WRONG (N3), 1 UNSUPPORTED (N10).

**Venue, done state, #1810:** actionable. The done state is a G-entry or a recorded refusal, plus each question
answered or recorded as open with a trigger in its owning plan. The "why now" is stated. #1810 is handled, apart from
DX2.

## 3. New defects

### DX1 BLOCKER: Q1 argues against a trigger G4 kept on purpose, and doesn't say so

**Location:** §2 "G4 did not re-key it"; §3 "The argument"; Q1.
**Defect:** N3. The main ask now goes against an explicit clause of G4. G4 kept "the orient line" on its
physical-robot trigger, and relay §9 marks it "Unchanged". The draft presents that as something G4 left behind
("did not re-key it", "G4's own reasoning retired" it). G4's reason is the robot-factory argument: don't design
`RobotController` from one robot. CLAUDE.md ("Push back on Maxim") requires naming the decision argued against, and
the argument has to show why Phase 2's visual half is perception rather than robot-factory. The plan supplies the
evidence: P1 is "no robot", offline clustering of images. Only the motor wiring ("bearing → motor loop") and "Reachy
turns toward people" touch the body. Also, each deferred plan carries one revive trigger in its banner, so a trigger
for one phase is a new convention, and Q1 should ask for it as one.
**Failure scenario:** Maxim's owner points at `DECISIONS.md` line 845 and declines on G4's recorded reason. The main
ask fails on a misread record, not on its merits, and the strong point (P1 needs no robot) is never heard.
**Fix (unverified):** quote the orient-line clause and the relay's "Unchanged" row. Argue that P1 and the visual
`PerceptSource` are perception and the motor deliverable is robot-factory. Ask to split Phase 2 along that line:
P1 and the receptor on GL3.B1, the motor deliverable keeping the physical trigger. Name the per-phase trigger as new,
and rewrite §3's "retired" sentence.

### DX2 NIT: the #1810 comment should say what is superseded

**Location:** venue line. **Defect:** the new Q3 (route and encoder kind) overlaps #1810's Q3 ("Through the Receptor
registry as a channel, or through §B's own encoder?"), which already has Overdrive's probe comment (2026-11-29). The
planned comment only points here. **Failure scenario:** Maxim answers the route question twice, once for persons and
once for pixels, and the answers diverge. **Fix (unverified):** "Q2 is superseded by this issue; the route half of Q3
is asked there; the threshold and centroid points stay here."

### DX3 NIT: the placement trigger claim is a reading, stated as fact

**Location:** §2, placement bullet. **Defect:** whether a host renderer feeding agent processes counts as "a stage
placed across a wire" is the placement plan's call. **Failure scenario:** a Maxim reader takes it as a claim that the
trigger has fired, and either revives the plan early or discounts the draft. **Fix (unverified):** ask it inside Q3.

## Summary

EX1-EX10: all fixed. 27 new claims: 25 confirmed, 1 WRONG (N3), 1 unsupported. New defects: 1 BLOCKER (DX1, in text
the fold added), 0 SHOULD-FIX, 2 NITs. By the stop rule, DX1 goes to the owner.
