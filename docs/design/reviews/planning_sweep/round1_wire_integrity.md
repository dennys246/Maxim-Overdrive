# Planning sweep, round 1: Wire integrity

Reviewer: Wire integrity lens, read-only. Tree: `<worktree>` (`phase1/planning-sweep`), HEAD 041cdce, which merges
origin/main b9028a9. Diff read: `git diff origin/main HEAD` (17 files, documents only).

**Counts: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT.**

## What was run, and what resolved

- **Exit test, piece by piece, at HEAD:** the three section headings are gone from `checklists.md`; the `place` grep
  filtered by `place_allowed.txt` prints nothing; the two `SpecId` restatement patterns print nothing; no file in
  `docs/design/*.md` grew in words against origin/main, and none is new. `lint_standards.py --base origin/main`:
  `PASS (0 finding(s))`.
- **Generated records:** `records.py index` has no check option and writes the tree, so it was run in a `git archive
  HEAD` export under `<scratchpad>`: "16 generated file(s), 463 record(s)" and `git status` clean afterwards. So
  `docs/known_gaps.md` is exactly what its records generate, including the changed gap and its new hash line. The gap's
  front matter (id, slug, title, kind, gate, closes_at) parses and is unchanged in id and file name, as the brief asks.
- **Code names the diff writes:** `imagination.judge`, `parse`, `validate`, `_offset`, `_within_world_rules`,
  `SPEC_KEYS`, `Scene.build` (`scene.py:343`), `Simulation.step` exist at HEAD. The new claim in `boundaries.md` §5.4
  ("`judge` counts before any mask, then holds one primitive's mask and the union at a time") matches
  `judge` → `_within_budget` first and `_occupies`'s one-mask loop. The known gap's "crate 0.3 m below the floor is
  accepted" matches `tests/test_imagination.py::test_an_object_partly_outside_the_world_is_refused` (strict red gate,
  `validate(g, CRATE, (1.2, 1.2, -0.3), BUDGET)`). `fire_solid.md` §5.2's new citation `schema.py` resolves to
  `Format.__post_init__`'s "repo-only: bump its version and refuse the old one, never migrate".
- **Sections cited by the diff:** `boundaries.md` §4.1, §5.3, §5.4, §6.1, §8.2; `fire_solid.md` §1.3, §5.2;
  `subcell_solids.md` §11.2, §13 (S1 is its first row); `ip_and_licensing.md` §6 item 1; `verify_harness.md` §5;
  `sim_core.md` §5.1, §7, §14 all exist.
- **Finding and decision ids:** CS-S6 (`docs/plans/reviews/cold_start.md`, fold.md: deferred), ST-S11 (fold.md:
  "fixed", which the README rightly says overstates), O25, O178, O151, OD-A16, OD-C3, lesson 13 (it names the OD-A19
  duplicate ask; added in #1, as row 1.6 says) all resolve.
- **Status-line claims:** the README's list of designs still saying DRAFT (`world_model`, `npcs_and_sem`,
  `inference_placement`, `npc_inspector`, plus superseded `world_v2`, `realtime_lanes_coop`) is exactly what
  `grep Status.*DRAFT docs/design/*.md` finds. `boundaries.md` was added whole in 8c36da5 = "Merge pull request #4",
  so "merged (#4, 8c36da5)" is right.
- **checklist_sweep.md, every row, not only 20:** all 17 distinct `#N sha` pairs are the same merge (`git log -1
  --format=%s <sha>` reads "Merge pull request #N …") and every sha is an ancestor of origin/main. `e703454` and
  `148fd1b` (rows 1.1, 1.2) exist with the messages the rows describe. All 63 distinct `file::test` ids exist by that
  exact name under `tests/` at HEAD. Row 1.9's claim was measured, not inferred: `gh run list --commit` shows a
  successful `prepush` push run on each of 5a03d7b, e70ffa3, 52557b9 and 8c36da5. Row 4.1's claim holds
  (`test_cross_tier.py` imports `agrees, same_class_under_refinement` only; `band_gate` has callers only in
  `tests/test_verify.py`). `Applier(` appears only in `simulation.py` (row 199). `_core_modules` and
  `as_packages = false` exist (row 237). Re-homed rows land where they say: `body_key` under "Step 9, save v0", NPC
  keys under "The agent line's PR", O176's item loader under "Step 5b", `9_save_v0.md` item 10.
  I also traced the PR that introduced each cited test. Eight predate or postdate the cited PR (3b.a1, 3b.a2, 3b.b8,
  119, 137, 176, 200, 207). In each, the column's meaning ("the test that holds it today") or the original item's own
  text (137 and 207 name those tests) explains it. None is a defect.
- **place_allowed.txt (item 3):** two lines, no blank line, ending in a single `\n`, no CR. Each entry is its kept
  line's whole text. `grep -rnFf` over `docs src tests scripts` matches only `fire_model.md:238`, `roadmap.md:125` and
  the file itself, so neither entry masks another line today. `fire_model.md:238` is the future NPC act, the brief's
  own example.
- **Licence rows (item 4):** `data/world/limits.yaml` and `data/materials/chemistry.yaml` exist at those paths.
  Neither file's header states a licence, so nothing contradicts. `ASSETS_LICENSE.md` puts code under Apache-2.0 and
  lists no `data/` file as rights reserved. The fire_data delta review that raised W-N5
  (`reviews/fire_data/delta_wire_integrity.md`) calls both "engine-owned, Apache, physics data", which the rows match.
  See N3 for the one tension.

## SHOULD-FIX

### W-S1 `docs/design/world_model.md::§1.x saves bullet` and `docs/known_gaps/a-destroyed-region-still-claims-its-space.md`: two stale `place` names the exit grep cannot see, and neither is recorded

