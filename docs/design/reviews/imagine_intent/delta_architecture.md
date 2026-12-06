# Step 6b delta round: Architecture lens

Diff read: `git diff 6e9d2d9 691af95` (the fold), in `<worktree>`, with the fold's files read at HEAD `fc4df8a`.

What I ran, read-only: `PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider tests/test_imagination.py
tests/test_ownership.py` (203 passed, 2 xfailed), `lint-imports` (11 contracts kept, 0 broken),
`scripts/lint_standards.py` (PASS, 0 findings). I also ran a probe in a Python process that fed planted source strings
to `tests/test_ownership.py::applier_outcome_writes`. No file was written.

Overall: the code folds are sound and stay in their layers. A2's scan fold closes the path I planted in round 1. The E2/T1
fold refuses a full region table at stage 2, before any request, as the owner ruled. A1 is deferred on the owner's
ruling. However, the trigger the fold wrote for A1 fires before the owner the ruling names exists (DA1). The other new
findings are about honesty and visibility.

## Status of round-1 findings (set by this reviewer, read from the tree)

| Finding | Status | Reason, read from the tree |
|---|---|---|
| A1 | **deferred** (owner's ruling, 2026-12-06) | `DEFAULT_BUDGET` is unchanged. `parse`'s docstring now says stage 1 holds only the count and the name's length, and that extent and mass are judged against `DEFAULT_BUDGET` "whatever `budget` says". `validate`'s docstring says its verdict is a record's only at the default budget. There is an open item in the README and an "Open:" clause in the roadmap's 6b row. Owner: the third planning session (O118). Trigger: as written it is not reachable (DA1), and the README still carries the overclaim (DA2). I accept the deferral itself as the owner's decision. |
| A2 | **fixed** | `OUTCOME_CALLS` gains `apply`. `applier_outcome_writes` now flags any `.topology`, `.damage` or `.heat` attribute, and any import of those names from another module. All four plants are in `test_the_applier_scan_catches`, and the real applier still scans clean (the test passes). I re-ran my round-1 plants and they are caught, and so is `getattr(imagination, "topology").apply(...)` (caught by the `apply` call). One alias form the scan predates still slips through, but it cannot write (DA3, NIT). |
| A3 | **deferred** | Open item in the README. Owner: "a step allowed to edit `sim_core.md` §5.1, with the owner's ruling". Trigger: the next per-record law, or the first action with both a stage 2 and a load. The reason is stated: nothing exercises the semantics today. The item lives only in this review's README (DA4, NIT). |
| A4 | **deferred** | Unchanged. Trigger as I gave it: `phase1/agents`, which retypes the port. Recorded in the README's "NITs left". |
| A5 | **deferred** | `Imagine.check`'s docstring no longer claims it is the stage-2 re-check; it now says it exists for the `Action` union and never runs (E7's fold). `region` is still ignored for an `Imagine`. Trigger: 6c's `TickBatch` or the next applier edit. Recorded. |
| A6 | **deferred** (owner's ruling) | The known gap's `closes_at` is still stale. The open item names the third planning session (O118). |
| A7 | **deferred** | Still stale: `sim_core.md` §13, `boundaries.md` §5's gate table and the roadmap's Phase 6 IP gate line. All are in the open item's list, which is owned by "the next edit of each, or the third planning session". This meets the bar. |

## BLOCKER

None.

## SHOULD-FIX

### DA1. `docs/roadmap.md` (6b row, "Open:") and `docs/design/reviews/imagine_intent/README.md` (open item "The imagination budget's home"): the deferral's trigger fires before its owner exists

**Defect.** The open item names the owner as "the third planning session (O118)". Its trigger is "before any host
passes an actor's budget to `parse`, or 6c's header, whichever comes first", and the roadmap row says "at 6c's header".
O118 (1), in `docs/design/decisions/boundaries.md`, says the third planning session "starts when step 6c merges".
So the "6c's header" trigger fires inside 6c, and the session named to act on it starts only after 6c's header has
frozen.

6c's brief does not carry the item either. `docs/plans/next_steps/6c_intent_log.md` has no mention of the budget. Its
header item (§3, lines 15 to 18 and 32) tells 6c to reserve a slot or ask the owner for "things that don't exist yet".
The imagination budget does exist, as a code constant, and it is not on that list. Round 1 A1 point 1 named exactly
this hand-off gap ("a hand-off that 6c's brief doesn't carry"). The fold added the trigger but routed it to an owner
who cannot see it in time.

**Failure scenario.** 6c's session reads its brief, which is the only context it gets. It freezes the header as
§6.3 lists it, without the imagination budget and without a reserved slot, and merges. The third planning session then
starts and finds that its trigger has already fired. Two things follow. Adding the budget to the header now needs the
format bump that 6c's brief exists to avoid. And until that bump, a replay cannot check the ceiling stage 2 judged
against: a change to `DEFAULT_BUDGET` between recording and replay changes outcomes, and the header cannot show why.

**Fix (unverified).** The owner ruled on who owns the deferral, so the author shouldn't settle this alone. Ask the
owner to choose between two options:
- **(a)** Drop "6c's header" from the trigger, and record in the open item that 6c's header will not digest the budget
  and that a later header bump will add it.
- **(b)** Put a line in 6c's brief: either a reserved header slot for the imagination budget, or "ask the owner", in
  line with that brief's existing rule for header members.

Option (b) touches a file outside 6b's list, so it needs the owner's go. Either way, the README and the roadmap row must
say the same thing.

## NIT

### DA2. `docs/design/reviews/imagine_intent/README.md` ("One budget." bullet): the overclaim A1 named is still there

Line 42 still reads: "stage 1 takes the caller's budget, so a stricter door is possible and a looser one is refused at
stage 2". The fold corrected `parse`'s docstring but left this sentence unchanged. A stricter door is possible only
for the primitive count and the name's length. A stricter mass or extent passed to `parse` is ignored, which is round 1
A1 point 2, and the fold's own docstring now says so.

**Failure scenario.** The README is the hand-off document. A host author who reads it gives `parse` an actor's
`Budget(max_mass_kg=50)` and believes it is enforced. A 400 kg object is then placed.

**Fix (verified by reading `parse` and `judge` at HEAD).** Change the sentence to say that stage 1 holds only the count
and the name's length, and that mass and extent are always `DEFAULT_BUDGET`'s. The note on `tests/_sim.py::imagine(budget=...)`
from round 1 belongs with it.

### DA3. `tests/test_ownership.py::applier_outcome_writes`: a plain `import simcore.core.topology as T` is unseen

The scan handles `ast.ImportFrom` only. Probe results:
- `import simcore.core.topology as T` returns `[]`, and so does `import simcore.core.topology`.
- A later `simcore.core.topology.X` is caught by the new attribute rule.
- `T.Paint(...)` under the alias is not caught.
- `T.apply(...)` is caught by the new `apply` call rule.

So the alias can hold Topology types but cannot apply a batch. The gap predates this branch, but the fold's notes say it
covers "any reach of topology". The real write path is closed.

**Failure scenario.** An edit aliases `import simcore.core.topology as T` in the applier to build requests itself,
which the scan exists to keep out (requests are `imagination`'s). The scan stays green.

**Fix (unverified).** Also walk `ast.Import` nodes for any name in `OUTCOME_MODULES - {"simcore.core.grid"}`, and add a
plant for it.

### DA4. `docs/design/reviews/imagine_intent/README.md` (open item "The per-record batch's semantics"): A3's deferral is findable only from this review's README

A1 got an "Open:" clause in the roadmap's 6b row; A3 got nothing outside the README. The trigger is "the next per-record
law". That law will likely come from the fire ladder or the kinematics steps, and those sessions read their briefs,
`sim_core.md` §5.1 and `checklists.md`, not step 6b's review folder. The owner is "a step allowed to edit §5.1", which
is not a named session that will look here.

**Failure scenario.** 6.1's session adds an ignition-on-impact per-record law that expects to see `damage.loads`'
crater in the same record, which tuple order used to give. It reads the pre-crater cells, nothing points it at the open
item, and the semantics are discovered by a test failure inside a tick.

**Fix (unverified).** Add a line to the roadmap's 6b "Open:" clause, beside A1's, or a `checklists.md` item, which the
fold already edits, citing the open item.

### DA5. `src/simcore/core/imagination.py::judge` and `grid.py::MaterialGrid._new_region`: Topology's region refusals are stated twice

The fold copies grid's capacity rule into `judge` (`len(grid.regions) >= MAX_REGION_ID`, the same rule as grid's `rid =
len + 1 > MAX_REGION_ID`), next to the name-clash rule that `judge` already copied. Today the two copies agree, and the
constant is now shared. The rule is still stated in two places, though, and grid's comment now names `judge` (a lower
layer describing a caller above it).

