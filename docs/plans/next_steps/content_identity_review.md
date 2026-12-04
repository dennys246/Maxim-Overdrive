# The content-identity review, before the log freezes (`phase1/content-identity-review`)

The roadmap's Phase 1 requires `docs/design/ip_and_licensing.md` §6 (content-addressed spec ids and a provenance
record per placement) to be reviewed before the intent-log header, protocol v0 and save v0 freeze. It is still a
note, not a reviewed design (its status line). Step 6c freezes `intent_log` v0 and records the first golden, so
this review runs now, beside steps 6a and 6b, and merges before 6c starts (O118). It is design only: no `src/`,
`tests/` or `data/` change. Follow [`rules.md`](rules.md).

**Your one job:** turn §6 into a reviewed contract, so 6c knows which slots the v0 header carries, and every item in §6
has a step that builds it.

## Scope

1. **Review §6's five items** (`SpecId` by content alone; provenance and licence as a separate record per placement;
   the spec reader's closed keys; region identity on the wire; material ids not a creator namespace), and §7's open
   questions where §6 depends on them, with the lenses the note names.
2. **For each item, a decision:** in v0 or not; if in, its one owner section (`boundaries.md` §6.3 for the header,
   `boundaries.md` §6.2 for a record field, `tile_and_client.md` §3.3 for client messages, step 9's save for the spec
   store) and the step that builds it (6c,
   step 7, step 9, or a later one). `place` today keeps only a name and a mask and drops the spec (§6 item 1); say
   which step gives it a spec store, and whether 6b's `imagine` record carries the `SpecId`.
3. **The header's part:** list the exact slots 6c's header carries for the initial spec store and provenance (§6 item
   4), so 6c builds them without a migration later (O114's reason).
4. **The contract edits, in place:** `ip_and_licensing.md`'s status line and §6 as folded, and the owner sections the
   decisions name. An existing design document doesn't grow: cut or move text to make room, and if a contract can't
   fit, ask the owner where it goes.

**Not yours:** building anything; the marketplace (§5, §8: Phase 8's decision); the IP gate (Phase 6).

## Files you may touch

`docs/design/ip_and_licensing.md`, `docs/design/boundaries.md` §6.2 and §6.3 and `docs/design/tile_and_client.md` §3.3 (in
place, only where a decision changes them), `docs/plans/next_steps/6c_intent_log.md` (the header slots and
any record field the decisions rule into v0), `docs/plans/checklists.md` (a test per mechanism, in the step that builds it),
`docs/roadmap.md` (the Phase 1 bullet on this review, and this step's row), and `docs/design/reviews/content_identity/`.

## Review

A design review (`docs/code_review.md`, "Design reviews"): Executor and Architecture, plus the note's own lenses,
Bio-faithful integration, Trust boundary, Wire integrity, and Determinism and replay. **Stop rule for paper
rounds:** round 1, its fold, one delta round on the fold's diff. If the delta round finds new BLOCKERs in text the
fold added, stop: with the owner's acceptance, mechanism findings move to the building step's checklist, each
deferred by a reviewer with that step as its trigger, and contract BLOCKERs fold or go to the owner (CLAUDE.md,
"Review finds; it doesn't design").

## Reserved ids

O137 and O138, lesson number 60, B64 and B65 (O118).

## Exit test

```bash
set -e
F=docs/design/ip_and_licensing.md
! grep -q 'note, not a reviewed design' $F || exit 1   # `set -e` ignores a bare `!`
test "$(wc -w < $F)" -le "$(git show origin/main:$F | wc -w)"
ls docs/design/reviews/content_identity/*bio* docs/design/reviews/content_identity/*trust* >/dev/null
git diff --quiet origin/main -- src tests data
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read.
