# OD-C18 vision draft, round 3: Executor

**Reviewed:** `git diff 4d717f2 36864b0 -- docs/` (the draft, the review README, lesson 68); the draft is unchanged
at head `e55a155`. **Maxim:** `1e5df996e`, read-only. Nothing was run.

**A correction to my own delta round, first.** My DX1 said "each deferred plan carries one revive trigger in its banner,
so a trigger for one phase is a new convention". That is false. `deferred/behavior_tiers.md` is "DEFERRED ... with
per-item revive triggers", and `deferred/retro_tagging_extensions.md` carries five separate "Revive when:" lines. The
fold copied my error into Q1 (R3-1).

## 1. Delta findings: status from the tree

| Finding | Status | Evidence |
|---|---|---|
| DX1 B | fixed | §2 quotes G4's orient-line clause and the relay's "Unchanged"; §3 separates the motor half from P1 and the receptor; Q1 asks to split Phase 2. Its "new convention" sentence is my error, carried in (R3-1) |
| DX2 N | fixed | the venue says the #1810 comment supersedes "its Q2 and the routing half of its Q3"; the identity questions stand |
| DX3 N | fixed | §2 and Q3 now ask whether the game places a stage across a wire, rather than stating it |

## 2. Claims the fold added

| # | Claim | Verdict | Evidence at `1e5df996e` |
|---|---|---|---|
| R1 | G4 quote: "The robot hardware factory (`deferred/second_body_staging.md` Stage B, the orient line, the microduck) keeps its physical-robot trigger, because Minecraft is not a `maxim.robots` controller" | CONFIRMED, word for word | `DECISIONS.md` lines 845-846 |
| R2 | relay §9: "Unchanged" | CONFIRMED | §9 table: "the orient line (incl. `hybrid_substrate_reflex_runtime.md`) \| **Unchanged:** physical-robot trigger" |
| R3 | Exp 43's P1 names a "CLIP/ResNet-class" encoder | CONFIRMED | `43_gaze_operant_substrate.md` line 138, P1 |
| R4 | Phase 2 rests on a `PerceptSource`, "the ingress before the registry" | CONFIRMED, as a reading | plan line 250 ("wire the visual `PerceptSource`"). Relay §3 table row (2): "`PerceptSource`-shaped producers are wrapped later (GL3.B5) and stay behind `CompositePerceptSource` as an edge multiplexer" |
| R5 | G4 kept the plan for the robot-factory argument, which covers the motor half; P1 needs no robot; a receptor is perception, the argument G4 moved to capability triggers | CONFIRMED, as a reading | G4's reason names a robot-factory argument (`RobotController` from one robot) and a perception argument "already satisfied" (line 974). Relay §9: robot-factory honesty "is about motion and hardware". P1: "no robot", "sim/desk-side". G4 itself never split the plan; the split is the ask, presented as one |
| R6 | "A trigger for one phase of a deferred plan is a new convention in Maxim" | WRONG | per-item triggers already exist: `behavior_tiers.md` banner; `retro_tagging_extensions.md` (five "Revive when:" lines). `phone_device.md`: "PR 4 has its own trigger" |
| R7 | Stage 0c builds the encoder "as the instrument of the co-activation test that earns binding" | CONFIRMED | fabric line 365: "This earns the binding-plan revival" |
| R8 | G16's `apparatus` marks harness writes into an agent | CONFIRMED | G16: "Harness writes to a drive ... recorded as `apparatus`" |
| R9 | Q6: "turns toward people" needs a person's bearing, "which a game could only send as a world-side reduction" | UNSUPPORTED | the orienting plan takes bearing from the visual `PerceptSource` ("bearing → motor loop"), that is, from detections on camera frames. A Maxim detector run on the game's rendered pixels would give the agent its own bearing, with no world-side reduction |
| R10 | Lesson 68: the first draft offered "a vision-only pretrained network without text alignment"; `three_factor_credit_assignment.md` keeps boundary encoders fixed; the Probe 4 quote; G4 kept the orient line | CONFIRMED | `e2ac70a` draft Q3; three-factor lines 217-218; Exp 43 line 76; R1 |


## 3. New defects

### R3-1 SHOULD-FIX: Q1 calls a per-phase trigger new when Maxim already has them

**Location:** Q1, "A trigger for one phase of a deferred plan is a new convention in Maxim, so this asks for that too".
**Defect:** R6. The sentence came from my wrong delta claim.
**Failure scenario:** the owner declines the split as precedent-setting, which it is not.
**Fix (unverified):** "Maxim already gives deferred plans per-item triggers (`behavior_tiers.md`,
`retro_tagging_extensions.md`); this asks for the same in the orienting plan."

### R3-2 SHOULD-FIX: "routed through the registry" on GL3.B1 understates what a pushed receptor needs

**Location:** Q1, "a visual receptor, routed through the registry rather than a `PerceptSource`, on the capability
trigger ... (GL3.B1 ships)".
**Defect:** GL3.B1 builds the registry with pull receptors only: the three body channels, the imagination and
affordance sites, "No tracks". A push receptor "posts into the scheduler's edge inbox" (relay `register`, line 840).
That inbox is H0, built at GL3.B3 (line 1741), which needs GL2a and GL2b as well. Non-body `PerceptSource`-shaped
producers are wrapped at GL3.B5, "after the orchestrator slices". Q3 asks push or pull, but Q1's trigger assumes the
answer is pull.
**Failure scenario:** the owner re-keys Phase 2 to GL3.B1. A camera, or a game eye on its own clock, is a hardware edge,
so the receptor is pushed. It then can't land until GL3.B3, and the trigger fires on a stage that can't carry it.
**Fix (unverified):** add to Q1's honest chain: "a pulled receptor can register at GL3.B1; a pushed one needs GL3.B3's
edge inbox", and leave the choice to Q3.

### R3-3 NIT: Q6's "a game could only send as a world-side reduction"

**Location:** Q6. **Defect:** R9. **Failure scenario:** Maxim drops "turns toward people" as a game consumer when a
detector over the rendered pixels would serve it, with bearing computed agent-side. **Fix (unverified):** "needs a
person's bearing, which the game provides only through Maxim's own processing of its pixels, as the Reachy does".

## Summary

DX1-DX3: fixed. Of 10 claims, 1 is WRONG (R6, which came from my own delta error) and 1 is unsupported. New
defects: 0 BLOCKER, 2 SHOULD-FIX (R3-1, R3-2), 1 NIT.
