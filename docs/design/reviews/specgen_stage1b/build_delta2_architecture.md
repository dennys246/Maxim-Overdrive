# Stage 1b build, delta round 2: Architecture

I reviewed `1de3889..15f2f80`: the delta 1 fold (2bf2782) and the owner's rulings (15f2f80). My lens covered root cause against band-aid, layer and owner, separation of concerns (`runcell`/`run`, `prompts.run_ids`, `runset`'s new checks, the frozen `__init__.py` with `check_stage1`, and `scorer.estimable` and `labelled`), O103 and the brief and plan edits, and anything now stated in two places.

I edited nothing in the worktree. My scratch is under `<scratchpad>/review/delta2/architecture/`. I ran one scratch probe, `test_probe_seed.py`, which uses the package's own `_support` fixtures (2 passed; it is described under SA1 and SA2). I also started `pytest spikes/specgen1b/tests/test_specgen1b_runs.py`, but it hadn't finished on the loaded Mac when I handed off, so I have no result for it. I did not rerun the full package suite (the fold claims 321).

Budgets hold. `wc -w` gives the brief 2,496 words and the plan 2,032, both at or under 2,500.

## Delta 1 and round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| AD1 | fixed | `header`, `run_cell`, the samplers and `choose_prompts` are now in `runcell.py`, which `freeze.FROZEN` lists. `run.py` keeps argument parsing, the server and file naming. `runset._check_prompts` refuses a header whose `prompts.ids` aren't `prompts.run_ids(what, iteration)` (or the sealed file's ids at the test), and refuses any sample of another prompt. `records._check_header` already ties split to kind (`WHATS`), so the split rule left in `run.py` can't produce a run the scorer accepts under a wrong context. `__init__.py` is frozen. The prompt-choice scenario I named is closed. Two neighbouring decisions remain unchecked at scoring, the seed and completeness: new findings SA1 and SA2 |
| AD2 | fixed (owner ruling, marked as the author's) | Plan §4 reads "from the 127 possible ones". The round 1 fold's A5 row notes the correction |
| AD3 | fixed | Brief §4's feedback line says "per cause: O101, O103". O103 records `domain`'s sentence and `plan_form`. The README now calls 100 m "`subcell_solids.md`'s proposed `coordinate_limit_um` … the rule §2.1 states". A leftover is NIT NA2 |
| AD4 | fixed | The README cites O102 for the readings, no longer restates them, and cites the slice to plan §4's owner line |
| AD5 | rejected (the author's reason accepted) | `estimable` and `labelsets` are frozen together, so after the freeze they can't drift apart. Before the freeze, `test_an_iterations_four_labels_stand_for_their_whole_cell` (l. 344) and the C2 test (l. 363) pin the not-estimable cases. Remaining risk: if the test-time 25% fault draw were removed while `estimable` still marked test B-arm C0 as estimable, that would surface only through `test_items`' own tests. For a spike frozen as a unit, that is acceptable |
| AD6 | fixed | `B_ARMS` is imported at the module top and the `noqa` is gone |
| A2 (part 3) | fixed | `pack._check_instructions` refuses an H1 delta without `$functions`. `test_specgen1b_loop.py` l. 377 replays round 1's "chair, leg" scenario |
| A7 | fixed | `specgen1b.check_stage1` runs at package import and refuses any of stage 1's five bare names that resolves outside `spikes/specgen/`. `test_a_stage_1_name_resolving_elsewhere_refuses_the_import` covers it. Both the path and the check now sit in the frozen `__init__.py` |

## New findings

### SHOULD-FIX

**SA1. `runcell.py::run_cell` (its `seed` parameter), `run.py::_run` and `runset.py::load`: the sampling seed is still decided by the unfrozen caller, it has two owners, and scoring doesn't check it. As a result, two runs of one cell at different seeds are scored as one population.**

How the seed is owned now:
- `run_cell(head, out, chosen, sample, *, seed)` writes `seed` into every sample's key. Its caller is `run.py`, which is unfrozen and passes `inst.seeds["sample"]`.
- `b_arm_sampler` doesn't take that seed. It reads `inst.seeds["sample"]` itself. So for B arms, the seed recorded in the key and the seed actually sampled come from two places.
- `a3_sampler` takes its seed from `run.py`.
- Neither `runset` nor `records` compares a key's seed with `inst.seeds["sample"]`.
- `runset.load` refuses a duplicate `SampleKey`, but the key includes the seed, and nothing limits a cell to one file.

I verified this with `test_probe_seed.py::test_two_seeds_in_one_cell`. I wrote two S/B1 files for iteration 2's slice through `runcell.run_cell`, one with `seed=0` and one with `seed=7`. `runset.load` accepted both, returned 40 outcomes for the 20-prompt slice, and gave `Context(split='tuning', iteration=2)`. The seed-7 file's replies were in fact sampled at seed 0, because `b_arm_sampler` ignores the parameter, yet its keys say 7.

Failure scenario: C2's client is built in `run.py` after the freeze, as plan §9 schedules. An edit there passes another seed to `run_cell` or to `a3_sampler`, or a run is restarted into a second file under a new seed. The scorer then does two things wrong:
- It counts every prompt twice in the cell's metrics and in `objective_c1_candidate_mean_b_arms`.
- For the A3 rerun, it compares drift against stage 1 at a seed plan §4 doesn't name.

The next pack is then chosen on that number. This is the class of problem AD1 described, which the fold closed for prompts but not for seeds.

Proposed fix (unverified), root cause first:
- Have the frozen side own the seed: `run_cell` and both samplers take it from `inst`, not from the caller.
- Have `runset` refuse a sample whose key's seed isn't `inst.seeds["sample"]`.

**SA2. `runset.py::_check_prompts`: a run's samples are held to be a subset of its kind's prompts, not equal to them, so a partial run is scored, the final test's included.**

The check refuses stray prompts only. `runset.py`'s docstring says no number mixes populations, but a run that stopped partway still passes. I verified this with `test_probe_seed.py::test_a_partial_run_is_scored`: a B1 tuning file holding 5 of the slice's 20 prompts was accepted.

`cell_metrics` reports `samples`, so a careful reader can see the shortfall. But nothing refuses or flags it in either of these places:
- the objective, a mean over B arms whose cells may cover different prompt subsets;
- `decision`, where `require_labels` checks labels only for the outcomes present.

Failure scenario: a test-set run on the mini dies at prompt 80 of 100, and is resumed only for some arms or not at all. Plan §6's rule then runs on arms over different, smaller prompt sets, with no refusal.

Proposed fix (unverified): `_check_prompts`, or a run-set-level check, compares the set of `(prompt, seed)` in each file with its header's ids. It then either refuses an incomplete run or makes the scoring name it, the way `--rescore-on-this-tree` names moved files. Which of the two to choose is a contract question for the owner.

**SA3. `stage1b_plan.md` §5 (l. 110): "(brief §5 reports C0 for every arm)" now contradicts brief §5 and O103.**

O103 (3) rules that C0 is reported only where the draw supports it, and that C2's C0 at the test is not estimable. The brief's §5 now says "wherever the draw supports them (… O103)". The plan, which is the pre-registration, still states the old rule as a justification. WD4 (c) named this sentence, and the fold didn't edit it.

Failure scenario: the freeze round or a later reader checks the scorer against the plan, finds C2's C0 reported as None, and reads it as a defect; or "fixes" the scorer to estimate C2's C0, which the draw can't support. The plan and the brief disagree on one contract point, which is the two-places condition the one-owner rule forbids.

Proposed fix (unverified): cite O103 there, or cut the parenthesis. Either fits within the plan's budget at 2,032 words.

### NIT

**NA1. `scorer.py::labelled` (`int(label_set[1:])`) and `scorer.py::_labels`/`_draw` (`f"k{…:02d}"` twice): the label-set name's format has no single constructor or parser.**

`labels.SET_NAME` defines it as a regex. The scorer builds names in two places, and `labelled` parses the iteration back out of the name, even though `_labels` already knows `ctx.iteration` and has just checked that the set matches it.

Failure scenario: someone changes the naming, for example widening it to `k[0-9]{3}`. The builders and the regex get updated, the slicing parse is missed, and `labelled` computes the wrong slice's population without raising.

Proposed fix (unverified): pass the iteration (or the population) into `labelled`, and let one function in `labels` own name construction.

**NA2. `stage1b_brief.md` §4 step 2, and `spikes/specgen1b/README.md` "A value beyond the coordinate domain".**

In the brief, step 2's parenthesis cites "`plan_form`: O103", but step 2 still defines `out_of_range` only as the 300 cm reach. The `domain` cause, which O103 (1) puts in step 2, is reachable from the brief only through the feedback line's "per cause: O101, O103".

The README restates O103's three points, the domain cause, `plan_form`, and C2's C0. The domain line cites §2.1 and `subcell_solids.md` but not O103. That is the restatement AD4 removed for O102, now repeated for O103.

Failure scenario: someone reading step 2 as the contract misses that B0 replies can fail as `domain` before the reach check. An edit to O103 leaves the README's copy stale.

Proposed fix (unverified): put "domain: O103" in step 2's cite. It is a few words, and the brief's budget leaves 4. In the README, cite O103 instead of restating it.

**NA3. The run-kind vocabulary (`b-arms`, `a3-rerun`, `c2`) is stated as bare strings in five places.**

The places are:
- `records.WHATS` (kind to split)
- `runset._check_what` (kind to arm and pack, as a dict indexed `ok[what]`)
- `prompts.run_ids`
- `runcell.choose_prompts` (its `source` label)
- `run.py` (the split rule and the file stems)

Failure scenario: a kind added to `records.WHATS` before the freeze but not to `_check_what` makes `ok[what]` raise a `KeyError` traceback, not a `FileRefused`. Once frozen, they can't drift apart.

Proposed fix (unverified): one table of the kinds and their properties, read by all five.

## Checked with no finding

- `runcell.py` has one job: what a run writes and which prompts it samples. `run.py` is now argument parsing, the server and file naming. Its remaining decisions (split, `run` dict, arm) are each rechecked by `records` or `runset`, or re-derived by `outcomes` (`schema_digest`). The exception is the seed (SA1).
- `prompts.run_ids` is the one owner of a tuning-side run's prompts. `choose_prompts` and `runset._check_prompts` both read it, and both read the test ids from `read_test_prompts` at the frozen hash.
- `runset._check_what` and `_one_pack` keep to `runset`'s one concern. Removing `Outcome.run` takes away a second copy of the header's run fields.
- `scorer.estimable` and `labelled`: taking `drawn` from the key's rows is the right owner for "what was drawn" (WD1). The population filter goes through `prompts.slice_ids`, which is also the draw's owner.
- `freeze.py`'s docstring now states honestly that `spike_tree.stage1b` isn't compared, and why.
- O103 says what the owner ruled: the domain cause and its sentence, `plan_form` as the loop's own code, and C2's C0 not estimable, with the reasons why no decision reads it. The iteration B arms' non-estimable C0, which O103 also lists, follows from plan §5's draw. The brief carries a short cite in §4 and §5 as ruled. The index is regenerated, and plan §4 reads 127.

## Counts

- Status table: 7 fixed (AD1, AD2 by owner ruling, AD3, AD4, AD6, A2 part 3, A7), 1 rejected (AD5), 0 open, 0 deferred.
- New findings: 0 BLOCKER, 3 SHOULD-FIX (SA1, SA2, SA3), 3 NIT (NA1, NA2, NA3).
- Gaps in my checks: I didn't rerun the package suite, and the `test_specgen1b_runs.py` run I started had not finished when I handed off. My only runs were the two scratch probes, both passing, which demonstrate SA1 and SA2.
