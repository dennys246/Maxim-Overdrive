# Executor lens: `docs/plans/next_steps/5b_code.md` and the roadmap diff (bfa78e4)

Read-only. I ran each exit-test line against the tree, and checked paths, sections and decision ids.

## What holds

- Exit-test names are real: `PROTOCOL = 0` (messages.py:46), `VOCABULARY = 0` (intent_log.py:58), `SCHEME = "sha256/raw-1"` (tick_digest.py:31), bridge `"ignite"`/`"extinguish"` (bridge.py:148, 156), `tests/fixtures/replay/v0/`, and all four pytest modules exist. No `UNITS` and no `content/items/` exist yet.
- Today the `grep '^UNITS'`, `test -f type_index`, ignite/extinguish, PROTOCOL, VOCABULARY and raw-1 lines all fail, which is correct. The `! … || exit 1` form is right under `set -e`: bash's `set -e` ignores a failing `!` pipeline, and `|| exit 1` makes up for that. The docstring's ``` ``sha256/raw-1`` ``` does not match `raw-1"`, so the line is clean.
- These all exist and match: O172–O178, O180, `bodies.md` §1/§2/§6.1/§9/§11/§12/§13, `reviews/planning_step6/audit.md`, `reviews/bodies/fold3.md` and `fold4.md`, the douse Known gap file, `test_heat.py`, `test_cross_tier.py`, and `sim_core.md` §12. The roadmap's #146 `4209780` and #147 `7ce0a8e` are on origin/main.

## Findings

**SHOULD-FIX 1: `5b_code.md::Exit test` checks only version moves, not the one job.** Every line that discriminates is a version string, a constant name or a file's existence. The pytest line runs four modules that already pass today. No line needs a body, item, need or Godot decoder test to exist. Failure scenario: a session bumps PROTOCOL, VOCABULARY and SCHEME, adds `UNITS` and the index file, and deletes the bridge affordances, all with no actor table, core node or needs. Every line passes, and prepush passes too, because missing tests can't fail. `sem_5a_half.md` guards against this with `test -f tests/test_sem_lanes.py; git cat-file -e origin/main:… && exit 1`. This exit test has no equivalent: no new body, needs or core-node test module, and no check of the client decoder test. It also has no `test -d` for the new replay golden that §12 and the checklist require, even though `v0` is checked.

**SHOULD-FIX 2: `5b_code.md::Then measure and propose a cut` gives a multi-PR step no per-PR done and no branch per PR.** The title names one branch, `phase1/bodies`, but the step ships as several PRs, and the exit test runs only "after the step's last PR". A fresh session resumed for PR 2 or 3 gets no branch name, nowhere that records which parts merged, and no done condition for its PR beyond "gate passes". `rules.md` covers continuing an existing branch, not a new branch per PR. Failure scenario: PR 1 merges, the next session cannot tell from the brief or the roadmap row which checklist items closed, and the exit test can't be run until the very end.

**SHOULD-FIX 3: the starting shape breaks the cut rule it proposes (`::Then measure…`, rule 1 against the "starting shape").** The rule says each format's version moves once, and later PRs change only values. Part (2) takes action vocabulary v1, `actions.yaml` v1 and the digest's raw-2. Part (3) then adds need stores and per-point fields to `Bodies`. `bodies.md` §2 puts everything that decides a later tick in `Bodies`, so `sim_core.md` §9 digests it. `regulate`, a v1 kind whose ceilings come from need files (§6.4), would also land in part (2) before any need file exists. Adding new digested rows or columns in part (3) is a layout change, not a value change. Failure scenario: the PR (3) session must either bump raw-2 again, which breaks rule 1, or call a new digest member a "value", which the rule doesn't define. The brief never says which.

