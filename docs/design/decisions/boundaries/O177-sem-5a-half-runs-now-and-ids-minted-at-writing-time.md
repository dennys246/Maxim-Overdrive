---
version: 1
id: O177
slug: sem-5a-half-runs-now-and-ids-minted-at-writing-time
title: 'Planning 3''s questions 3, 4 and 9: the SEM 5a half runs now, cut; 5b''s session briefs its code; ids are minted at writing time (owner, 2026-12-14).'
date: '2026-12-14'
who: owner
owner_section: []
amends:
- O113
- O116
---
**Planning 3's questions 3, 4 and 9: the SEM 5a half runs now, cut; 5b's session briefs its code; ids are minted at
writing time (owner, 2026-12-14).** Source: the owner accepted these recommendations of
`docs/design/reviews/planning_3/README.md` ("Overall agreed with your other recommendation"). This record, not the
README, is the ruling. Question 2's 5b answers are O172 and O173.
- **Q3, the SEM 5a half.** It runs now, cut to the lanes, per-lane typing, `Replay.sem`, the slot policy, the
  `forbidden` lists and BD3. `join`, `leave`, the `body_points` container and the agent lifecycle records move to
  5b's code. This amends O113's "the half reserves what 5b implements". The half **reserves** the header slots
  (`sem_stimuli.md` §11.1) and fills only those whose source exists. The rest stay null, each with its filling step
  named. That reading of O123 (1) is confirmed. §5's refuse-on-bound branch waits for `phase1/agents`.
- **Q4, 5b's code brief.** The 5b design session writes it in its last fold, after O172 and O173, in `rules.md`'s
  form.
- **Q9, ids.** A step mints the next free id when it writes a record, after `git fetch origin` and a check of every
  open branch with `git ls-tree`; `scripts/records.py renumber` settles a late collision. This replaces `rules.md`'s
  per-brief reservations, which `rules.md` now says, and amends O116.
  - **Released:** the 5b design brief's unused block, O127–O132, lesson numbers 56 and 57, B60 and B61.
  - **Kept:** slice 2 keeps its block (O133–O136, lesson numbers 58 and 59, B62 and B63) until it merges, since it
    already uses O133–O135, B62 and B63. Planning 3 had called the whole range unused, which was wrong.
  - **CI:** `rules.md` counts six CI jobs, the Windows shader job included since O169.
