# Round 1, Executor

I checked the diff against the worktree at base `ff80d15`. I read every new brief, O113–O117, the audit, and the roadmap and `3_upstream_sync.md` diffs. On the uncommitted tree, `scripts/lint_standards.py` and `scripts/check_plan.py` both print PASS. I checked the PR numbers and merge shas against `git log --merges --first-parent origin/main`, and all of them are correct. Other claims I checked and found true: checklist line 236; the two `TEMPORARY(phase1/sim-clock)` markers at `simulation.py:98` and `imagination.py:159`; 29 `place(` callers in `tests/` and 4 in `spikes/specgen/`; `KIND_RANK` holding only 30s; and `phase6/specgen-spike` being the only branch without `fcbecf7`.

## BLOCKER

**E1. Three exit tests have `!` lines that can never fail.**
- Anchors: `6a_digest_and_load.md`, "Exit test", line 1; `6b_imagine_intent.md`, "Exit test", lines 1–3; `records_converter_cleanup.md`, "Exit test", lines 1–3.
- Defect: in bash, `set -e` ignores any command whose status is inverted with `!`. So `! grep …` never stops the script, whether or not it matches. That applies to every `!` line that is not the script's last command, which is all of them here.
- Failure scenario: I ran 6b's three negated greps and the cleanup's negated `ls` and `grep` under `set -e` on today's tree. Every one of them matches today, and the script carried on and printed after them. So 6b's checks pass with the `TEMPORARY(phase1/sim-clock)` marker still in `imagination.py`, `imagine` still in `record.kinds`, and all 29 `place(` calls still in tests. The cleanup's checks pass with all six converter files still present. 6a's marker check is equally vacuous.
- Fix (verified): write each line as `! grep -q … || exit 1`. I ran that form: it exits 1 while the marker is present, and passes when the pattern is absent.

**E2. The converter clean-up brief's file list doesn't cover its scope.**
- Anchor: `records_converter_cleanup.md`, "Files you may touch".
- Defect: three files that depend on the converter are left out of the list:
  - `tests/test_records_branches.py` imports `migrate as rmigrate` from `tests._records` (line 33). It has a whole `-- migrate-branch (§8, §9 R2)` section, with 103 `migrate` references.
  - `scripts/lint_records.py:161` tells users to run `scripts/records.py migrate-branch …`, and its docstring (line 14) names it.
  - The `scripts/records.py` docstring (line 19) lists `migrate` and `migrate-branch`.
- Failure scenario: deleting `migrate` from `tests/_records.py`, as the brief says, breaks the collection of `test_records_branches.py`, and the gate goes red. The brief's exit test runs only `tests/test_records.py`, so it doesn't see this. The rules file says "touch only the files your brief lists", so the session must stop. Even if it didn't, `lint_records` would keep pointing users at a command that no longer exists.

**E3. Slice 2's recommended path needs files its brief forbids.**
- Anchor: `slice2.md`, "Scope" ("The recommendation is to copy") and "Files you may touch".
- Defect: copying the spike to `spikes/slice2/`, with its tests and its wall-clock server, needs edits to four files outside the list:
  - `pyproject.toml`: `testpaths` (line 65) and the per-file ruff ignores (lines 87–88). `tests/test_tooling_config.py::test_the_gate_runs_every_tests_directory_in_the_tree` fails on any tracked tests directory not in `testpaths`.
  - `scripts/prepush.sh:72,74`: the ruff lines name `spikes/slice` explicitly.
  - `tests/test_determinism.py::SPIKE_HOST` (line 307 on): the copied `slice_server/server.py`, `__main__.py` and `voice.py` read the clock.
  - Possibly `tests/test_isolation.py::ALLOWED_SPAWNS`.
- Failure scenario: the session follows the recommendation, and the gate fails on either the unrun-tests check or the clock scan. Fixing either means touching a forbidden file, so the session stops. That happens in week 1 of a multi-week spike.

