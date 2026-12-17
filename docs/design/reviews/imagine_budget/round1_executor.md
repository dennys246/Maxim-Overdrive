# Round 1: Executor

Reviewer: Executor lens, independent. Diff: `git diff origin/main...phase1/imagine-budget` at `748baf9`. Plants were
run only in a `git archive 748baf9` copy under a scratch directory, with `PYTHONDONTWRITEBYTECODE=1`,
`PYTHONPATH=<copy>/src:<copy>` and the worktree's venv. Nothing in the worktree was changed except this file.

**Verdict: no BLOCKER and no SHOULD-FIX. The budget is wired through every reader the brief names, each wire has a
test that goes red when it is cut, and the two goldens move only by the action limits entry. Two NITs.**

## What I ran and what it showed

**The brief's exit test** (from `docs/plans/next_steps/imagination_budget.md`, "Exit test"), run in the worktree at
`748baf9` with a clean tree:

- both `DEFAULT_BUDGET` greps: no hits beyond `src/simcore/core/imagination.py:64:DEFAULT_BUDGET = Budget()`;
- `grep -qE '^imagine:' data/world/actions.yaml`: matches;
- `pytest -q tests/test_imagination.py tests/test_imagination_corpus.py tests/test_validation.py tests/test_replay.py
  tests/test_formats.py` (with `-p no:randomly`): `2113 passed, 1 skipped, 2 xfailed in 80.72s`. The skip is
  `test_imagination_corpus.py::test_the_validator_gives_every_corpus_spec_the_verdict_place_gave`, which is gated
  `slow` behind `MAXIM_OVERDRIVE_ALL_TIERS`;
- `scripts/lint_standards.py --base origin/main`: rc 0. The whole block exited 0.

Because the exit test skips the corpus test, I ran it separately: `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest
tests/test_imagination_corpus.py` gave `2 passed in 174.00s`. Every stage 1 and stage 1b corpus verdict is unchanged
at the data budget.

**Does every reader take the world's budget?** I read each site in the tree:

| Reader | At `748baf9` |
|---|---|
| `applier.py::Applier._imagine` (stage 2) | `imagination.judge(grid, action, self._world.limits.imagine)` |
| `simulation.py::Simulation.identity` `budget` | `digest(asdict(self._world.limits.imagine))` |
| `simulation.py::_check_documents` (`restore(documents=)`) | `build(documents)` reads `imagine:` through `ACTION_LIMITS`; the refusal fires on the action limits entry's digest and on `inputs.limits != checkpoint.limits`, and `Budget` is an eq dataclass field of `ActionLimits` |
| `imagination.py::validate` | `budget` is required; there is no default |
| `spikes/specgen/protocol.py::place_verdict` | `validate(..., budget())`, where `budget()` is `action_limits().imagine` |
| `spikes/specgen/score.py::_voxel_m3` | `protocol.budget()` |
| `spikes/specgen/burn.py::lit` | `parse(spec, OFFSET_M, world.limits.imagine)`, and the world is built with `limits=action_limits()` |

No code under `src/` calls `imagination.parse`, `judge` or `validate` other than the applier and `validate` itself.
`DEFAULT_BUDGET` has no reader under `src/` or `spikes/specgen/`. Its remaining readers are `spikes/specgen1c/`
(`parts.py` and three test modules) and `tests/test_imagination.py::test_the_test_only_budget_is_the_game_datas`, as
the README says.

**Plants. Each mechanism was deleted to see whether a test goes red:**

| Plant (in the copy) | Result |
|---|---|
| The applier judges against `imagination.DEFAULT_BUDGET` again | `test_stage_2_judges_against_the_budget_its_worlds_data_gives` FAILED (`True != False`: the halved world accepted the 360 kg slab) |
| `identity`'s `budget` digests `DEFAULT_BUDGET` again | the same test FAILED at line 408 (the halved header's digest equals the shipped one). It was the only failure across `test_imagination`, `test_replay`, `test_formats` and `test_intent_log` (2005 passed) |
| `ActionLimits.from_document` builds `Budget()` and ignores `doc["imagine"]` | the same test FAILED (`halved.limits.imagine` assertion) |
| `refused={0: _V0_REFUSED}` removed from `ACTION_LIMITS` | three tests FAILED: `test_the_committed_v0_action_limits_are_refused_by_version_not_migrated`, `test_bad_limits_files_are_refused_loudly[...version must be 1, got 0...]` and `test_every_formats_schema_is_the_one_committed` |
| `protocol.budget()` returns `max_mass_kg=1.0` | the corpus test FAILED under `ALL_TIERS` (`1 failed, 1 passed in 150s`). It passes without the tier variable, because the test is skipped |

