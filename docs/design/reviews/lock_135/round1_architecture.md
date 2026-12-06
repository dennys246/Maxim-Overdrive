# lock-135, round 1, Architecture lens

Reviewer: Architecture. Diff: `git diff d12627c..HEAD` (b490905, c5541cf, 9fd6d01) in `.worktrees/lock-135`. Brief:
`docs/plans/next_steps/2r_lock_135.md`. I edited nothing in the worktree. My scratch copy is
`<scratchpad>/review-arch/` (a `git archive` of HEAD, plus import-linter 2.6's wheel, downloaded with `pip download`
into that directory and not installed).

**Summary:** no BLOCKER. Three SHOULD-FIX (A1 to A3) and two NIT (A4, A5).

## Findings

### A1 SHOULD-FIX: lesson 61 says the opposite of what happened

`docs/lessons/61-a-fix-that-arrives-as-a-deprecation-keeps-a-strict-gate-red.md` (its title and first sentence, and
the copy generated into `docs/lessons_maxim_in_games.md`)

**Defect.** The title says the gate "can't tell that from the defect", and the body says the failure "looks the same
as the defect still being there". Both are false.
- While the defect is present, the gate reports `XFAIL`, and the suite stays green.
- On 1.3.5 the gate reported `FAILED`, with a `DeprecationWarning` traceback, and the suite went red.

Those are two different outcomes. They differ because `raises=AssertionError` is narrow, which is exactly the job
CLAUDE.md's strict-gate rule (B34) gives `raises=`: "a precondition the gate needs raises something other than its
`raises=` type". The gate told the two cases apart correctly. What the deprecation did was stop the gate from flipping
cleanly to `XPASS`, so the owner had to rule on it. That is a real lesson, but it is not the one the title states.

**Run.** I restored `d12627c:tests/test_maxim_fixes_pending.py` into my copy and ran it with the worktree's venv
(pymaxim 1.3.5): `4 failed, 2 passed`.
- `test_a_world_time_of_zero_is_a_time` is `FAILED` with `DeprecationWarning: CostTracker.record(timestamp=...) is
  deprecated and ignored`, not `XFAIL`.
- The warning fires in `record(timestamp=1.0)`, the gate's first call, not in `get_totals(now=0.0)`. The lesson
  implies `get_totals`. That error is small, but it sits in the evidence.

**Failure scenario.** Lessons are "the evidence base for pushbacks to Maxim" (CLAUDE.md). A later session reads
lesson 61 and concludes that strict gates under warnings-as-errors can't tell a deprecation from a live defect. It
then widens `raises=`, or adds a `filterwarnings` exemption to the gates, to "make them distinguishable". Either
change weakens the guard that worked here, and B34 exists to prevent exactly that.

**Fix (unverified).** Retitle the lesson along the lines of "A fix that arrives as a deprecation fails a strict gate
rather than flipping it to XPASS". State that the narrow `raises=` is what made the failure distinguishable. Correct
the call that raised (`record`). Keep the consequence: read the exception, and a deprecation needs a ruling.

### A2 SHOULD-FIX: B19 still states the old pin and the reason for it

`docs/standards_backlog/B19-separation-of-concerns.md`, item (1), and the copy generated into
`docs/standards_backlog.md`

**Defect.** The row reads "runs import-linter (pinned 2.6, the newest beside pymaxim's `rich<14` cap)". After c5541cf
the pin is 2.17 and the cap is gone. The import-linter version is now stated in two places: the pin in
`pyproject.toml` and a prose copy in B19. The prose copy went stale on this branch, which is the drift that the "one
owner per contract" rule is there to prevent.

**Failure scenario.** A reader auditing B19, or a later lint-guards pass, takes the layer-contract guard to run on 2.6
under a cap that no longer exists. A future session reasoning about which contract types are available (for example
`acyclic_siblings` or `broken_contract_guidance`, both newer than 2.6) reads the wrong version off B19.

**Scope.** `B19` is not in the brief's "Files you may touch" list. So either the owner allows a one-line edit to the
record (the fix the rule asks for is to link to `pyproject.toml` rather than restate the version), or the PR body
records the stale line and names who fixes it.

`docs/design/boundaries.md:752` ("As built in 3a (2026-11-19): import-linter 2.6 …") is a dated as-built note, and
the closed OD-I6 roadmap row's "stay on 2.6" is history. I judge both acceptable as written.

### A3 SHOULD-FIX: 2.17 changes how `forbidden` reads a contract; the check proves only today's contracts

The finding is about `pyproject.toml`'s comment on the import-linter pins (`[project.optional-dependencies].dev`), the
claims in c5541cf's commit message, and `docs/design/sem_stimuli.md` §7.3.