**SHOULD-FIX 4: `5b_code.md::Files you may touch` leaves out files the checklist requires.**
- `src/simcore/core/inputs.py`: it builds `WorldDocuments`/`Identity`, the header's world part. `bodies.md` §12 has the header naming "the new content". Archetypes, items, needs and `type_index` can't enter world identity without editing it.
- `src/simcore/core/deposit.py` and `exposure.py`: the sphere-overlap `kindle` deposit and retiring `ignite` touch the source deposit and its exposure (exposure.py:105 is about douse and re-ignite). The `TEMPORARY` marker may have to live in a file the list doesn't allow.
- `src/simcore/core/writers.py`, and possibly `law.py`: the store's writer token and claim (checklist: "the store's writer allowlist and its ownership scan"). writers.py says claims are held to three modules.
- `scripts/lint_*.py` and `scripts/lint_standards.py`: the checklist's "a literal need, store or effector name in a consumer fails the lint" needs a new lint check. Only `gate_rows.py` and `lint_gates.py` are listed.
- `docs/design/contracts.md`: 5b adds intent kinds, record kinds (`join`, `leave`, lifecycle) and refusal codes, and makes the owner-section edits in §13. The registry's restates-at counts and their justifications sit next to `receipt.kinds`, `intent.kinds` and `record.kinds`, which `lint_contracts.py` checks. Unverified whether a count must move, but the session can't fix it if one does.

Under `rules.md` ("touch only the files your brief lists"), each of these becomes a stop-and-ask.

**SHOULD-FIX 5: `5b_code.md::Your one job` says "the client can draw it", but scope and files cover only the decoder.** `bodies.md` §1 puts "the client's figure, its gait" in step 8, and the files list holds only `client/addons/engine/net/`. Failure scenario: an executor either builds drawing in `client/game/`, which is outside its files, or can't call the job done. Change the wording to "the client can decode it".

**NIT 1: `::Exit test` sets `MAXIM_OVERDRIVE_GODOT=1` on `scripts/godot_check.py`, which never reads that variable.** It is a pytest switch (grep of `scripts/` found no reader). Harmless, but it misleads.

**NIT 2: `::Exit test` has no "where".** "After the step's last PR" with `--base origin/main` is meaningful only on the last PR's branch before merge. On `main` afterwards the lint compares main with itself, and prepush refuses main.

**NIT 3: `::Start` gives no check command.** `rules.md`'s pattern is a `git log origin/main | grep …` line. Without one, "has merged" is judged by eye.

**NIT 4: `::Scope` (kindle bullet) doesn't say how to spell the marker.** `lint_markers.TEMP_TARGET` accepts `phase1/<slug>`, and the existing ones are `TEMPORARY(phase1)` and `TEMPORARY(phase1/agents)`. "Naming 6.1b's step" leaves the slug to guesswork, and the checklist says to list it "under Phase 1".

**NIT 5: the roadmap diff's "5b design" row lists #147 (`7ce0a8e`) as Done.** #147 is `phase3/vital-drift-upstream`, which is OD-C20 plus the amendment to lesson 62 (O176 R3), not a 5b design PR. Cite it as "O176 R3's lesson amendment", or drop it.

**NIT 6: the cut rule says "a version is next after whatever merged", but the checklist and `bodies.md` §12 still hardcode the `v1/` golden, intent log v1 and raw-2.** If the SEM 5a half re-records the golden or bumps the log (its brief allows both), the session meets contradicting numbers. The brief could point to its own rule as the one that overrides them.

**NIT 7: `content/items/type_index.yaml` sits under `content/`, which is rights-reserved apart from `content/poc/` (CLAUDE.md, Licensing; B8).** The brief doesn't say which licence an engine-read item list carries.

Verified by running: every exit-test grep and test against bfa78e4; `git log origin/main` for #140, #146 and #147; `grep` of `scripts/` for `MAXIM_OVERDRIVE_GODOT`; `lint_markers.TEMP_TARGET`; `inputs.py`'s `WorldDocuments`; the `contracts.md` rows. Not verified: whether the `contracts.md` counts actually move, and whether `law.py` needs editing.
