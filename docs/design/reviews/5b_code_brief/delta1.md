# Delta round: fold 1 of the 5b code brief (bfa78e4..5201ac8), Executor + Architecture + Wire integrity

Read-only; exit-test lines run under bash 3.2, sh and zsh; every newly allowed file, `TEMP_TARGET`, `rules.md`
"Scope", `bodies.md` §7.2/§12, `conftest.py` and the sibling briefs checked.

## Statuses (read from the tree)

- E1 fixed: five new test files are required to be new against origin/main and run, and the Godot step runs the decoder test. The golden check is weak (N1 below).
- E2 fixed: a branch per PR, a review, a gate PASS, checklist items closed, and the roadmap row records merged parts.
- E3 fixed: a "shape" rule, and the starting shape moves every shape into (2).
- E4 fixed: every file it named is allowed. The new kindle module is not (N2).
- E5 fixed ("decode").
- E-N1 fixed (the switch is dropped). E-N2 fixed ("on the step's last PR's branch, before it merges").
- E-N3 fixed: the `grep -i 'sem-5a'` check returns nothing today, and the merge subject from `phase1/sem-5a` will match it.
- E-N4 fixed: `TEMPORARY(phase1/torch-pilot)` matches `TEMP_TARGET`, and phase 1 is open.
- E-N5 fixed. E-N6 fixed.
- E-N7 rejected. The reason holds: `ASSETS_LICENSE.md` exempts only `content/poc/`, so `content/items/` is rights-reserved by default, and no new asset is introduced.
- A-S1 fixed. The rule is marked as the brief's own, and the body instance, archetype, item, item-number and need formats are listed. Coupling files are still missing (N4).
- A-S2 fixed. Item types are under `content/items/`, and locating `content/` is put to the owner with the cut, which is an acceptable stop.
- A-S3 fixed: `inputs.py`, `writers.py`, `world.py`, `deposit.py`, `law.py`, `stepping.py` and `stimuli/` (if it exists) are all listed, and all the named modules exist.
- A-S4 fixed (`core/items.py` is separate).
- A-N1 fixed. A-N2 fixed. A-N3 fixed. A-N4 fixed (`contracts.md`).
- W1 open (with the owner): §6.2 and `sem_stimuli.md` §11.1 still disagree.
- W2 fixed: the lifecycle record kinds are in the format list and in part (2).
- W3 fixed. W4 fixed (`rules.md` "Scope" allows records and their indexes, and the brief cites it).
- W5 partly fixed, so open. The withholding half is fixed: the encoder takes the viewer, and step 7 has a plant. The late-join half is still open: checklist l.344 ("a session that connects after a join gets every appearance row") has no matching item in "Step 7", although only the push loop knows when a session connects.
- W6 open. The instruction sits in the wrong brief. `imagination_budget.md` l.47 and l.59, `6_1b_torch_pilot.md` l.27 and `chemistry_v1.md` l.62 still tell their sessions to re-record `tests/fixtures/replay/v0/`. A session that merges after 5b reads its own brief, not 5b's, so the overwrite of the refusal fixture that W6 describes can still happen. The trigger should be on those briefs, or recorded as an open item with a trigger.
- W7 open (with the owner).
- W8 fixed. W9 fixed.
- W10 deferred. The reason (the file is outside this branch) and the trigger (step 7's session corrects its brief against O172 R4) are acceptable.
- W11 partly fixed, so open. The switch and the golden are addressed (but see N1). Still nothing names `join`, `leave` or the lifecycle record kinds, and a test file that exists but is near-empty still passes.
- W12 fixed.

## New findings

**SHOULD-FIX N1. `5b_code.md::Exit test`: the replay-golden count can't tell 5b's golden from anyone else's, and the `v0` check is gone.**
`test "$(ls -d tests/fixtures/replay/*/ | wc -l)" -ge 2` evaluates `"       1" -ge 2` today and fails correctly. But the brief itself says the SEM 5a half "may have taken the intent log's next version". By `bodies.md` §12's own rule, a log-version move keeps the old golden as the refusal fixture and records a new directory. Failure scenario: 5a moves the log to v1, keeps `v0/` and records `v1/`. 5b then moves the log to v2 and never records its golden, or re-records `v1/` in place and destroys the fixture that refuses v1. The count is still 2 and the line passes. The fold also dropped the old `test -d tests/fixtures/replay/v0`, so nothing names a kept fixture any more. The line needs to compare with origin/main's directory count, and check that origin/main's directories are all still present.

**SHOULD-FIX N2. `5b_code.md::Scope` (kindle) against `::Files you may touch`: the new module the brief demands is not an allowed file.**
Scope requires the `kindle` deposit "in a module of its own so the roadmap's file entry flags nothing permanent". The file list allows only `deposit.py` and `exposure.py` for "`kindle`'s interim deposit", besides `body/` and `items.py`, and a fire source is neither. Under `rules.md` "Scope" ("touch only the files your brief lists"), the session either creates the unlisted module, which is out of scope, or puts the marker in `deposit.py`. The second makes the roadmap flag a permanent file, which the fold meant to avoid. Name the module (e.g. `core/kindle.py`) in the list.

**NIT N3. `5b_code.md::Exit test`: `client/tests/unit/test_bodies_decoder.gd` goes against the tree's convention.** The wire decoders' tests are in `client/tests/unit/net/` (`test_wire_fixtures.gd`, `test_net_session.gd`). `run.gd` recurses, so either location runs. But the exit test hard-codes the top-level path, so a session that follows the convention fails `test -f`. The brief's "keeping the name" clause covers splitting a file, not moving it.

**NIT N4. `5b_code.md::Then measure` ("shape moves once"): the format list is written as exhaustive but misses two formats.**
- The coupling files (`data/needs/couplings/<name>.yaml`, `bodies.md` §8, `boundaries.md` §6.3 l.441) are versioned data that part (2) reserves members for, yet they are not listed.
- The wire protocol and its registry are covered only by the separate "Protocol 1" bullet.

A reader could take the list literally and move the coupling format twice. Otherwise the rule is consistent with CLAUDE.md's versioning rule: readers stay strict per version, a part-(2) log on part-(3) code is refused loudly through the header's `laws` value, and the empty-member clause sends the undefined case to the owner.

**NIT N5. `5b_code.md::Exit test`: the pytest line runs without `MAXIM_OVERDRIVE_ALL_TIERS`.** `conftest.py` l.16-18 skips 0.1 m and 0.05 m there. So `tests/test_cross_tier.py`'s body cases run at 0.2 m alone, and a cross-grid miss passes this line. The gate sets the variable and still catches it; set it here or say the gate carries the bar.

**NIT N6. `5b_code.md::Scope` (Replay): "stays committed ;"** has a stray space.

**Checked, no finding:**
- The `for` loop is correct under `set -e` in bash 3.2, sh and zsh. A file that exists on origin/main exits 1, a missing file exits through `test -f`, and when every file is new the loop finishes and the script carries on: the trailing `&&` list's non-zero status doesn't trip `-e`.
- None of the four Python test files exists on origin/main.
- `godot_check.py` runs `res://tests/run.gd`, which collects `unit/` recursively.
- The checklist "Step 7" lines read as a correct plant: one shared view, and the two-session test goes red.
- The roadmap edits are correct: #147 is dropped, O176 is added, and the stale clause is cut.
- Brief length: 1,801 words, under the plan budget of 2,500.

**Summary:** no BLOCKER. Two SHOULD-FIX items (N1, N2), both one-line fixes, and four NITs. W1 and W7 stay with the owner. W5 (late-join), W6 and W11 are still open in part. W6 is the one that can still cause damage, because its instruction is in a brief its reader never opens.
