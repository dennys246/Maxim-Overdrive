# Stage 1b build, delta round 5: Executor, Trust boundary, Wire integrity

**Diff reviewed:** 70c8143..7784b78. I read the charter and CLAUDE.md first. I did not write to the worktree (its `git status` is clean). I never opened, listed or grepped anything under `_durable`, and I used no network.

**I did not run the whole package suite.** `box_quiet status` showed 2 of 2 suite slots taken and 5 jobs queued (the oldest had waited 1,547 s), and it said "a suite fits now: False". I ran only the affected modules, runs and scorer, on a `git archive` copy of 7784b78: **147 passed** in 155 s. The other eight test modules were not run at 7784b78. The diff changes none of the code they test. The commit message says the full package (358 tests) passes on the mini. I did not check that claim.

## Statuses (read from the tree)

| Id | Status | Reason |
|---|---|---|
| D4-1 | fixed | `test_specgen1b_runs.py` has the row `b'{"a": -9007199254740992}\n'` → "past 2". Mutating `abs(value) >= 2**53` to `value >= 2**53` now turns the reader test **red** (in delta 4 it stayed green). |
| D4-2 | fixed | `strict.py::_integer` now says "an integer of N characters". The count includes the sign, so the wording is accurate. It is cosmetic and has no test, which is fine. |
| Sealed file format (owner ruling, author's status) | fixed (in the code; how the real file's *values* fare is unverified, see below) | `read_test_prompts` takes exactly `{version, split, prompts}`, `type(version) is int and == 0`, and `split` as non-empty `str`. Every new branch has a test, and each one is red when deleted (tally below). |

## End-to-end check of the format change

**Readers of the test file.** `read_test_prompts` has two production callers, and both pass its return value through unchanged:
- `runcell.choose_prompts`, which writes the header's `{source: test, sha256, ids}`;
- `scorer.prompt_meta`, which merges per-prompt dicts into `meta` and returns ids in file order.

Nothing reads the top-level `split` or `version` after the reader, so the new key reaches nothing downstream. No other code opens the file. `freeze` handles only its hash, and `run.py:62` only hands that hash on.

**Fixtures that write a test file.**
- `test_specgen1b_runs.py::_test_file` writes version 0 with `split: "test"`, and `**over` lets a row override `split` or add keys.
- `test_specgen1b_scorer.py::_frozen_copy` writes `{"version": 0, "split": "test", "prompts": SEALED}`.
- `_support.py` holds only a fake `prompts_test` hash.
- `scorer` test line 760 monkeypatches `prompt_meta` and never writes a file.

Nothing in the package still writes or expects version 1 for this file. The remaining `version: 1` hits are other formats: the instrument, feedback, packs and run headers.

**The frozen copy really reaches the reader.** I reverted the `_frozen_copy` fixture to `{"version": 1, "prompts": SEALED}`, and `test_the_scorer_scores_and_draws_alike_under_two_hash_seeds` went **red**. The scorer subprocess at `--test-prompts` refuses that file, which shows the frozen package reads the new format on the shipped path, `scorer.main` → `prompt_meta`.

**Against the shape -9b described.** I probed a stand-in file with every required key plus all three optional keys (`single_ok: true`, `hard: shape`, `template: str`):
- **Accepted:** that file, and the same file with its top-level keys reordered.
- **Refused, each with a `FileRefused`:** `split: true`, `version: 0.0` and `version: false`.

Nothing in the reader would refuse the described *shape*.

**Residual risk, not a finding.** The reader also checks *values* that key names and types cannot settle: `hard == "shape"`, `single_ok is True`, stratum in POSSIBLE, ids and texts unique, and no id in stage 1's splits. Nobody has checked the real file against these. If one fails, the final test gets a loud refusal, and because `prompts.py` is in the freeze manifest, fixing it means re-freezing. As indirect evidence, stage 1's own `prompts_dev.yaml` and `prompts_heldout.yaml` use the same container format (`{prompts, split, version: 0}`). In them every `hard` is `'shape'` (7 and 3) and every `single_ok` is `True` (17 and 5). The owner should know about this gap, but closing it would mean reading the file's content, which only the owner can authorise.

**Docs.** The README line says what the code does. It accurately limits the check to "key names and value types only" and "stand-in files". The fold account agrees with the tree, its statuses are marked as the author's (O25), and its deletion list matches the commit message (4 red). The module docstring of `prompts.py` ("written against fixtures, never the sealed file") is still true.

**Regressions.** None found. Runs and scorer pass (147), and the other modules are untouched by the diff.

## New findings

No BLOCKER. No SHOULD-FIX.

**NIT D5-1. `spikes/specgen1b/prompts.py::_check_test_prompt` lets in two things its own message and the stated format rule out.** This code predates the diff, but the fold's claim that the file's keys "match the reader" brings it into scope.
- **Empty `family`.** The check is `not isinstance(p["family"], str)` with no emptiness test, yet the refusal reads "text and family must be non-empty strings". My probe `family: ''` was **accepted**.
- **Non-string `template`.** The reader checks only that the key is allowed, never its type, although -9b describes it as a string. My probe `template: 3` was **accepted**.
- **Failure scenario.** A test prompt with `family: ""` passes the gate. Any per-family grouping in the scorer then pools it under an empty family name, with no warning. A non-string `template` gets through because nothing in stage 1b reads it, so it does no harm today, but the gate doesn't hold the format it is said to hold.
- **Fix (unverified).** Make `family` non-empty as the message says, and type-check `template` as a string, each with a refusal row.

## Mutation tally and counts

**Mutations: 8, all red, none green.** `git status` on the scratch copy was clean afterwards.

| Mutation | Result |
|---|---|
| D4-1: `abs` dropped | red |
| Version 0 → 1 | red |
| Version check removed | red |
| `split` type check dropped | red |
| Empty `split` allowed | red |
| `split` made optional | red (the missing-split test) |
| An extra top-level key allowed | red |
| Frozen-copy fixture back at v1 | red (the two-hash-seed scorer test) |

**Probes:** 7 stand-in files. 4 accepted (the two of the -9b shape, `template: 3` and `family: ''`) and 3 refused, all as `FileRefused` with no traceback.

**Tests:** 147 passed in runs and scorer at 7784b78. The whole package was not run (box queue full).

**Findings:** 0 BLOCKER, 0 SHOULD-FIX, 1 NIT (D5-1).

**Statuses:** D4-1 fixed, D4-2 fixed, sealed-file format fixed in the code. None open, deferred or rejected.

Evidence is in the scratchpad (`<scratchpad>/review/delta5/`: `tools/mutate.py`, `mut.log`, `tools/probe.py`, `probe/`, `base/`).
