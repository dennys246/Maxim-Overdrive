# Review record: step 4's R3, the migration (`phase1/records-migrate`)

R3 of `docs/design/records_layout.md` §9, built after R1 and R2 (#84) at the owner's direction on 2026-11-28: the
migration commit and the presentation commit, in one PR. Its base is #84's tip, `825e75c`. The rulings it builds on
are RL1–RL19 (`docs/design/decisions/records_layout/`); RL15–RL19 are the owner's answers to R1–R2's four contract
questions and the delta round's D1.

## Scope reviewed

- **Commit 1, the migration:**
  - `scripts/records.py migrate` run on main at `a5cf4bd`, with the hand file `scripts/records_hand.yaml` (RL17);
  - the rulings RL15–RL19, folded into the design;
  - §7's tooling changes, and the CLAUDE.md wording;
  - the delta round's deferred D3, D4, D5, N1 and N2, and C SF-5 and E8 (the after-merge path).
- **Commit 2, the presentation commit:**
  - §6's forms, with every `legacy` field removed and each removal listed;
  - the gaps' duplicated red-gate prose removed;
  - the red-gate `reason=` strings naming their gap's slug, and the test that holds them;
  - RL6's two O73 gaps, with `checklists.md` step 7 pointing at them.

The two commits' states are separate snapshots, because commits wait for the owner to sign: the patches live outside
the tree and are named in the hand-off.

## Lenses

Executor, Architecture, Wire integrity, and Concurrency and lanes, as for R1–R2 (the brief, and §9's per-step
review). CLAUDE.md's "A record id names one record" is replaced by the text the brief's CLAUDE.md amendment
(owner, 2026-11-24) gives; that paragraph overrides the design's "CLAUDE.md changes only by the wording of §8"
for this one rule, and this record cites it, as the brief asks.

## The stop rule (written before R3's round)

- One round over R3, then one delta round on its folds, then stop.
- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed or left; either way it is recorded here with its reviewer's trigger, and becomes
  a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25). Reports are kept verbatim here, each at most 3,000
  words.
