# Round 1: Wire integrity (`phase1/imagine-budget` at 748baf9 against `origin/main`)

**Verdict:** the engine wiring holds from end to end, and every format change is named, with one exception. The
data edit makes stage 1's spec-generator scorer refuse every committed stage 1 run, and the branch doesn't name
that break (W1, SHOULD-FIX). Beyond W1 there are two NITs.

## What was run

- `.venv/bin/pytest -p no:randomly -n 4` on `tests/test_imagination.py`, `test_imagination_corpus.py`,
  `test_validation.py`, `test_replay.py`, `test_formats.py`, `test_act_validation.py` and `test_intent_log.py`:
  2375 passed, 2 skipped, 5 xfailed.
- The same on `spikes/specgen`, `spikes/specgen1b`, `spikes/specgen1c` and `tests/test_checkpoint.py`: 1234 passed,
  2 skipped.
- The same on `spikes/slice/tests` and `spikes/slice2/tests`: 812 passed, 1 skipped.
- `score.read_run(runs/R-A0-dev.jsonl, "dev")` in `spikes/specgen` (W1).
- `Header.read` on `origin/main`'s `tests/fixtures/formats/v0/intent_log_header.json`: it still reads.
- `sha256` of `data/world/actions.yaml` on `origin/main` and on the branch, compared with the stage 1 and stage 1b
  run headers.

## Contracts the diff touches

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| `ACTION_LIMITS` format (persisted) | `actions.yaml` v0 → v1 with `imagine:` | `loaders.load_action_limits` (via `data.action_limits`), `inputs.build` | v1 read, and v0 refused by version with a reason (`limits.py::_V0_REFUSED`). Tested by `test_the_committed_v0_action_limits_are_refused_by_version_not_migrated` and by the parametrized case in `test_bad_limits_files_are_refused_loudly` |
| `ActionLimits.imagine` (field) | none → `from_document` builds a `Budget` | `Applier._imagine`, `Simulation.identity`, `Checkpoint.limits` → `restore`, `_check_documents`, the specgen `burn.py` and `protocol.budget()` | the world's budget; `_check_documents` compares it through dataclass equality, tested by `test_a_checkpoint_refuses_documents_whose_budget_differs` |
| Stage 2 budget (call) | `DEFAULT_BUDGET` → `world.limits.imagine` | `imagination.judge` | the data's budget; the plant test `test_stage_2_judges_against_the_budget_its_worlds_data_gives` goes through `step` |
| `validate(..., budget)` (call) | had a default → required | `protocol.place_verdict`, the tests | the data's budget; the corpus test holds the verdicts identical |
| Header `budget` member (wire/persisted) | `digest(asdict(DEFAULT_BUDGET))` → `digest(asdict(world.limits.imagine))` | `intent_log.WORLD_KEYS`, replay's world comparison | the same digest at the shipped values (`82d02…`, unchanged in both goldens) |
| Header `content["action limits"]` | v0 `940c…` → v1 `0997…` | replay | it moved; the move is named in the README and the re-recorded `alley.log` |
| Data bytes `world/actions.yaml` | `b81c706f…` → `a8767c34…` | `specgen/score.py::read_run` (`_current_data`), `specgen1b/provenance.py::drift` | **stage 1: refused (W1).** Stage 1b: it already drifts on `src_tree` (`744ee08…` recorded, `932a472…` on main), so the data adds no new refusal there |
| `DEFAULT_BUDGET` (test-only copy) | `Budget()` | `specgen1c/parts.py` and its tests | the same values, held equal to the data by `test_the_test_only_budget_is_the_game_datas` |
| `boundaries.md` §6.3, §10, §12 item 4 (claims) | | | corrected in place; no other design document restates `DEFAULT_BUDGET` or "engine defaults" (grep) |

**The path from end to end.** `actions.yaml` goes through `ACTION_LIMITS.read` (in `loaders.load_action_limits`
and `inputs.build`) to `ActionLimits.from_document`, then `Budget(**doc["imagine"])`. From there:
`Simulation.from_documents` → `from_scene` → `World(limits=)`, then `Applier(world)._imagine`, then
`judge(..., world.limits.imagine)`. `Simulation.identity["budget"]` reads the same object, and `world_of` / `header_of`
write it into the header. `take()` copies `world.limits` into `Checkpoint.limits`, then `Checkpoint.world()` and
`restore`. Every step has a caller. None is a host process under `src/`: no code there builds a `Simulation` from
data yet, so the shipped path today is tests, replay and the spikes. The brief allows that.

