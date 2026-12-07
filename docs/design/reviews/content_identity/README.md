# The content-identity review (`phase1/content-identity-review`)

The design review of `ip_and_licensing.md` §6 that O118 puts before step 6c, from the brief
`docs/plans/next_steps/content_identity_review.md`. Design only: no `src/`, `tests/` or `data/` change.

## Lenses

Executor and Architecture, plus the note's own: Bio-faithful integration, Trust boundary, Wire integrity, and
Determinism and replay. Each lens's report is kept verbatim beside this file.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed or left, and recorded here with its reviewer's trigger either way.
- Reviewers, not the author, set each finding's status (O25).

## The author's decisions, as reviewed

Each item of §6 as drafted at round 1, with its owner section and the step that builds it. These are the author's
proposals; the reviewers' findings and the owner's rulings below decide them.

| §6 item | In v0? | Owner | Built by |
|---|---|---|---|
| 1. `SpecId` by content alone | yes, as a derived value | `ip_and_licensing.md` §6 | step 7, with the store |
| 2. Derived, never input | yes | `ip_and_licensing.md` §6; `boundaries.md` §6.2 links | 6c (no record field), steps 7 and 9 (recompute on load) |
| 3. The spec store, a region's `SpecId` | yes, as world state | `ip_and_licensing.md` §6; `client_rendering.md` §4.1 carries the ids | step 7 (its first reader, `welcome`); step 9 saves it |
| 4. Provenance and licence per placement | yes, derived in v0 | `ip_and_licensing.md` §6 | step 7; step 9 saves it |
| 5. What the log carries | the spec format's version, a restored segment's starting digest; no store or provenance slot, no `imagine` field | `boundaries.md` §6.3 | 6c |
| 6. The spec reader's closed keys | yes, built (6b) | `subcell_solids.md` §11.2, `imagination.SPEC_KEYS` | built; the hashed set's coupling, step 7 |
| 7. Never a percept | yes | `ip_and_licensing.md` §6; `sem_stimuli.md` §9 to link | the SEM 5a half |
| 8. Material ids not a creator namespace | no change | `ip_and_licensing.md` §6 | none before third-party materials |

**Why derived, not logged.** The `imagine` record already logs its typed spec (`boundaries.md` §6.2) and its
`actor_id` and `apply_tick`, and the scene's digest covers authored regions. A logged `SpecId` or provenance field
would be a second copy of values replay can recompute, and a copy that could disagree with them. §6.2 already lists
receipts and refusal reasons as derived for that reason.

**Why no header slot for the store.** At construction the store follows from the scene, which the header digests.
A restored segment starts from a state whose digest covers the store once step 7 makes it a digested table, so the
header needs only that the segment name its starting digest, which §6.3 now says. The one new version is the spec
format's, since `SpecId` hashes `version`.

**Why step 7 builds the store, and the cost.** `welcome`'s region map, its first reader, is step 7's. Building it in
6c would avoid a digest break after 6c's first golden but would add the store, `SpecId` and provenance to a step
already measured at 2,000 to 2,500 lines with 5a's PR 4b. The cost of step 7: the new digested tables break the
per-tick digest once, recorded under `sim_core.md` §12, and the goldens are regenerated in a commit that names it.

**Word budgets.** `ip_and_licensing.md` stays at 1,580 words (main's): §1, §2 and §3 were tightened, the stale
`imagination.spec.place` names fixed (6b's W4), and §7 gained the cross-world priority question. `boundaries.md`
stays at 10,750.

## Findings and statuses

Filled after round 1.
