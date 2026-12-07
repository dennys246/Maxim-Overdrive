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

## The author's decisions at round 1 (superseded by the fold below)

Each item of §6 as drafted at round 1 (c6ceb28), kept as the record of what round 1 read.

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

## Round 1 (on c6ceb28)

Six reports, verbatim beside this file: 6 BLOCKERs (A1, T1, T2, W1, W4, E1), 41 SHOULD-FIXes, 14 NITs.

## The owner's rulings (O137, 2026-12-07)

1. The spec store stays out of 6c (asked before the reports; kept).
2. 6c's header gains no content-identity slot; spec v1's step adds the spec format's version with an `intent_log`
   bump that reads absent as v0.
3. The store, references and provenance are built by a core step of their own before step 7; step 7 sends the ids.
4. Provenance's creator is the acting body's `body_key`.
5. `SpecId` hashes whole micrometres, translated to the parts' joint lower corner.

## The fold (author's account; the delta round sets each status, O25)

The fold rewrote §6 in the old item order, so inbound links (`subcell_solids.md` §11.2's §6.1, `generation_harness.md`
U7's item 4 and U11's §6.2) point at the same topics again; reverted `boundaries.md` §6.3 to main's text (E11 with
it); and rewrote 6c's brief, the checklist section and the roadmap bullet.

| Finding | What the fold did | Status |
|---|---|---|
| E1, W1, A7, D7 (spec version has no source) | ruling 2: no slot in 6c; spec v1's step adds it (§6 item 1, checklist) | open |
| A1 (store in two layers) | §6 item 4: core state; item 6: never perceivable, by the registry flag and a leak scan | open |
| T1, D2, D3, W3, A3, E7 (derived fails at a restore) | §6 item 4: derived within a segment, checkpoint state at a restore; §6.3's undefined "restored state's digest" removed; 6c's brief requires its restore identity to cover every checkpoint member | open |
| T2, W4 (session-scoped creator) | ruling 4, §6 item 2 | open |
| T3, D8, D9, E10, A11 (hash splits; scene form) | ruling 5, §6 item 1: whole µm, lower corner, a scene region is its one named primitive | open |
| E2, E3, W7, T7 (version hashed at v0; shape undefined) | §6 item 1: `v<N>:` prefix, N = 0 until v1; the content and its frame stated | open |
| E4, W5, A5 (recompute-and-refuse vs re-derive) | §6 item 1: no world file stores a `SpecId`; rows and references instead | open |
| A2, D5, T5, E5, W6 (no writer; `judge` writes nothing) | §6 item 4: set by Topology in the naming batch, rolls back with it; declared writers; checkpoint and digest members | open |
| D1, D4, A13 (digest member and break) | §6 item 4: a new tick-digest scheme name; the member list is `sim_core.md` §9's, amended by the content store step | open |
| D6, E9 (hashed keys below the top level) | §6 item 3: any level, a shared primitive key included; checklist test derives from every level | open |
| T4 (reader budgets) | §6 item 4 and the step 9 checklist: counts before allocating | open |
| T6 (licence and origin vocabularies have no reader) | the reader is step 9's save reader, which refuses unknown values (checklist) | open |
| BF1 (the name channel) | §6 item 6: the name is perceived text under O14's gates; lesson 60 | open |
| BF2, A9, E6 (leak scan can't fail where placed) | moved to the content store step, with a planted field | open |
| BF3 (wrong anchor) | item 6 cites `sem_stimuli.md` §7.4 and `Observation` | open |
| A6 (item 5 restated the log contract) | item 4 links `boundaries.md` §6.2; the header is §6.3's alone | open |
| A8, E8 (step 7 is protocol-only) | ruling 3; step 7's checklist section points to "Content identity" | open |
| A10, W8 (inbound links; generated props) | old numbering restored; item 2 says generated props gain an origin before the first ships, a checklist item at H4 | open |
| A12 (admin material edit) | item 4: damage and material edits never change a reference | open |
| T11 (same-tick priority) | item 2: the earlier by the ordering key | open |
| T9 (absent vs default `role`) | a test in spec v1's step | open |
| W10 ("no message carries a trusted id") | item 1 now scopes it to world files; `welcome` carries computed ids | open |
| BF6 (three "provenance"s) | not changed: §6 means placement provenance only | open |
| E11 (rig condition dropped) | §6.3 reverted to main | open |

**Open items outside this step's files,** each with its trigger:
- A4: `subcell_solids.md` §11.2 and `generation_harness.md` §8 restate `SpecId`'s form; they become links to §6 item 1.
  Trigger: the third planning session's sweep, or the next edit of either.
- W9: stale `place` and `imagination.spec` names in `boundaries.md` §4.1 and §5.3, `sim_core.md` §13,
  `generation_harness.md` §2, §5, §7 and `long_term_features.md`. Trigger: the third planning session's sweep.
- T6: `ip_marketplace.md` §5 restates the licence rule, and the origin and licence vocabularies have no contract
  marker in `docs/design/contracts.md`. Trigger: the content store step.
- W11: from S1, `subcell_solids.md` §3.1's `region_geometry` and the store both hold a region's authored parts.
  Trigger: S1.
- BF4: memory purge (`npcs_and_sem.md` O14 gate 5) needs which actor and session named an object. Trigger:
  `phase1/agents`.
- BF5: Maxim's teardown halves causal links whose name contains an imagined entity's name (read at Maxim origin/main
  2fa8a2f61, not run). Before it becomes a Phase 3 item, run it and search Maxim's plans and `DECISIONS.md`.
  Trigger: the agent line, before an NPC imagines.
- T8 (the IP gate keys on the name too): `generation_harness.md` §5.2 already keys verdicts on the `SpecId` and the
  name. T10 (an id lets a guest confirm exact geometry): accepted, recorded here.

**Word budgets after the fold:** `ip_and_licensing.md` 1,526 (main 1,580), `boundaries.md` 10,750 (main 10,750).

## Delta round

Filled after it runs.
