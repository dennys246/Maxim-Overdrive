---
version: 1
id: O189
slug: a-steps-labels-close-by-a-record-and-b3-waits-like-any-arm
title: A stage 1c step's labels close by a committed record, and B3's panel column waits for step P like any arm (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
amends: [O187]
---
**A stage 1c step's labels close by a committed record, and B3's panel column waits for step P like any arm (owner,
2026-12-17).** Brief §7 says a step's arms enter the evolution panel only after that step's labels close, so the
owner never sees a step's objects before labelling them blind; nothing said how the panel page would know. Two
rulings, each as the author recommended. (1) A step closes by a record: the scorer closes a step only when every
batch run of it is complete and every C1 candidate carries an owner label in its batch's set, and writes the step
and its sets into a committed, versioned record (`specgen1c-closed` v1). Steps close in stage order. The runner then
refuses a batch of a closed step, and the panel page admits only closed steps' arms, so the rule holds at both ends:
no batch after the panel was seen, no panel before the labels. The alternatives were the page reading complete label
sets, which can't stop a later batch, and procedure alone, which enforces nothing. (2) B3 (`p4-b3`, stage 1b's
pipeline) is step P's arm as well as the panel's baseline, so its column waits for P's labels to close like any arm:
seeing its panel objects first could bias P's labels.
