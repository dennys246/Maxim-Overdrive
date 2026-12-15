# Delta round, Wire integrity: the third planning session's draft

**Trees:** round 1 read `65502c6811b37c3f0844f3c8daa49abcef87c280`; this round reads the fold, tree
`b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (staged, uncommitted; `git write-tree` in the worktree gives it), on
`origin/main` `91120b1`. **Date:** 2026-12-12. **Reader:** Wire integrity (`docs/code_review.md`). **Read:** the delta
(`git diff 65502c68… b62f33bf… -- . ':!docs/design/reviews/planning_3/round1_*'`), `fold1.md`, the README's stop rule
and Round 1 section, and, as the charter asks of this lens in a delta, the sections outside the diff that use a contract
the diff changes (`tick_digest.py`, `imagination.py`, `spikes/specgen/`, `spikes/specgen1c/`, `fire_solid.md` §5.4,
`torch_pilot.md` §9.4, the format declarations under `src/`). Under the stop rule this is the last round: no new
BLOCKER was found, so nothing goes to the owner from this lens.

## Statuses of round 1's findings (O25, read from the tree)

| Id | Status | Evidence |
|---|---|---|
| W-S1 | fixed | `7_protocol.md` "Start" adds 6.0b with the reason (§5.6's `FuelStore`); the roadmap's next-steps row 7 reads "after 5b's code, 6.0b, the store and the budget"; README line 60 says the same. |
| W-S2 | fixed | `k1_shift.md` item 4: a wire carrier is a protocol bump end to end (both decoders, new wire fixtures, the old kept and refused); its files add `client/addons/engine/net/`, `client/tests/fixtures/wire/`, `scripts/wire_fixtures.py` under that condition; the collision list names the protocol; the new Q4 paragraph takes the next version after 5b's or step 7's. `7_protocol.md` "Either way" takes the next after whatever merged, never a used number. |
| W-S3 | fixed | `7_protocol.md` item 3, "The bump's breaks": the golden re-recorded on CI's Linux image with the break named; protocol-0 wire fixtures kept and refused by a test; `tests/fixtures/replay/` in its files. A residual wording gap is WD-N3. |
| W-S4 | fixed | Item 2 reads `data/server/` through a gate in `adapters/loaders.py` with a versioned `Format`, a gate row, a refusal test and format goldens; files add `loaders.py`, `scripts/lint_inputs.py`, `tests/fixtures/formats/`. Formats are declared beside their owners (`limits.py:26`, `intent_log.py:153`, `tiers.py:22`), so a host-side `Format` needs no file the brief lacks. |
| W-S5 | fixed | SEM item 2 tells the open 5b design session its "intent log v1" becomes the next after the half's; item 6 (under (a) only) names its vocabulary bump and takes the next; K1 reads "the next vocabulary version"; 6.0b takes the next log version after whatever merged. Residual under answer (a): WD-N1. |
| W-S6 | fixed | 6.0b item 7: "a fuel-free run's per-tick digests are unchanged", the golden's header changes with items 4 and 5, re-recorded on Linux with the break named. A pre-existing README line now contradicts it: WD-N2. |
| W-S7 | fixed | Each line checked at base. 6.1b: the four `def test_…` names exist today (`test_cross_tier.py` ×2, `test_act_validation.py` ×2), so the loop fails at base. Step 7: `grep -qn intent_result docs/generated/protocol.md` returns 1 today. Store: the `^SCHEME` comparison with `origin/main` is equal at base, so it fails (an edge is WD-N4). The `-k` lines are replaced by named new modules guarded by `git cat-file -e origin/main:…`; none of the eight (`test_chemistry`, `test_fuel_objects`, `test_solid`, `test_pilot`, `test_kinematics`, `test_sem_lanes`, `test_content_store`, `test_exit_script`) exists on `origin/main` or in the tree. Under `set -e`, `test -f X; git cat-file … && exit 1` behaves as intended (a failing left side of `&&` doesn't trip `-e`). |
| W-S8 | fixed | `8_tile.md` item 4: the exit script drives a launched host over the socket through `main.tscn`'s `NetClient.open`, tested in `tests/test_exit_script.py`, which the exit test requires to be new and runs under `MAXIM_OVERDRIVE_GODOT=1`. **The `.open(` grep: I accept its rejection.** A text match can't show the address is the launched host's, and it would pass on a `NetClient.open` aimed at anything; a test that launches the host and plays the script through the shipped scene is the stronger check, and it is in the exit test. What no exit-test line can show is that `test_exit_script.py` goes through `main.tscn` rather than a test harness; that stays with step 8's Wire integrity reader, which the brief's review list includes. |
| W-S9 | fixed in `src/`; `spikes/specgen1c/` deferred | Item 3 removes `validate`'s default; the exit grep now covers all of `src/` except the definition line (at base it lists `simulation.py:27,194`, `imagination.py:167,274`, `applier.py:104`, so it fails). `spikes/specgen1c/parts.py` and its two tests are deferred, reason: stage 1c (#128) is running and owns those files, and they keep working while `DEFAULT_BUDGET` survives as item 3's test-only value; trigger: stage 1c's next build step, recorded as its open item. The fold's new item-3 sentence leaves one caller unlisted: WD-S1. |
| W-N1 | fixed | `7_protocol.md` "Either way": "TP11's tick-past-2³² refusal is as the 5b design leaves it"; neither branch assigns it. |
| W-N2 | fixed | `9_save_v0.md` item 7 states at §14 whether a segment's header names its save, a log bump with migration if so; `intent_log.py` in its files. |
| W-N3 | fixed | SEM item 5 has `Recorder` write the world's slots with a test that a recorded header's slots equal the replaying world's; the exit grep covers `recorder.py`, whose `dict(EMPTY_SEM)` (line 49) makes it fail at base; the slot test lives in the new `test_sem_lanes.py`. |

## New findings

### WD-S1 SHOULD-FIX: the budget step removes `validate`'s default, and a `spikes/specgen/` caller relies on it

`imagination_budget.md::Scope` items 3 and 4, `::Files you may touch`.

**Defect.** The fold's item 3 adds "`imagination.validate` … takes the budget from its caller with no default".
`spikes/specgen/protocol.py:264` calls `validate(_judging_grid(dx_m), dict(spec), tuple(offset))` with three
arguments. Item 4 names only `burn.py` and `score.py` (the files importing `DEFAULT_BUDGET`), and the files list
allows `spikes/specgen/` "(the import only)", so the brief's scope forbids the one edit the change forces. The other
three-argument callers are under `tests/` (`test_validation.py:636`, `test_imagination.py:36`, `test_constructors.py`,
`test_scene_v1.py`, `test_extremes.py`), which are in scope. Found by `grep -rnE 'validate\(' tests/ spikes/ src/`.

**Failure scenario.** The session removes the default; `place_verdict` raises `TypeError`, so
`tests/test_imagination_corpus.py` (which reaches it through `tests/_spec_corpus.py::_spike("protocol")`) goes red in
the step's own exit test. To fix it, the session must edit `protocol.py` beyond an import, which its files list
excludes, and `protocol.py` is part of stage 1b's recorded scoring code (`check_frozen`, `sha256_file` in the same
module), so an unannounced edit there is the kind of change item 4 says to tell stage 1b's session about. It stops and
asks, or quietly widens its scope.

**Fix (unverified).** Item 4 names `spikes/specgen/protocol.py::place_verdict` as a caller that passes the data
budget, and the files list reads "`spikes/specgen/` (the budget's callers)"; the "tell its session" sentence covers it.

### WD-N1 NIT: under answer (a), a merged 5b design keeps version numbers the SEM half has spent

`sem_5a_half.md::Scope` items 2 and 6, `::Files you may touch`.

**Defect.** Item 2's fix for W-S5 tells "its session" that the design's "intent log v1" (`bodies.md` §6.1, §14)
becomes the next. Under (a) the half starts after the 5b design merges, so that session has closed and the stale
numbers (and §6.1's vocabulary v1 set, `kindle`, `join`, `leave`, which under (a) the half partly takes) sit on `main`
in a design no brief edits: `bodies.md` (or wherever Q1 moved those sections, such as `sim_core.md` §14) isn't in the
half's files.

**Failure scenario.** 5b's code session reads the merged design, builds "vocabulary v1" and "intent log v1" as stated,
and meets `Header.read`'s exact-equality refusal only when its fixture runs, or ships a second meaning for a number.

**Fix (unverified).** Under (a), the half corrects those version numbers in place in the merged design's owner
sections (add them to its files under (a)), or the 5b code brief (question 4) carries "take the next after whatever
merged".

### WD-N2 NIT: README question 6 promises a 6.0b digest scheme bump that 6.0b's item 7 now rules out

`docs/design/reviews/planning_3/README.md::question 6` (pre-existing text, contradicted by the fold's W-S6 text).

**Defect.** Question 6 says 6.0b and the store bring "two digest scheme bumps, each named". `SCHEME` is hashed into
every per-tick digest (`tick_digest.py:96`, `parts = [_text(SCHEME), …]`), so a 6.0b scheme bump would change every
fuel-free digest, against the fold's item 7 ("a fuel-free run's per-tick digests are unchanged") and `fire_solid.md`
§5.4 ("Empty tables add no bytes"). The 6.0b brief itself names no scheme bump; only the store's does.

**Failure scenario.** The owner rules question 6 on "two bumps"; 6.0b, reading the README, bumps `SCHEME` and fails its
own item 7, or the store, expecting 6.0b's bump, compares against the wrong base scheme.

**Fix (unverified).** Question 6 reads "one digest scheme bump, the store's; 6.0b's fuel members add no bytes when
empty (§5.4)".

### WD-N3 NIT: step 7 keeps "the protocol-0 fixtures", but its old version may not be 0

`7_protocol.md::Scope` item 3.

**Defect.** The fold's "Either way" bullet lets 5b or K1 bump the protocol first; item 3 still says "the protocol-0
wire fixtures … stay committed and a test refuses them by version". If 5b's bump made protocol 1, the fixtures step 7
supersedes are protocol 1's.

**Failure scenario.** Step 7 keeps and tests the protocol-0 set, and regenerates 5b's protocol-1 fixtures in place, so
no committed fixture proves a protocol-1 client refused.

**Fix (unverified).** "every earlier version's wire fixtures stay committed, each refused by version in a test".

### WD-N4 NIT: the store's scheme check passes on a stale branch without the store's bump

`content_store.md::Exit test`, line 2.

**Defect.** The line compares the branch's `SCHEME` with `origin/main`'s. If another step bumps the scheme on `main`
while the store's branch hasn't merged `main` and hasn't bumped, the two differ and the line passes.

**Failure scenario.** The store forgets its scheme bump; it runs its exit test before merging `main` after a
scheme-moving merge (K1's region member or 5b's), and the line is green.

**Fix (unverified).** Precede it with `git merge-base --is-ancestor origin/main HEAD` (the branch contains `main`), so
the comparison is against the base the branch is built on.

## Counts

Round 1 statuses: fixed 12 (W-S1 to W-S8, W-N1 to W-N3, and W-S9 in `src/`), with W-S9's `spikes/specgen1c/` half
deferred (stage 1c's, trigger its next build step); rejected 0; open 0. W-S8's proposed `.open(` grep: rejection
accepted.

New: BLOCKER 0, SHOULD-FIX 1 (WD-S1), NIT 4 (WD-N1 to WD-N4).