So the half-mass plant test proves the wiring: it is red for the stage 2 wire, for the header wire and for the loader
wire. The v0 refusal is tested twice, through the golden and through an inline file.

**The goldens.** I parsed both files on `origin/main` and at `748baf9`:

- `tests/fixtures/formats/v0/intent_log_header.json`: one line. The only member that differs is `content`, and in it
  only the `action limits` entry, which goes from `version 0` with digest `940cdfed…` to `version 1` with digest
  `099745cb…`.
- `tests/fixtures/replay/v0/alley.log`: 21 lines, and only line 0 (the header) differs, in the same entry. The
  environment and all 20 record and tick-digest lines are byte-identical.

I recomputed `digest(ACTION_LIMITS.read(<data/world/actions.yaml>))`, which is `sha256/c14n-1:099745cb…a555`, and
`digest(asdict(Budget()))`, which is `82d02eee…134c`, the unchanged `budget` member. The values didn't move, so the
budget digest didn't either, as the brief predicts. The goldens are honest. I didn't rerun the Linux re-record; CI's
Linux job remains the arbiter for the replay golden's tick digests.

**Rejection paths of `imagine:`.** `test_act_validation.py::test_bad_limits_files_are_refused_loudly` covers an
unknown key, a missing key, a non-mapping, NaN, zero and negative reals, both `Whole` bounds of `max_primitives`, a
non-whole number, `max_name_chars` above its bound and a string value. A missing `imagine:` section is covered too.
I also put other inputs through `load_action_limits` by hand; each was refused with its field named:

- `imagine: null`
- `imagine: {}`
- `max_name_chars: 0`
- `max_extent_m: .inf`
- `max_mass_kg: true`
- `max_primitives: 32.0`

Integer masses (`500`) load as floats, as for the other sections. Both of the `TypeError` paths are tested: a mapping
passed as `ActionLimits.imagine`, and `validate` called without a budget.

## Findings

**E1. NIT. `tests/test_act_validation.py::test_bad_limits_files_are_refused_loudly`, the new `max_primitives` and
`max_name_chars` cases.** Five of the eleven new cases match only the field name (`"max_primitives"`,
`"max_name_chars"`). Every refusal of those fields contains its name: a missing key, an unknown key, a bound error and
a type error all do. Suppose a change makes `Whole(1, 4096)` accept 4097 but some later check refuses the value with a
different message that names the field. The case stays green, so it doesn't pin which rule refused the value. The
neighbouring cases pin the rule (`must be above 0`, `must be a finite number`). Proposed fix: match the rule, for
example `max_primitives must be from 1 to 4096, got 4097`, `max_primitives must be a whole number, got 3.5` and
`max_name_chars must be from 1 to 64, got 65` (wording seen in my hand-run output above for the sibling values).
**Unverified** as a patch. I verified the message forms only by loading the files by hand.

**E2. NIT. `tests/test_act_validation.py::test_bad_limits_files_are_refused_loudly`, the coverage of the
`imagine:` rows.** These refusals are not in the parametrised list:

- `imagine: null`
- `imagine: {}`
- `max_name_chars: 0` (the lower bound)
- `max_extent_m: .inf`
- a boolean `max_mass_kg`

Each one is refused today (I ran them; see above), and each runs a shared `Nested`, `Real` or `Whole` branch that
other sections already test. The branch coverage of `src/` therefore doesn't depend on them. The finding is only that
"every rejection path" of this section is shown per field for some limits and not for others. If someone later
swapped `max_name_chars`'s rule for a hand-written one, its lower bound would have no test. **Unverified** as a patch.
The behaviour itself is verified by the hand run.

## Notes, not findings

- `test_a_checkpoint_refuses_documents_whose_budget_differs` is red-capable through the action limits entry's digest
  in `Identity.differences`. The separate `inputs.limits != checkpoint.limits` comparison predates this diff and is a
  second layer. The test can't tell which of the two refused, but the brief asks only that `restore` refuses, and it
  does.
- The corpus test that holds the spikes' verdicts identical runs only under `MAXIM_OVERDRIVE_ALL_TIERS=1`, so the
  gate runs it but a plain `pytest` (and the exit test) does not. I confirmed it is red-capable (plant above) and
  green on the branch.
- `spikes/specgen/` tests are outside `testpaths`, and many of them fail in an archive copy without git or recorded
  outputs: 39 failures with no plant. I didn't use them as evidence.
- I didn't run mypy, ruff or `prepush.sh`. Their results belong to the author's PASS line.
