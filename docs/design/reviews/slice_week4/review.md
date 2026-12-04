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