This is the owner's chosen fold, and it is not a band-aid in itself: a stage-2 refusal before any request is the right
place for it. But a third refusal reason added to `_new_region`, such as a reserved name, would again abort a tick from
inside the window until someone remembers `judge`.

**Fix (unverified).** Grid could own one predicate, for example a method returning the `Refused` a new region of this
name would get, or `None`. `_new_region` would raise it, and `judge` would re-raise it as `SpecRejected`. Trigger: the
next change to `_new_region`'s refusals. Recording the trigger is enough for now.

## Checked and found sound

- **E2/T1 layering.** `imagination` imports `grid` as `cells` and reads `cells.MAX_REGION_ID` at call time, so the
  test's monkeypatch reaches both `judge` and grid. The import goes downward and `lint-imports` is green. The refusal
  comes before materials and geometry, so no request is made, and the new test shows the tick and the other record
  standing. Only one `NameRegion` is made per imagine record, and each record's batch is applied before the next record
  is judged, so the per-record count is exact.
- **Making `grid.MAX_REGION_ID` public.** It is used by `grid`, `imagination` and two tests. The only other mentions
  are the round-1 report (verbatim) and the README's fold note. The rename leaves nothing stale.
- **`Imagine.__post_init__` (T2).** `type(p) in {Box, Cylinder}` is exact-type membership, which is the stated intent.
  It is a core invariant on the typed action, so it lives in the right place.
- **`max_name_chars` capped at `IDENTITY_KEY_CHARS` (W3, T4).** The bound comes from `checks`, the narrowing's one owner,
  rather than a second literal. The README's corrected narrowing claim matches the code.
- **Scope.** `grid.py` is outside the brief's list on the owner's ruling, and the README lists it. The remaining fold
  files are tests, the review README, `checklists.md` (marking the item done) and the roadmap's 6b row.
- **Honesty of the fold table.** It is labelled as the author's account and leaves statuses to the reviewers (O25).
  Each claim in it that I checked against the tree held, apart from the README sentence in DA2.
