---
version: 1
id: the-human-archetypes-lean-and-crouch-are-not-from-cited-data
slug: the-human-archetypes-lean-and-crouch-are-not-from-cited-data
title: The human archetype's lean and crouch are not from cited data, its reach is one sphere, and its arms overlap its trunk.
date: '2026-12-18'
kind: physics
gate: 'none: validation against cited data (CLAUDE.md, outcome bars); tests/test_body_spec.py pins the numbers below'
closes_at: 'a cited 50th-percentile adult male squatting or kneeling dataset (acromion height and floor reach), and Duncan et al. (1990) read at the source; a moving arm replacing the fixed envelope (O221 R1); checklist "Step 5b", O194 R2'
---
**The human archetype's lean and crouch are not from cited data, its reach is one sphere, and its arms overlap its trunk.**
O194 R2 asks for reach and shoulder sites from cited anthropometry. The arm is cited: ANSUR II's D34, acromion to
grip centre, 662.7 mm (male per-subject median, n = 4,082). The rest is not, as of 2026-12-18
(`scripts/human_archetype.py`; O214 R1):
- **Standing lean, 425 mm.** Duncan et al. (1990)'s Functional Reach for men aged 20 to 40 is a mean of 16.73 in. It
  was read through a secondary clinical form (with a conversion error elsewhere), not the paper. It is a maximal
  lean, and a mean from another population added to an ANSUR median. Standing reach is 1.088 m.
- **Crouched lean, 0.3 m, and the crouch's 0.6 m drop of the shoulders,** `[engineering]`. No cited 50th-percentile
  squatting or kneeling shoulder height or floor reach was found. They decide O194 R4's outcome.
  The floor point 0.3 m ahead of the feet is 0.915 m from the crouched shoulder and the crouched reach is 0.963 m. With
  the arm alone, 0.663 m, it is out of reach.
- **One sphere (O194 R1, R4; O214 R8).** Reach is one radius about the acromion, a fixed envelope, ANALOG. Forward
  at shoulder height it is about right (1.09 m). Overhead it reaches 2.527 m, against a standing overhead grip of
  about 2.14 m (fingertip about 2.26 m), INFERRED from ANSUR's sitting overhead fingertip reach (1,426 mm above the
  seat) less the acromion above it (about 602 mm) and the hand beyond the grip: 0.39 m too high. It also reaches 1.088 m behind the shoulder, where a body has no lean. No one radius is
  right both forward and overhead; O221 R1 keeps it until a moving arm.
- **Width.** ANSUR's bideltoid breadth is 509 mm, against the cylinder's 500 mm diameter (tile §2.1's 0.25 m radius,
  "from memory"). A cited trunk plus a cited arm is wider still: chest half-breadth 144.5 mm plus the upper arm's
  diameter from its flexed girth (113.6 mm) is 258 mm, and waist half-breadth 162.5 mm plus the forearm's (98.7 mm)
  is 261 mm. Each arm segment's outer face is on the cylinder (O214 R9), so its inner points overlap the trunk by
  8 mm (upper arm) and 11 mm (forearm); flexed girths overstate a relaxed arm, by an unmeasured amount.
