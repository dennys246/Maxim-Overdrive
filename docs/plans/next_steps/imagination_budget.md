# The imagination budget's home (`phase1/imagine-budget`)

Step 6b left stage 2 judging every `imagine` against `imagination.DEFAULT_BUDGET`, a code constant, where O23
(`boundaries.md` §12 item 4) makes per-actor budget values game data loaded through a gate, as `ActionLimits` is
(`reviews/imagine_intent/README.md`, open items). The header already carries the budget: O123 (1) ruled it a member, and
6c built it as `Simulation.identity`'s `budget` digest. Start when the third planning PR has merged and the owner has
ruled planning_3 question 5 (which file). Finish before 6.0b (which judges spec v1 against this budget), step 7 and
`phase1/agents`, the first hosts that could pass an actor's budget. Follow [`rules.md`](rules.md).

**Your one job:** the budget an imagined object is judged against comes from a data file read by a file gate, is
held by the world the simulation was built from, and is the one value stage 1, stage 2, the header and the spec
generator's validator all read.

## Scope

1. **The data.** As the owner rules question 5; the recommendation is an `imagine:` section in
   `data/world/actions.yaml`, so `ACTION_LIMITS` moves to version 1 and its v0 is refused by version (a repo-only
   format: no migration, `checklists.md` 3b's rule), with a refusal test and v1 golden fixtures under
   `tests/fixtures/formats/`. Under another answer, the same steps apply to that file, and a new header document is
   an `intent_log` version bump with its migration (`sim_core.md` §14).
2. **One budget for every actor now,** the section's single entry. Per-actor values (by archetype, `boundaries.md`
   §6.1 rule 3) arrive when 5b's archetypes exist. The `Budget` contract's owner is `boundaries.md` §12 item 4 (O23:
   the mechanism is engine, per-actor values are game data through a gate); state there how a per-actor table will
   key, and reserve nothing in the format that isn't read. Two statements contradict it today and are corrected in
   place to link it: §10's "`Budget` values are engine defaults (O23)" and §6.3's header list, which names "the
   imagination budgets" as a document apart from the action limits.
3. **The wiring.** `inputs.build` reads the budget with the other world documents; `World` (or `ActionLimits`) holds
   it; the applier's stage 2 judges against the world's budget, not `DEFAULT_BUDGET`; `parse` takes it from its
   caller as today. `restore` refuses a checkpoint whose budget differs, as it does the action limits (O153 (1)).
   `imagination.validate`, the spec generator's validator, takes the budget from its caller with no default
   (under question 14's answer; see item 4).
   `DEFAULT_BUDGET` goes from `src/`, or survives only as the value a test-only world uses, with no `src/` reader.
4. **The callers outside `src/`.** `spikes/specgen/burn.py` and `spikes/specgen/score.py` read `DEFAULT_BUDGET`, and
   `spikes/specgen/protocol.py::place_verdict` calls `validate` with three arguments, relying on its default; each moves
   to the budget the game's data gives (`maxim_overdrive.data`), and every verdict on stage 1's and stage 1b's committed
   corpora stays identical (6b's corpus test holds it). Stage 1b scores from its recorded commit, and `protocol.py` is
   its scoring module (not one of the five files `protocol.FROZEN` pins): its edit (one argument, the data budget) waits
   on planning_3 question 14. If the owner refuses it, `validate` keeps its default until stage 1b's scoring code moves,
   and the exit test's first line also allows `validate`'s signature line. Either way, tell stage 1b's session and the
   owner before your first push that touches `spikes/`. `spikes/specgen1c/` is stage 1c's, still running (step 3 merged as #128): leave
   its readers alone (at `e28b94e`, `parts.py` and its `tests/`' parts, sentences and view tests; `git grep
   DEFAULT_BUDGET spikes/specgen1c` for the current list) (they keep working while
   `DEFAULT_BUDGET` survives as item 3's test-only value, so keep it until they move), and record their move as an open
   item for stage 1c's next build step.
5. **The header and the golden.** The header's `budget` member keeps its form, a digest of the budget's values. Under
   the recommended answer the values don't move, but the actions document's digest does, so the replay golden
   (`tests/fixtures/replay/`'s live golden: its newest directory, `v1/` once 5a merges (O191), never an older one) is re-recorded on CI's Linux image (O152 (4), O153 (2)), and the commit names the
   break (`sim_core.md` §12).

**Not yours:** per-actor values; 5b's `actions.yaml` change for vocabulary v1 (if 5b merges first, you take the next
version; if you merge first, 5b's becomes the one after yours); the thought budgets (`data/agents/`,
`phase1/agents`).

## Files you may touch

`data/world/actions.yaml` (or the file the owner names), `src/simcore/core/` (`limits.py`, `imagination.py`,
`applier.py`, `inputs.py`, `world.py`, `simulation.py`), `src/simcore/adapters/loaders.py`,
`src/maxim_overdrive/data.py`, `scripts/lint_gates.py` and `scripts/gate_rows.py` (a changed gate row), `tests/`,
`tests/fixtures/formats/`, `tests/fixtures/replay/`'s live golden (the re-record; its newest directory, `v1/` once 5a merges), `spikes/specgen/` (the budget's callers:
`burn.py`, `score.py`, and `protocol.py` under question 14),
`boundaries.md` §12 item 4, §10's `Budget` line and §6.3's header list (in place), `docs/roadmap.md` (this step's rows),
and `docs/design/reviews/imagine_budget/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary (a new gate path) and Determinism and replay (the golden).
One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

None expected. If a record needs an id, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question
9 is ruled; if it is ruled as recommended, take the next free id at writing time, checked against `main` and every open
branch.

## Exit test

```bash
set -e
! grep -rn 'DEFAULT_BUDGET' src/ | grep -v '^src/simcore/core/imagination.py:[0-9]*:DEFAULT_BUDGET =' || exit 1
! grep -rn 'DEFAULT_BUDGET' spikes/specgen/ --include=*.py || exit 1
grep -qE '^imagine:' data/world/actions.yaml        # under question 5's answer (a); under (b) or (c), the ruled file's section
.venv/bin/pytest -q tests/test_imagination.py tests/test_imagination_corpus.py tests/test_validation.py tests/test_replay.py tests/test_formats.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Prove the wiring by planting a world whose data budget allows half the mass: an `imagine` the default admitted is
refused `over_budget` through `Simulation.step`. Then `prepush: PASS <sha>` and every CI job read as `rules.md` says
(six jobs since O169).
