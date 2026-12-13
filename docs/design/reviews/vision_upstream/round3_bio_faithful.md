# Vision upstream draft (OD-C18): Bio-faithful integration, round 3

**Reviewed:** fold diff `4d717f2..36864b0` (`docs/`): the draft, the review README and lesson 68. Head `e55a155`.
**Maxim:** `1e5df996e`, read-only.

**A correction to my own round 1 comes first.** BF2's failure scenario said an ImageNet encoder would make "NPCs'
visual clusters ... ImageNet's 1,000 classes". That overstated it. A frozen encoder bounds EC's distinctions to what its
embedding preserves, which includes variation inside a class (Probe 4's nodes went from 4 to 12 as that spread grew). BF2's defect text is the defensible claim: label training shapes
which distinctions the encoder carves. Lesson 68 inherited the stronger version (R3-2).

## Delta statuses (reviewer-set, O25)

| Finding | Status | Evidence |
|---|---|---|
| ND1 S | fixed (with residual R3-3) | Q1: "P1's encoder choice waits on Q2's answer" |
| ND2 N | fixed | §3: Stage 0c builds the encoder "as the instrument of the co-activation test that earns binding" |
| ND3 N | fixed | §3 no longer cites G4's five-sources premise |
| ND4 N | fixed | Q2: corpora "may still be curated by category"; "adult V1 keeps some plasticity" |
| ND5 N | fixed | §2 and Q3 ask whether the game places a stage across a wire, rather than stating it |

## Checks

These hold: G4's clause keeping the orient line's trigger, relay §9's "Unchanged", Phase 2's "P1 ... no robot", and
the `apparatus` correction (G16 covers harness writes into a drive).

## New findings

### R3-1. SHOULD-FIX: Q6 says a game could get bearing only as a world-side reduction, which contradicts the draft's own receptor

**Where:** draft §3 Q6 ("Phase 2's 'turns toward people' needs a person's bearing, which a game could only send as a
world-side reduction (§4), so it serves the Reachy, not the game"). Q5 asks for a `reflex` fan-out under G3. The
relay's `reflex` track is "superior colliculus orienting".

**Defect.** In biology, bearing to a seen thing is read from where its image falls on the retina. The colliculus
orients on that retinotopic position, and no world-side quantity is involved. A visual receptor that keeps position
in its code (Q5's fovea, Q5's `reflex` fan-out) gives a game NPC bearing from pixels, exactly as it does the Reachy.
What the game must not send is the bearing the world computes, or a detector's box computed on Overdrive's side; §4
already bars both. "Could only send" confuses the game's world with the agent's receptor. The orienting plan's
visual consumer is in fact the most bio-faithful consumer either body has.

**Failure scenario.** Maxim's owner reads Q6 as conceding that game sight can't drive orienting; the game loses its
natural first rung, and Q5 and Q6 contradict each other.

**Proposed fix (unverified):** "Phase 2's 'turns toward people' needs bearing from the receptor's retinotopic code,
not from the world; on the Reachy today it comes from a detector, and on both bodies it would come from the
receptor."

### R3-2. SHOULD-FIX: lesson 68 overstates its claim and cites a deferred plan as Maxim's settled stance

**Where:** `docs/lessons/68-a-frozen-encoder-s-training-signal-is-what-an-agent-can-see.md`.

**Defect, in two parts.**

(a) **The headline claim is too strong.** It says "the categories it was trained on are the only distinctions the
agent can ever learn to make". The evidence supports something narrower: a frozen encoder bounds learnable
distinctions to what its embedding preserves, and a label-trained embedding is shaped by its labels. The correction
above covers why.

(b) **The cited stance is not settled.** "Maxim keeps encoders at the sensory boundary fixed
(`three_factor_credit_assignment.md`)" cites a plan that is deferred. Its banner says its thesis decision A ("no
pretrained-weight updates") "remain[s] open". Better cites: the fabric's "house pattern" line (also deferred,
but stated as the house pattern) and `latent_forward_model.md` rule 4 (scoped to the predictor).

Also, Probe 4 used synthetic and text-proxy embeddings, not images. Exp 43 says so ("CAVEAT: this is a *text*
proxy").

**Failure scenario.** A pushback cites lesson 68; Maxim's owner answers that decision A is open and Probe 4 never saw
an image, and the lesson weakens the pushback it was written to support.

**Proposed fix (unverified):**
- Restate the headline as "bounded to what the encoder's embedding preserves, which its training signal shapes".
- Cite the fabric's house pattern, with decision A recorded as open.
- Name Probe 4 as a text proxy.

### R3-3. NIT: the "waits on Q2" condition covers P1 but not the receptor's encoder

**Where:** draft §3 Q1 ("P1's encoder choice waits on Q2's answer, so the split cannot revive a label-trained
encoder").

**Defect.** The split revives "P1 and a visual receptor", and the receptor's `EncoderKind` is its own choice (Q3). The
condition names only P1. Also, "cannot" overclaims: if the owner answers Q2 by keeping the house stance, a
label-trained encoder revives by an explicit ruling. That is legitimate, but it is not "cannot".

**Proposed fix (unverified):** "the encoder of P1 and the receptor waits on Q2, so no label-trained encoder revives
without an explicit ruling".

### R3-4. NIT: the motor/perception split is the draft's reading, not G4's

**Where:** draft §3 "The argument".

**Defect.** G4 gives one reason for keeping the orient line's trigger: Minecraft is not a `maxim.robots` controller.
G4 doesn't split the line into a motor half and a perception half. That split is the draft's inference. It is well
supported, and Maxim states the same distinction in relay §9's added line: "the grounding line's Receptor is a
percept receptor, not this plan's robot 'engine seam'". The draft doesn't cite that line.

**Proposed fix (unverified):** "we read G4's robot-factory reason as covering the motor half; relay §9 already says a
Receptor is a percept receptor, not the robot engine seam".

### R3-5. NIT: lesson 68 puts DX1 in "the same review round" as BF2

**Where:** lesson 68. **Defect.** BF2 is round 1; DX1 is the delta round's. **Fix (unverified):** "the delta round".

## Counts

0 BLOCKER, 2 SHOULD-FIX (R3-1, R3-2), 3 NIT (R3-3 to R3-5). ND1–ND5: all fixed.