**Can stage 1 and stage 2 use different budgets, or a world's budget disagree with its header?** Stage 1 (`parse`)
has no caller under `src/` (`imagine` has no wire message, T16). Its callers (`burn.py`, `score.py`, `_sim.imagine`)
pass the world's or the data's budget. Even so, `judge` re-checks the counts and the name length against the world's
budget (`_within_budget`), so a looser stage 1 can't admit anything. A stricter one only refuses before the log.

The header's `budget` and its action-limits digest come from one `build` in `from_documents`, and from one `take` in
a checkpoint. They can disagree only through a hand-built `Checkpoint` restored without documents (N1).

**Fixtures.** `v1/actions.yaml` matches the reader, held value by value by
`test_the_committed_v1_action_limits_still_load`. `schemas.txt` (`v1`, `old={0: 'refused'}`, the four `imagine`
fields with units) passes `test_formats`. The v0 header golden is regenerated as its test's docstring says. The
intent log format didn't change, and the old golden still reads.

## Findings

### W1: SHOULD-FIX: stage 1's scorer refuses every committed stage 1 run, and the branch doesn't name it

`spikes/specgen/score.py::read_run`, through `_current_data`

`read_run` refuses a run whose recorded `data_sha256` differs from the tree's. Every stage 1 run records
`world/actions.yaml` as `b81c706f…`, which is `origin/main`'s bytes. Adding the `imagine:` section changes them to
`a8767c34…`.

**Failure scenario.** On this branch, `score.read_run(Path("runs/R-A0-dev.jsonl"), "dev")` raises `ScoreRefused: ...
was run on other data than this tree's`. Its frozen check passed first, so on `origin/main` the same call reads the
run. Stage 1's published numbers can no longer be re-derived from the tree at the commit that edits `score.py`.
`_voxel_m3`'s new `protocol.budget()` line, the M3 path this diff changes, can't be reached through `score`'s CLI on
any committed run.

The brief's promise, that "every verdict on stage 1's … committed corpora stays identical", is held only by
`tests/_spec_corpus.py`, which reads the runs without `read_run`. So the test passes while the scorer refuses.

Neither the README ("Two goldens break, named"), the roadmap row nor the commit names this third break. The values
didn't change, only the bytes, so the refusal is a false positive in substance, but it is a real refusal.

**Fix (unverified):** the author or the owner picks one:
- (a) name the break where the other two are named, and say stage 1 rescoring happens at its recorded commit (as
  stage 1b does already);
- (b) have stage 1's data check compare the documents `ACTION_LIMITS` reads, minus the section the step added, which
  is a scorer change inside a closed spike.

Either way, the branch must not stay silent.

### N1: NIT: a restore without documents doesn't cross-check `Checkpoint.limits` against `Checkpoint.named`

`src/simcore/core/checkpoint.py::Checkpoint.check`

`Checkpoint` is a public frozen dataclass. For example, `dataclasses.replace(cp, limits=other)` followed by
`Simulation.restore(cp)` (no `documents=`) gives a simulation whose header `budget` digest is `other.imagine`'s, while
its `content["action limits"]` digest, from `named`, is still the run's. The header then contradicts itself, and the
next segment judges against a budget its documents don't hold.

This gap existed before the branch for the ignite and strike limits. The branch adds a second header witness that can
now visibly disagree. Nothing on the shipped path builds a `Checkpoint` except `take`.

**Trigger:** step 9's save format, when checkpoints are read from files.

### N2: NIT: the README doesn't record that stage 1b's session was told about the `protocol.py` edit

`docs/design/reviews/imagine_budget/README.md`

O178 Q14 and brief item 4 require telling stage 1b's session before the first push that touches `spikes/`. The
README's author notes don't say whether that was done. If it wasn't, stage 1b can find its `spike_tree.stage1`
drift unannounced.

**Fix (unverified):** a line in the README saying when it was done, or that it waits for the push.

## Status

All three are `open`.