`world_model.md:192` says embedded specs "go back through `Scene.from_dict` and `imagination.spec.place`". The known
gap `a-destroyed-region-still-claims-its-space` (and so the generated `known_gaps.md:16`) says "`spec.place` refuses a
new object inside a burnt-out crate's old box". Neither `imagination.spec` nor any `place` function exists at HEAD.
The behaviour is `judge`'s `_within_world_rules` `space_taken` check. The exit test's pattern
(`imagination\.place|`place\(|`place``) misses both, because `spec.place` sits inside one backtick span. So the step
reports "every document says what the tree does today" while two documents still name a removed function.
Failure scenario: the step 9 save-v0 builder reads world_model's load rule, looks for `imagination.spec.place` to
re-validate embedded specs, and finds nothing. Or a reader of the destroyed-region gap greps for `spec.place` to find
where the stale-footprint refusal happens, and finds no such code.
Both files are outside the brief's file list (world_model.md isn't named, and the gap is not one of the three named
gaps). So the fix is the brief's own rule: record each as an open item in the README with an owner and a trigger, or
get the owner's leave to rewrite them in place. Unverified. A widened pattern such as `[`.]place\b` over the exit
test's docs set would have caught both; I ran it by hand above, not in the exit test.

### W-S2 `docs/known_gaps/place-accepts-…md::closes_at` (and its body): the bounds-refusal half cites a section that doesn't state the rule

The new `closes_at` and body say the bounds refusal closes at 6.0b because "spec v1 refuses geometry out of range
(`docs/design/fire_solid.md` §5.2)". §5.2's "geometry in range … out of range is refused, never clamped" is about the
recipe's ranges (a rod's length, a slab's thickness), not the world's bounds. The rule this gap waits on, "An object
partly outside the world is refused. Today's `judge` catches only one entirely outside.", is in `fire_solid.md` §1.3
(line 89). The brief dictated this wording, so this is a defect in the brief that the gap copied, not an authoring
slip. The 6.0b brief (`6_0b_fuel_objects.md` item 3) independently says the bounds refusal lands there, so the trigger
step is right; only the citation is wrong.
Failure scenario: a 6.0b builder implements §5.2's spec v1 range checks, refuses an out-of-range rod, and reads the
gap's `closes_at` as met. A crate whose primitives are each in range but sit 0.3 m below the floor still passes. The
red gate stays red, and the gap's text says it should have flipped.
Proposed fix (unverified): cite §1.3 (the rule) beside §5.2 (the spec format that carries it).

### W-S3 `docs/design/reviews/planning_sweep/README.md::Open items`: dangling citations to the deleted checklist sections in code are not recorded

The README records `tile_and_client.md`'s dangling "checklists.md steps 1 and 3b". It misses four others that cite
"checklist step 3b", now deleted, from files this step may not touch:
- `src/simcore/core/digest.py:1`
- `tests/test_formats.py:1` and `:371`
- `tests/test_refusals.py:1`
- `docs/plans/next_steps/6_0a_fire_data.md:22` and `:48` (a merged brief, so arguably history)

Failure scenario: a reader following `digest.py`'s docstring to "checklist step 3b" for the digest requirement finds no
such section. The row now lives in `checklist_sweep.md` 3b.b4, which nothing in the code points to.
Proposed fix (unverified): add one README row for them, with the trigger "the next edit of each file". This is the
same treatment the tile row gets.

## NIT

- **W-N1 `docs/plans/checklists.md::Step 5a`, first bullet:** "`reviews/sem_stimuli/fold.md` still reads `open` for
  them". Relative to `docs/plans/`, that path doesn't exist; the file is `docs/design/reviews/sem_stimuli/fold.md`.
  Elsewhere the same section writes `../design/reviews/…`. Also, the listed rows' statuses are spread over four fold
  tables (`fold.md`, `delta1/fold.md`, `delta2/fold.md`, `final/fold.md`). I checked S2, A-S3, X2, Y5, Y7, W11, S-F3
  and DP-F-N1, and all read open, so the claim is true, but one path doesn't lead to them all. The older
  `reviews/sim_tick/fold.md` lines use the same loose form.
- **W-N2 `docs/design/generation_harness.md::§4, §6`:** "`validate`'s `agent_text`" and "`validate`'s code, field and
  `agent_text`". `validate` returns a mass (float); the code, field and `agent_text` belong to the `SpecRejected` it
  raises (`Refused.agent_text`). This is readable as shorthand, but "`validate`'s refusal's …" would be exact. Also
  unchanged in the diff, but adjacent: the record class `place_refused` (§4) names nothing in code. It is a future
  harness's vocabulary, so it is no stale function name, but it will read as one.
- **W-N3 `docs/design/boundaries.md::§8.2`, `materials/chemistry.yaml` row:** "engine | Apache-2.0" agrees with
  W-N5's reviewer. But the table's own row three makes "combustion tuning" game content, rights reserved, and
  chemistry.yaml will hold Arrhenius reactions and heats (shipped empty today). The row doesn't say which side of that
  split the reaction parameters fall on. That is a contract question for §8.2's owner, not a wiring defect. It is
  recorded so it isn't read as settled.
- **W-N4 `docs/design/reviews/planning_sweep/README.md` and `checklist_sweep.md` headers:** both say the work was
  checked "at 9815992". HEAD now merges b9028a9 (#164, #168 after it). I re-checked every test id and merge at HEAD and
  all still resolve, so nothing is wrong today; the stated base is just stale.

## Not found

No BLOCKER. Every PR number, merge sha, test id, section number and decision or finding id the diff writes resolves.
The generated known-gaps index matches its records. `place_allowed.txt` masks nothing beyond its two lines. The two
licence rows name files that exist.
