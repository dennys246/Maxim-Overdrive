# Delta round, Determinism and replay

Reviewer: Determinism and replay lens. Diff: `bfe5365..3299cc1` (`phase1/intent-log`). Read-only; every run used a
`git archive 3299cc1` copy under the scratchpad with `PYTHONDONTWRITEBYTECODE=1`. Scripts: `<scratchpad>/delta/`
(`run.sh`, `run2604.sh`, `run2.sh`, `scripts/probe_restore.py`).

## What I ran

- macOS (3.12.12, locked stack): `pytest tests/test_replay.py tests/test_intent_log.py tests/test_inputs.py`, 110
  passed.
- Docker `linux/amd64 ubuntu:24.04` (the recording image), with `GITHUB_ACTIONS=true`: apt Python 3.12.3 gives 20
  passed with no environment difference, so digests are asserted. uv Python 3.14.10 gives 20 passed with only
  `python` differing, which is not a bit entry, so digests are asserted there too.
- **CI's actual Linux image.** `gh run view` on main's latest `prepush` run (2026-12-08) shows `ubuntu-latest` is
  now **`Image: ubuntu-26.04`** (version 20261129.15.1). Docker `linux/amd64 ubuntu:26.04` has glibc 2.43. With
  `GITHUB_ACTIONS=true` on uv Python 3.12.16 and 3.14.10, both runs give **1 failed, 19 passed**, at
  `tests/test_replay.py:314` (`assert not image`, `image == ['os']`).
- Same 26.04 container, golden replayed directly: `Replay(ticks=14, first_difference=None,
  environment=('os', 'python'))`, so every digest is equal. With `NPY_DISABLE_CPU_FEATURES=X86_V3` (dispatch at
  X86_V2), the digests are still equal on all 14 ticks and only `cpu_features` is added. This verifies the author's
  V2/V3 claim. (My first attempt passed numpy feature names it refuses; the run above used `X86_V3`.)

## Round-1 statuses

| id | status | evidence |
|----|--------|----------|
| B1 | **open** | Defect 2 is fixed: the disguised `ticks == 14` bar is gone. Defects 1 and 3 come back in a new form. CI's Linux jobs go red on the image check (NB1 below), and the exact branch never runs on CI's current image. |
| S1 | fixed | `Replay.exact` now requires `not self.unchecked`. `test_a_change_after_the_last_published_tick_keeps_a_replay_inexact` holds my round-1 reproducer (one-ulp plant, last tick unpublished) at `exact == False`. |
| S2 | fixed | `replay` catches `TickRaised` on every tick and compares the `Ending`. `test_an_unpublished_tick_is_left_unchecked_and_the_replay_is_not_exact` (raise reproduces: no difference) covers it, and so does the reverse case (`..._raises_where_the_recording_published_...`). |
| S3 | fixed | `Recorder.step` sets `_closed = True` before writing and clears it only after the tick line. `_check_open` compares `self._sim.tick` with the rule's tick. Tests: `test_a_simulation_stepped_around_its_recorder_closes_the_log` and `test_an_interrupt_mid_step_leaves_the_log_ending_mid_tick`. Both of my round-1 scenarios (interrupt in the window, interrupt in publication) now hit `RuntimeError`. |
| S4 | fixed on construction, **open on restore** | `from_documents` keeps `inputs.identity`, and `replay` derives the world part from the simulation. `test_a_world_built_from_other_documents_is_refused_before_any_tick` passes. The header's law tuple comes from the simulation (`header_of`). The restore half is still open: see NS1. |
| S5 | fixed | `os` was added (`platform.libc_ver()` uses `confstr`, the runtime glibc), an empty `PYTHONHASHSEED` reads as `None`, and `BIT_ENTRIES` leaves out `python` and `hash_seed`. `test_a_replay_reports_the_environment_and_only_bit_entries_break_exactness` covers it. |
| N1 | deferred | Trigger: step 9 (its checkpoint from a replay). Accepted: `_reproduces` is unchanged in substance, and `raised_name` only sanitizes the name. |
| N2 | fixed | `build` sorts recipes by name, and `FuelCatalogue` refuses duplicate recipe ids, so stable sorting cannot leak load order. `test_the_recipe_set_is_named_by_its_content_not_its_order` covers it. |
| N3 | fixed | `inputs.build` reads world limits and recipes through their formats and judges them with `FuelCatalogue`. |
| N4 | deferred | Trigger: step 9. `step_tick` still labels the tick by whether the clock moved, and `_clock.advance()` still follows the commit. Accepted. |
| N5 | deferred | Trigger: step 9. Accepted. |
| N6 | fixed | `engine` is gone from `WORLD_KEYS`. |

## New findings

### BLOCKER

**NB1. `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` fails on both `ubuntu-latest` prepush jobs: the golden is pinned to ubuntu:24.04, and CI's `ubuntu-latest` is 26.04.**

The golden's header has `"os": "Linux-glibc-2.39"`, and `os` is a bit entry. GitHub moved `ubuntu-latest` to
`ubuntu-26.04` before this fold. Main's run of 2026-12-08 shows it, and the fold's commit message and README do not
mention it. Its glibc is 2.43. The CI branch asserts that every bit entry except `cpu_features` matches, so `os`
fails on Python 3.12 and 3.14 alike. Reproduced in `linux/amd64 ubuntu:26.04` (above). This branch has no CI run
yet, so nothing the author ran could have shown it.

