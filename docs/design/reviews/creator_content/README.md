# The creator-content review (`phase1/creator-content-note`)

The design review of `docs/plans/creator_content_note.md`, an input for the third planning session written at the
owner's ask (2026-12-11). Paper only: no `src/`, `tests/` or `data/` change.

## Lenses

Executor, Architecture and Wire integrity, plus the lenses the proposals would trigger once built: Bio-faithful
integration, Trust boundary, Client and rendering, and Determinism and replay. Each lens's report is kept verbatim
beside this file.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed or left, and recorded here with its reviewer's trigger either way.
- Reviewers, not the author, set each finding's status (O25).
- The note proposes, so a finding about a mechanism the note leaves to a build step is deferred to that step by its
  reviewer, as `docs/code_review.md` "Design reviews" allows; a contract finding folds.

## Round 1 and the delta round

Round 1 (`round1_*.md`, at `e6a0dbc`) found 5 BLOCKERs, 48 SHOULD-FIXes and 26 NITs across seven lenses. The fold is
`7a2546f`. The delta round (`delta_*.md`) read only that fold's diff, and its reviewers set every round-1 status
there. Five findings are `deferred` to a named design with a trigger: A10's mechanism half, CR-S5's coarseness half,
S4's residual, D8 and D9. Two NITs were fixed in part, as the author's call (N3, N4). Five stayed `open`; the rest are
`fixed`:

- **A1 (BLOCKER), half fixed.** Mechanism tuning is bounded; a creator world's own content calibrations were not.
  Under the stop rule it went to the owner, as Q3, not to another round. **Ruled by the owner, O160 (2026-12-11):**
  both stay within engine-verified ranges, refused at the host's loader (the author's status: closed by ruling).
- **A4, BF2 (the unbounded marks), X7, BF9.** Folded after the delta round, below.

The delta round found no new BLOCKER and these SHOULD-FIXes and NITs, folded after it by the author, unreviewed, as
the stop rule allows (no round follows a delta round). Each status below is the author's:

| Finding | Author's fold |
|---|---|
| A1 / Arch N1 | CC2 holds a creator world's calibrations like CC6's tuning; §3 makes the verification rule conditional on Q3; Q3 names the open BLOCKER |
| A4, Det N4 | CC1 puts the binding beside §6 item 4's region references: a declared writer, digested, changed only by a logged record |
| Arch N1b, TB D6 | CC9: a grant check is log metadata, reported never refused, naming no holder in a shared log |
| Arch N2, Det N1 | CC7 drops allowed categories |
| WD1, Det N2, WD2, WD3 | CC2: sorted at world start, appended in play with a `regions`-style message (a protocol change), O123 for the header, the 256-material cap |
| BF D1, BF D2, CR D1 | Q1 says decoration amends BS3 whatever Q2 rules; Q2 says NPCs perceive no appearance until a sight row; Q2b asks about legible marks |
| BF D3 | CC2: NPCs bind engine kind names only |
| BF9 | Lessons 64 and 65 written |
| TB D1 | §3: §8.2's split is unchanged unless Q2 adds optical columns |
| TB D2 | `tests/test_client_project.py::test_the_client_ships_no_translation_while_its_godot_evaluates_plural_forms`, proven red with a `.po` file, a `.csv` file and a translation setting, green restored |
| TB D3, D5, CR D2, X N1, X N2, X7, Arch N3–N5, Det N3, TB D4 | Text fixes in CC1, CC3, CC4, CC5, CC7, CC8 and §1 |
