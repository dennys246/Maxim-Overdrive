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
a percept is frozen, the agent can learn to tell apart only what that encoder's embedding keeps, and the encoder's
training signal decides what it keeps.** *Evidence:* O159 chose pixels so that no label crosses the world–agent
boundary (lesson 64). The first draft of the Maxim proposal for sight (`docs/maxim_upstream/vision_DRAFT.md`, OD-C18)
offered "a vision-only pretrained network without text alignment" as the clean alternative to CLIP. Its round-1
Bio-faithful review (BF2, `docs/design/reviews/vision_upstream/round1_bio_faithful.md`, Maxim read at `1e5df996e`)
found that a label-supervised network shapes its geometry by its label set as CLIP does by captions. Maxim's design
admits "a fixed pretrained encoder at the sensory boundary" (the fabric's "house pattern"), its deferred
`three_factor_credit_assignment.md` keeps fixed encoders fixed (its thesis wording, decision A, is still open), and EC
only clusters the embedding it is handed: Exp 43 Probe 4, on synthetic appearance vectors rather than images, found
generalization "exactly as good as the embedding geometry it's handed". The limit is what the embedding keeps,
which includes variation inside a training class, not only the class list (round 3 corrected the review's own
overstatement). *Consequence:* sight is judged by the encoder's training signal (caption-aligned, label-supervised,
self-supervised, hand-built), not by whether it is cross-modal; the draft's Q2 asks Maxim for the last two, with
plastic stages above a fixed early one, and a label-trained encoder returns only by an explicit ruling.
