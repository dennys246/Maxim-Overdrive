---
version: 1
id: 68
slug: a-frozen-encoder-s-training-signal-is-what-an-agent-can-see
title: A frozen encoder's training signal is what an agent can ever see
date: '2026-12-12'
section: Perception and the body
amended: []
---
**Pixels at the boundary do not by themselves keep labels out of an NPC's sight: if the encoder that turns them into
a percept is frozen, the categories it was trained on are the only distinctions the agent can ever learn to make.**
*Evidence:* O159 chose pixels so that no label crosses the world–agent boundary (lesson 64). The first draft of the
Maxim proposal for sight (`docs/maxim_upstream/vision_DRAFT.md`, OD-C18) offered "a vision-only pretrained network
without text alignment" as the clean alternative to CLIP. The Bio-faithful review (BF2,
`docs/design/reviews/vision_upstream/round1_bio_faithful.md`, Maxim read at `1e5df996e`) found that a label-supervised
network carries its label set in its geometry just as CLIP carries captions, and that Maxim keeps encoders at the
sensory boundary fixed (`three_factor_credit_assignment.md`), while EC only clusters what the encoder hands it (Exp
43 Probe 4: generalization "is exactly as good as the embedding geometry it's handed"). The same review round found
that a capability can be gated by a second plan whose trigger the decision you argue against kept on purpose (DX1:
G4 kept the orient line's physical-robot trigger). *Consequence:* sight is judged by the encoder's training signal
(caption-aligned, label-supervised, self-supervised, hand-built), not by whether it is cross-modal; the draft's Q2
asks Maxim for the last two, with plastic stages above a fixed early one. And before arguing against a trigger,
read every plan a decision re-keyed and every plan it kept, with the clause that keeps it.