The image is not the only problem. `.github/workflows/test.yml` (and `nightly.yml`, `drift.yml`) use the floating
`ubuntu-latest` label, so whenever GitHub moves the label, every branch turns red at once, with no code change.
The O152 ruling ("recorded on CI's Linux image") assumed the image was fixed. The workflow does not fix it.

The red is also false in substance. On 26.04 every digest is equal (measured). The `os` entry is coarser than what
changes bits here: libm and glibc are bit-relevant in principle, but this scene doesn't reach a glibc routine whose
result changed.

Failure scenario: open the PR, and both required Linux `prepush` jobs fail on this test. Answering by re-recording on
26.04 fixes it until the next label move.

Fix: not proposed. Choosing the runner label (pinned) against re-recording is the owner's call under O152. Facts for
the ruling, unverified on a real runner: pinning `runs-on: ubuntu-24.04` matches the header's `os`. Whether
`cpu_features` matches a real AVX2 host is untested, because my container's CPU is Rosetta's.

### SHOULD-FIX

**NS1. `src/simcore/core/simulation.py::_matching` (`Simulation.restore(documents=)`): a restore accepts any scene, chemistry, world limits or recipe set, and the segment's header names them.**

`_matching` compares only the material table and the action limits with the checkpoint, then adopts
`inputs.identity` whole. Reproducer (`probe_restore.py`): record ticks 1 to 3, take a checkpoint, then restore with
the alley scene's `ambient_c + 30`. The restore is accepted, and its identity names the other scene. A 6-tick segment
recorded from it replays `exact == True` on the same wrong documents. The run's own documents are refused
(`the replay's world is not the log's: scene`).

The `restore` docstring says "a scene other than the run's is found at the segment's first tick digest (O137)". That
is false on this path: a segment replay restores the checkpoint's state, so the scene document never reaches a
digest.

This breaks O152's own sentence, "A header can't name documents its world wasn't built from", for every segment
after the first. The documents named are content (chemistry and recipes refuse a replay), yet the checkpoint carries
nothing to check them against. Nothing reaches this yet (step 9 opens segments), but the claim is in the code and the
ruling now. Fix: unverified. A checkpoint carrying its run's identity would close it.

**NS2. `tests/test_replay.py` and `replay.Replay`: an environment mismatch checks nothing, but boundaries §6.3 promises an outcome-class check.**

§6.3: "An environment mismatch downgrades the replay to an outcome-class check, and says so." The fold's golden test
asserts nothing when bits differ ("nothing about its digests is promised or asserted"), and `Replay` has no
outcome-class result. On the macOS jobs, on AVX-512 Linux hosts, and on every developer Mac, the golden therefore
checks only that the world part matches and that the replay doesn't crash. Neither a known gap nor a backlog row
records that the contract's downgrade path is unbuilt.

Failure scenario: a law change that moves outcomes on arm64 only passes every Mac job and every V4 runner.

### NIT

- **NN1 `tests/test_replay.py` (docstring and README claim).** "Dispatching numpy at X86_V3, as GitHub's AVX2 hosts
  do" equates Rosetta's feature set (my container reports AVX, AVX2, BMI, BMI2, F16C, FMA3, LZCNT, MOVBE: X86_V3,
  no AVX-512) with a real AMD EPYC runner's `opt_func_info`. That holds only if the `cpu_features` digest matches on
  a real host, and nobody has measured it. If it doesn't, CI asserts digests nowhere, and only reports. The V2/V3
  equality claim itself is honest and reproduced. State the runner half as unmeasured too.
- **NN2 `.github/workflows/drift.yml`.** The unpinned drift job installs the newest numpy and scipy, so the golden's
  CI-Linux check fails on `numpy`, `scipy` or `blas` at every upstream release. That is drift's purpose, but it
  couples each lock regeneration to a Docker re-record of the golden. The fold's text doesn't say so.

## Answers to the focus questions

- Will CI's `ubuntu-latest` jobs pass on 3.12 and 3.14? **No**, on today's runner image (26.04). Both fail on `os`
  (NB1). On a 24.04 runner they would pass. Python's patch level is not a bit entry, and the two lockfiles carry
  equal numpy 2.5.5 and scipy 1.18.1, with BLAS and `cpu_features` digests equal under 3.12 and 3.14 in the container.
- Does the test ever assert digests on CI? Today, never: the job fails before reaching that point. On a 24.04 runner,
  only on hosts whose `cpu_features` digest equals Rosetta's, which is unmeasured (NN1). The macOS jobs never assert
  digests.
- `step_tick`'s status classification is unchanged and correct, apart from N4 (deferred). The Recorder's closing
  rules hold (S3). `Replay.exact` is correct (S1).

## Status summary

Fixed: S1, S2, S3, S5, N2, N3, N6, and S4 on construction. Deferred with accepted triggers: N1, N4, N5. Open: B1
(as NB1) and S4's restore half (NS1). New: 1 BLOCKER, 2 SHOULD-FIX, 2 NITs.
