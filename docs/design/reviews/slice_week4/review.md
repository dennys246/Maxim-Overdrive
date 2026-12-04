# Slice week 4: the pre-push review

**Scope:** `phase1/slice-week4` against main (`git diff origin/main...HEAD`), at `24a63f3`. That covers the slice's
code changes (`spikes/slice/`: the echo and drag orbit, Overdrive while held, the vendor answering the player, and
cooling made readable), their tests, the playtest notes, the verdict note and the roadmap's rows 5b and 10.

**Lenses** (step 5's brief): Executor, Architecture, Wire integrity, and Client and rendering, since `main.gd`
changed. Charter: `docs/code_review.md`. Each lens is an independent reader, and the reports are kept verbatim
beside this file.

**The stop rule**, written before round 1 and binding on it:
- Every BLOCKER and SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed in a fold or left. Either way it is recorded here with its reviewer's trigger.
  It becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## Round 1 (at `12d3159`)

Four reports, kept verbatim beside this file: `round1_executor.md`, `round1_architecture.md`,
`round1_wire_integrity.md` and `round1_client_rendering.md`. The text is each reviewer's own hand-back, extracted
from the transcript without retyping. One substitution was made: a scratchpad path in the Wire integrity report is
written `<scratchpad>`, because the repository is public. No BLOCKER. SHOULD-FIX: Executor 2, Architecture 6, Wire
integrity 3, Client and rendering 1, with overlaps (the third wall-clock test; the unbounded answer queue). Every
status is `open` until a reviewer reads the folds.
