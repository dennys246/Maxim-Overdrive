# Architecture, delta round 3: 6.0b PR (2)'s fold (567557d6)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| A1 (BLOCKER) the shipped path crashes, the store has no caller | deferred (owner's ruling (c)); trigger: the commit in which Simulation owns the store | The strict red gate `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` still runs XFAIL (3 xfailed in my run). No new refusal code was added |
| A2 (BLOCKER) no declared writer for the fuel tables, `fuel_pending` not retired | deferred (owner's (c)); trigger: the digest commit | The fold left `fields.py` and the `checklists.md` "digest commit" item alone |
| A7 (NIT) the limits and components have two holders | deferred; trigger: Simulation owns the store | The `checklists.md` line is still there, unchanged |
| A3–A6, Ad1–Ad6 | fixed (unchanged) | The fold's diff does not regress any of them. The new `inputs.build` comment keeps Ad1's true claim (a header names only a built simulation's world, `recorder.header_of`). Its new clause, that `Scene.from_dict` "has judged the extent and overlap with solid primitives", is true: `scene.py:426-429` runs `check_entries` with `extent_m` and `solids` |
| Ae1 (SHOULD-FIX) a fourth `too_small` producer | fixed | `scene_fuel._seen_by_overlap` raises `RefusalCode.OUT_OF_RANGE`, the code subcell_solids §11.3 gives zero volume. `out_of_range` carries the `_L` class (`refusals.py:204`), so a loader may produce it. I put `TOO_SMALL` back: 6 failed in `test_scene_fuel.py` + `test_inputs.py`, matching the commit's claim. Then I restored it. In src, `too_small` is now produced only by `scene._check_volume` and `imagination.py:247`, and §11.3 already accounts for both |
| Ae2 (NIT) the primitive floor sits in the fuel entries' check | deferred; trigger: B67's trigger (V6's scene check, or the first branch that adds a game scene) | B67's body now says that when the rule lands, the floor and the two-cell rule are one thickness check where primitives are made (#200 delta 2, Ae2). That names the finding, gives a reason (the rule lands in that place) and a trigger. It is acceptable for a NIT |
| Ae3 (NIT) stale "B95" and `store_fold.md`'s withdrawn clause | fixed | The docstring now cites B67. grep finds no B95 in `src tests scripts docs` outside `reviews/`. The `store_fold.md` A1/W1/D3/E1/T1 row marks the clause false and withdrawn and points to `store_delta_fold.md` Ad1 |
| D tag (owner, 2026-12-26), checked because the cut touches a contract under my lens | done as ruled (the author's action; confirmed from the tree) | See "The one-word cut" below |

### The one-word cut and the D tag

- **§1.2 now reads "(D, DP probe f)".** It matches the form of every other DP citation in fire_solid (lines 100, 180, 222: "(D, DP FS-S6 …)" and so on).
- **The word count holds.** With `len(text.split())`, fire_solid.md counts 5,903 in my copy and in `<R>/tree`. I rebuilt c4b58c4a's two lines by string replacement (the base "(DP probe f); the" and "judged on its geometry") and also got 5,903, so the net change is exactly +1 −1.
- **The cut loses no rule.** §1.3 now reads "A fuel object may not overlap another fuel object, or a scene's solid primitives as authored (O280), by over 1 mm, on its geometry, never its box". Every operative part survives:
  - who (fuel against fuel, and fuel against authored primitives);
  - the threshold (over 1 mm);
  - the metric (geometry, not box);
  - the contrast with today's box footprint refusal.

  The bold lead "Overlap and contact are judged on present geometry in µm" still carries the verb, so "judged" was redundant. No document outside `docs/design/reviews/` quotes the old phrase. The two review files that quote it (`fire_solid/fold_delta1.md`, `fire_solid/delta2_wire_trust.md`) are historical records of the text as it stood then, not restatements of the contract.

## What I checked

- **Read.** `BRIEF.md`, `commit.txt`, the whole of `diff.patch` (the 18 files), `store_delta2_fold.md` including "With the owner", and my delta-2 report.
- **Design and code read.** fire_solid §1.2–§1.3, subcell_solids §11.3, `refusals.py`'s class table, `scene_fuel.py`, `scene.py::_check_fuel`, `gate_rows_fuel.py`, and the B67 record and its generated index row.
- **Copy.** `simcore.__file__` resolves inside my copy.
- **Tests, 6 modules.** `test_scene_fuel`, `test_overlap`, `test_inputs`, `test_refusals`, `test_lint_gates`, `test_records`: 288 passed, 3 xfailed, 1 failed. The failure is `test_records.py::test_lint_records_runs_alone_on_this_repository`, which needs `git ls-files`, so it cannot be verified in an export and is not a finding.
- **1 mutation (Ae1's proof).** It gave 6 failed and I restored it. Afterwards, `diff -r` of `src`, `tests`, `scripts` and `docs` against `<R>/tree` is clean.
- **Word count.** 2 counts (the fold and the reconstructed base).
- **Greps.**
  - `judged on its geometry`
  - `too_small`/`TOO_SMALL` in src and the three designs
  - `B95`
  - `_seen_by_overlap`/`SEEN_EXTENT_UM`/`check_entries`
- **Not verifiable here.** I could not check that the generated `standards_backlog.md` row matches its record, because `scripts/records.py index` needs git. By eye, the index row's text equals the B67 record's new body. The commit says `lint_records --base HEAD` passed.

## New findings

### Af1 NIT: the floor's refusal code is stated in a backlog row, not in a design, and already went stale once
`docs/standards_backlog/B67-thin-features-are-checked-nowhere.md` (the floor sentence) and `src/simcore/core/scene_fuel.py::_seen_by_overlap`.

B67's body names the floor's code: "(`scene_fuel.check_entries`, `out_of_range`)". The design that owns the floor (fire_solid §1.3) states the rule but no code. So the only prose copy of the code sits in a backlog row, which is a restatement of what the code does. This fold had to edit that row because the code changed (Ae1). That is the failure the one-owner rule exists to prevent; here it was caught only because the same reviewer had read both places.

Failure scenario: S1 or B67's landing moves the floor into `scene.py` and settles its code there. B67 then closes or is edited, but any copy of the sentence elsewhere goes on naming `check_entries` and `out_of_range`. More generally, a code change at the site leaves the row wrong, and nothing checks it.

Fix (unverified): drop the code and the function name from B67's sentence ("a scene refuses a solid primitive 2 mm across or less, so fuel overlap sees inside every solid (fire_solid §1.3)"). The code and the tests own the code. This shrinks a record and does not touch a word-budgeted design. Severity is NIT: no reader depends on the row for the code.

## Not findings

- **Two geometric floors at scene read now refuse with different codes until S1.** A zero-volume box gets `too_small` from `scene._check_volume`, while a 1 µm box gets `out_of_range` from the floor. This is the state §11.3 itself sets out: S1 recodes `_check_volume` to `out_of_range`, and then the two agree. Choosing the code §11.3 already plans was the cheaper of the two fixes I offered, and it creates no replay break at S1 for the floor.
- **`OUT_OF_RANGE`'s semantics fit.** A fuel entry below its range is already `out_of_range`, and the code's classes include `_L` (loader).
- **The `checklists.md` Pe1 line** holds the shell-volume deferral against the conduction step. It is a test to write, with its step as the holder, as the design-contract rule asks. It restates no contract.
- **The B67 body's new sentence** about whole-micrometre corners records Determinism's note against the row's own trigger. It is a question for when the rule lands, not a second statement of a rule.
- **`test_overlap.py`'s swap parameter** is test-only and adds no new concern.

Statuses: 12 fixed (A3–A6, Ad1–Ad6, Ae1, Ae3), 4 deferred (A1, A2, A7, Ae2), 0 open, 0 rejected. The D tag restoration and the one-word cut were confirmed as ruled.
New: Af1 NIT, B67's body restates the floor's refusal code and site, a copy that this fold already had to correct.
