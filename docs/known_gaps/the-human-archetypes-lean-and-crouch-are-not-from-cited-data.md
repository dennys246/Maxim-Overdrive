---
version: 1
id: the-human-archetypes-lean-and-crouch-are-not-from-cited-data
slug: the-human-archetypes-lean-and-crouch-are-not-from-cited-data
title: The human archetype's lean and crouch are not from cited data, and its deltoids are wider than its cylinder.
date: '2026-12-18'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars); tests/test_body_spec.py pins the numbers below'
closes_at: 'a cited 50th-percentile adult male squatting or kneeling dataset (acromion height and floor reach), and Duncan et al. (1990) read at the source; checklist "Step 5b", O194 R2'
---
**The human archetype's lean and crouch are not from cited data, and its deltoids are wider than its cylinder.**
O194 R2 asks for reach and shoulder sites from cited anthropometry. The arm is cited: ANSUR II's D34, acromion to
grip centre, 662.7 mm (male per-subject median, n = 4,082). The rest is not, as of 2026-12-18
(`scripts/human_archetype.py`; O214 R1):
- **Standing lean, 425 mm.** Duncan et al. (1990)'s Functional Reach for men aged 20 to 40 is a mean of 16.73 in. It
  was read through a secondary clinical form, which has at least one conversion error elsewhere, not from the paper.
  It is also a maximal lean at the edge of balance, not a comfortable one. Standing reach is 1.088 m.
- **Crouched lean, 0.3 m, and the crouch's 0.6 m drop of the shoulders,** `[engineering]`. No cited 50th-percentile
  squatting or kneeling shoulder height or floor reach was found (MIL-STD-1472H, Panero and Zelnik's 5th and 95th
  percentiles; MIL-STD-1472D, Hertzberg 1956, NASA's MSIS and DINED were not reached). They decide O194 R4's outcome.
  The floor point 0.3 m ahead of the feet is 0.915 m from the crouched shoulder and the crouched reach is 0.963 m. With
  the arm alone, 0.663 m, it is out of reach.
- **Width.** ANSUR's bideltoid breadth is 509 mm, against the cylinder's 500 mm diameter (tile §2.1's 0.25 m radius,
  "from memory"). The arm points are placed with each arm's outer face at the acromion's breadth (207.5 mm), inside
  the cylinder, so a hanging arm is 4.5 mm narrower each side than the cited deltoid.