**E4. 6c's host log writer and reader can't be built within its file list.**
- Anchor: `6c_intent_log.md`, scope item 5 and "Files you may touch".
- Defect: a new module in `src/simcore/host/` that reads or writes log files needs `open` or a filesystem method. `scripts/lint_inputs.py` refuses both in `src/` outside `INPUT_GATES`, which today holds only `adapters/loaders.py` and `host/server.py`. That file's own comment says: "A new gate joins this list, the contract's ignore list and the gate registry (lint_gates.py) in the change that makes it."
- The brief lists `lint_gates.py`, but not `scripts/lint_inputs.py`, not `pyproject.toml` (the contract's ignore list), and not `src/simcore/adapters/loaders.py` (the alternative home for the file gate).
- Failure scenario: `lint_standards` fails on `builtins.open` in the new host module, and every fix is outside the brief.

## SHOULD-FIX

**E5. The roadmap now names an owner that no longer exists.**
- Anchor: `docs/roadmap.md`, Phase 1 table, the rows for 5a (the SEM half), 7, 8, 9, K1 and K2, and "Off the path".
- Defect: these rows still say "planning assigns it". The same diff redefines "Planning" in the past tense: "meant the planning session … It ran on 2026-12-04". No third planning session, and no trigger for one, is defined anywhere (I grepped the roadmap, `rules.md` and O113–O117).
- Failure scenario: when 6c merges, which is the trigger for the SEM 5a half and step 7, nobody is told to brief the next steps. The whole line stalls with no owner.
- Related: the "Off the path" owner cell still reads "trigger: 5a PR 4b and 7", although 4b no longer exists as a unit.

**E6. 6.0a's file list leaves out `core/limits.py`.**
- Anchor: `6_0a_fire_data.md`, "Files you may touch".
- Defect: `fire_solid.md` §7's placement table puts `WorldLimits` in `core/limits.py`, and §5.1's `load_world_limits` loads it. The list allows `materials.py`, a new chemistry module, `fields.py`, `schema.py` and `refusals.py`, but not `limits.py`.
- Failure scenario: the session either puts `WorldLimits` somewhere other than where the design's owner table says, or stops.

**E7. 6b's contract-registration claim is false, and its overlap note doesn't match its file list.**
- Anchor: `6b_imagine_intent.md`, scope item 5 and "Files you may touch".
- Defect 1: the brief says to change "`scripts/lint_contracts.py`'s registration" of `record.kinds`. Nothing in `scripts/lint_contracts.py` names `record.kinds` (I grepped). The registration is `docs/design/contracts.md:22` (with its count rationale at line 44), plus the marker at `boundaries.md:380`. `contracts.md` is not in the list.
- Defect 2: the brief says 6a and 6b "both touch `topology.py` or `fields.py`", but `fields.py` is not in 6b's list.
- Failure scenario: a session edits `lint_contracts.py` for nothing. If dropping `imagine` changes the "restates at" judgement, it can't edit the registry that holds it.

**E8. A precondition and a filed record rest on rulings the text itself says were inferred or relayed.**
- Anchors: the bodies of `O115-three-steps-run-beside-step-6.md` and `O117-slice-2-s-review-rulings-r1-to-r9-are-filed.md`.
- Defect: both are recorded `who: owner`, but their own wording undercuts that:
  - O115 says the session "read the owner's choice of the deletion as that ruling". That makes "`phase6/specgen-spike` never merges" an inference, not a ruling.
  - O117's filing decision is "as relayed to this session by the other session".
- The converter clean-up brief's go/no-go check depends entirely on "never merges (O115)".
- Failure scenario: if the owner meant something else, the clean-up deletes the only tool that could migrate that branch, and the record says the owner ruled it.
- Ask the owner to confirm both before merge. If they won't, mark the status as the author's (O25's rule for an author-set status).

**E9. No brief allows the record files its reserved ids are for, or the generated files they regenerate.**
- Anchors: "Files you may touch" in 6a, 6b, 6c, 6.0a and slice 2; `rules.md`, "Scope" against "Records".
- Defect: each brief reserves O, lesson and B ids, and `rules.md` says to regenerate the indexes. But no list includes `docs/lessons/`, `docs/standards_backlog/`, `docs/design/decisions/<log>/` or their generated indexes. `rules.md` also says "touch only the files your brief lists".
- 6a specifically edits a Known gap file but doesn't list the generated `docs/known_gaps.md`. That index has to be regenerated or `lint_records::generated` fails.
- Failure scenario: a careful session refuses to write a lesson or backlog row (CLAUDE.md requires lessons in the same commit), or it edits the gap file and the gate goes red on a stale index.

## NIT

- **E10.** `6a_digest_and_load.md` says "a new digest module", while `core/digest.py` (the sha256/c14n-1 digests) exists and is not in the list. A new core module also changes CLAUDE.md's Layout line, which isn't listed either. 6a's overlap note leaves out the larger overlap with 6b: both edit `simulation.py`, the roadmap's Phase 1 bullets and the checklist's "Step 5a".
- **E11.** `6c_intent_log.md`, exit test:
  - `ls tests/fixtures/formats/*/intent_log*` requires a file-name prefix the scope never states. Existing fixtures use short names (`v0/actions.yaml`, `core.yaml`, `rig.yaml`).
  - `grep 'Format\("intent.log"'` misses a multi-line declaration like `scene.py:274`'s `SCENE = Format(` followed by a newline.
  - Either is a false red that tempts reshaping code to fit the grep.
- **E12.** `6c_intent_log.md`, item 7: "§3.4 linking there" adds text to a frozen document that the same sentence says can't grow (O22). State it as a replacement within §3.4.
- **E13.** `6b_imagine_intent.md`, item 4:
  - `spikes/specgen1b/check.py`, a frozen file in `specgen1b/freeze.sha256`, calls `protocol.place_verdict(spec)` (line 69). The brief should say that signature is kept.
  - Editing any `spikes/specgen/*.py` also moves `spike_tree.stage1`, which `specgen1b/provenance.py:69` compares. The brief names only `src_tree`.
- **E14.** `slice2.md`:
  - It asks the owner "whether fresh players join (R7)", but R7 already ruled that the first fresh player plays slice 2 (`reviews/slice2/rulings.md:15`; O117).
  - The `grep -qE 'H1' … 'H4'` checks are satisfied by the single phrase "H1 to H4" plus any mentions of H2 and H3.
  - A continuing session can't use `rules.md`'s `git worktree add … -b <branch>`, because the branch already exists.
- **E15.** `rules.md`, "Your base": `git log origin/main | grep planning-step6` checks a stale ref unless the session fetches first. Say "fetch first".
- **E16.** `5b_bodies_design.md` cites `tile_and_client.md` "§2 to §4.1", but §4 has no subsections. The checklist's "Step 5b" heading has the same mistake.
- **E17.** `docs/roadmap.md`, rows 6 and 10 and "Off the path": appended text is missing sentence breaks, for example "removes the marker 6.0a runs now", "after `close()` Next: slice 2", "Open: the agent line, as tests The spec generator's" and "and 7 Stage 1b's items".
- **E18.** `6_0a_fire_data.md`, item 4: `checklists.md` (Step 3b) says units and provenance "land with 6.0a's material table v1". The brief and `fire_solid.md` §5.1 say `core.yaml` stays v0, unchanged. Say which file carries tile §5.1's provenance rows, so the session doesn't bump `core.yaml`.

Nothing else at BLOCKER level. 6c's start condition (6a, 6b and 6.0a merged) is stated the same way in every brief and record. The 6.0a-before-golden order (O114) is consistent across 6.0a, 6c and the roadmap. The id blocks in O116 don't collide with any id on `main` (highest are lesson 50, B49, O117) or on any unmerged remote branch I diffed.