**Defect.** I diffed import-linter 2.6 against 2.17 (`contracts/*.py`).
- **`forbidden`.** 2.17 adds `_modules_overlap`. With `as_packages` true, any source and forbidden pair where one
  module contains the other is now silently skipped (`forbidden.py:121`). 2.6 searched every pair.
- **`layers`.** 2.17 now refuses, at validation time, a layer whose modules contain each other.
- **`protected`.** 2.17 queries the protected package as a whole, but it still sees direct imports only.

Today's 11 contracts have no overlapping pair (I checked each `source_modules` against its `forbidden_modules`), so
"11 KEPT, same as before" is true. It is not enough to support the new comment's rule, "raised only when lint-imports
reads every contract the same". Identical output on today's code says nothing about how a contract added later is
read. Separately, `sem_stimuli.md` §7.3 designs five future contracts on the stated premise "In import-linter 2.6 …",
and that is now a version the repo doesn't install.

**Failure scenario.** A later step writes a `forbidden` contract whose source package contains one of its forbidden
modules. One example is a source of `simcore.core` with a forbidden list that includes `simcore.core.body.store` and
leaves `as_packages` at its default. On 2.17 that pair is skipped without a word, the contract reports KEPT, and an
import it was written to ban passes the gate. The mutation proofs in c5541cf (`import maxim`, `import http.client`)
exercise `forbidden` and `protected` only on non-overlapping pairs, so they could not catch this.

**Fix (unverified as to wording).**
1. Name the semantic change in the PR body and in the pyproject comment: "2.17 skips overlapping source and forbidden
   pairs; no contract here has one."
2. Defer a re-check of §7.3's premise to its build step (5b, `body-protected`, and `phase1/agents`, the
   `agents-reads-body-frames` contract), with that step as the trigger.
3. Optionally, add a backlog row or test (B66 is reserved) asserting that no `forbidden` contract has an overlapping
   pair.

`sem_stimuli.md` is outside the files list, so the deferral goes to the owner or the lane that owns it.

### A4 NIT: two documents still cite the deleted module as live

- `docs/maxim_upstream/joint_plan_DRAFT.md:77`: JP14 lists `tests/test_maxim_fixes_pending.py` with the status
  "exists; the 1.3.5 flip is intended".
- `docs/lessons/41-…md:11`: "`tests/test_maxim_fixes_pending.py` holds OD-I1, OD-I3 and OD-I6 red".

The brief's exit grep covers only `tests scripts src pyproject.toml`, so it misses both.

**Failure scenario.** The upstream lane quotes JP14 to Maxim as an existing mechanism after the file is gone.

**Trigger.** The joint plan belongs to the upstream lane (O77, brief 3; "Not yours"), so this goes in the PR body as a
note for that lane. Lesson 41 is a dated record and can stay. An `amended:` pointer to lesson 61 would be the
records-layout way to mark it, at the author's choice.

### A5 NIT: reserved ids still to release

O142, B66 and B67 are unused on this branch. The brief says to release them in the PR body. Noting it so it isn't
lost; nothing to fold in the tree.

## What I checked and found sound

- **Scope.** The branch touches only the brief's files, plus the records for O141 and lesson 61 and their generated
  indexes. Each regenerated index header changed with its records, consistent with `records.py index`.
- **The lockfiles.** `pymaxim 1.3.4 → 1.3.5` comes in its own commit. The import-linter commit moves only grimp, import-linter and rich, plus
  `# via` comments, in both lockfiles. numpy and scipy are untouched. The header lines are kept. Installed:
  pymaxim 1.3.5, import-linter 2.17, grimp 3.20, rich 15.0.0.
- **Retiring the gates.** Deleting the gate module follows CLAUDE.md ("when the fix lands the gate flips and must be
  removed") and the brief. OD-I1 closes on an owner ruling (O141) that records the alternatives the owner declined
  (keeping a plain regression test on the salience sites, or a Phase 3 item against D-WC5). That is a decision, not a
  silent deferral.
- **Residual risk the owner accepted.** With the gates gone, nothing here would catch Maxim reintroducing
  `allow_pickle=True`. The owner accepted that by retiring the gates, and I raise no finding on it.
- **The roadmap rows.** OD-I1, OD-I3 and OD-I6 each carry **Done:** with 1.3.5. OD-I1 cites O141 and does not claim
  "fixed". The next-steps row for this step already exists on main (`docs/roadmap.md:124`).
- **O141.** Its content matches the measured behaviour. Its owner section is empty, which suits a ruling with no
  design section of its own.
- **The pyproject comment.** It no longer carries a stale "raise when pymaxim lifts its cap" instruction. A3 covers
  what it now claims.
- **The review record's stop rule.** `docs/design/reviews/lock_135/README.md` was committed before the round, per
  `rules.md`.
- **The layers contract on 2.17.** It contains no nested modules, so the new validation in `layers` doesn't affect it.
