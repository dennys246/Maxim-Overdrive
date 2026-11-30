# Stage 1b build, delta round 1 fold: the author's account

The six delta reports in this directory (`build_delta1_*.md`) read 1de3889. This is the author's account of how each
finding was folded. **Every status is the author's proposal** (O25); the next delta round's readers read the tree and
set them. The owner ruled the three items the account first marked as waiting (2026-11-30): O103 and the plan's
count.

## How fixes were checked

Every code fold has a test, and every new guard was proven by deletion: 33 single mutations of the fold's mechanisms,
each run on the mini against the tests that guard it, all 33 red (the list is in the fold commit). A first batch
showed one green that was a stale `.pyc`: two consecutive mutations of `scorer.py` changed its size by the same amount
within one second, so Python imported the previous mutation's bytecode. The batch was rerun with the caches removed
and bytecode writing off. The package's tests pass (321); `mypy --strict` is clean on the package's modules. The tests aren't strict-clean: 24 errors, all
present at 1de3889 (mostly bare `dict` annotations), none added by this fold.

## BLOCKER

| Id | Fold | Proposed |
|---|---|---|
| XD1 (WB2's rest) | `scorer.labelled` takes the label set: an iteration's set (`kNN`) computes each cell's composites over the slice's samples only, since `labelsets.iteration_items` draws from the slice; the A3 rerun, run on all 150 dev prompts, is no longer divided by them. Unit test with off-slice A3 samples; the CLI test now runs a dev A3 rerun on the whole pool and checks its C0 is the slice's rate over 20 samples | fixed |

## SHOULD-FIX

| Id | Fold | Proposed |
|---|---|---|
| AD1, WD5 | `header`, `run_cell`, the samplers and `choose_prompts` move to `runcell.py`, frozen; `run.py` keeps argument parsing and the server (still unfrozen, for C2). `prompts.run_ids` is the one owner of a tuning-side run's prompts, read by `choose_prompts` and by `runset`, which refuses a run whose header's ids aren't its kind's (iteration k's slice, the dev pool, the sealed file's ids) or holding a sample of another prompt; a test run needs the sealed file. `__init__.py` is frozen. `freeze.py`'s docstring now says scoring doesn't compare `spike_tree.stage1b`, and why | fixed |
| WD1 | `scorer.estimable` reports no estimate while any item drawn from the cell is unlabelled ("n of m drawn items unlabelled"), from the key's rows | fixed |
| WD2, DD3 | `scorer._labels` refuses a label set that isn't the run set's (`kNN` for iteration k, `test` for the final test, none for a dev A3 rerun scored alone; a test A3 rerun scored alone takes `test`, and then `--decide` crashed until build delta 2, XN6) | fixed |
| WB1, DD2 | `runset._one_pack`: one pack across every B-arm and C2 run of a context | fixed |
| TD1 | The fuzz test builds plans whose `rests_on` and `part` name real parts (now and then a taken name or a missing part), runs all four B arms, is derandomized, and fails below measured reach floors: r1 at step 5 (58 at 600 examples; floor 40), step 5's faults on an r1 plan fed back (14; floor 10), and seven step 2 and 3 causes. The docstring states what it reaches and which causes have unit tests instead | fixed |
| TD2 | `records._check_header` types `src_tree`, `spike_tree` (text `stage1` and `stage1b`), `lockfile`, `data_sha256` and the prompts' ids; `provenance.drift` reads them unguarded | fixed |
| DD1 | The two-hash-seed test's B1 cell holds two S2 codes, and R's replies are rotated so S and R differ; it asserts both | fixed |
| XD2 | Two in-process `--check` tests: relative paths, `--labels`, `--labels-dir`, `--test-prompts` and `--rescore-on-this-tree` reach both children absolute; a failing child exits 2 with its `refused:` line | fixed |
| XD3 | Tests for the A3-alone split refusal and for `--draw test` on a tuning run set | fixed |
| AD2, WD3 | Plan §4's "120 possible" was wrong: the dev pool holds 127. The owner confirmed 127, and the line says so | fixed (owner ruling) |
| WD4 | O103 (owner): `out_of_range`'s `domain` cause and its sentence, `plan_form` as this loop's own code, and C0 reported only where the draw supports it (an iteration's B arms and C2 are not estimable). Brief §4 and §5 cite O103, at 2,496 words | fixed (owner ruling) |

## NIT

| Id | Fold | Proposed |
|---|---|---|
| TD4, XD4 | The domain test sits at 10,001 cm (and -10,001); 10,000 cm gets the reach sentence; a -10,000 cm minimum reaches `place` as `outside_extent` | fixed |
| X17 | A cylinder whose top passes 300 cm (301, and 10,000) is step 2's reach fault | fixed |
| WD7 | The sentences test ties `domain`'s "0 to 300 cm" to the instrument | fixed |
| TD3 | `runset` refuses a run whose kind doesn't match its arm and pack (b-arms a B arm on a pack, a3-rerun A3 on `stage1-a3`, c2 a hosted arm) | fixed |
| DD4 | `iteration_items` reports an absent cell as short by all four | fixed |
| XD5 | Tests: a key without `cut` and a labels header with one are refused; a fractional `scored`; the A3 header's retries come from `arms.yaml` (the test makes them differ from the loop's) | fixed |
| XD6, WD8 | `Outcome.run` removed | fixed |
| XD7 | The dead branch is gone; a pack keeping "never overlap" and adding "may overlap" is refused, which only `_OVERLAP_ALLOWED` catches | fixed |
| A2 (part 3) | `read_pack` refuses an H1 delta that doesn't name `$functions` | fixed |
| A7 | `specgen1b.check_stage1` refuses the import when a stage 1 name resolves outside `spikes/specgen/` | fixed |
| AD6 | `B_ARMS` imported at the top of `instrument.py` | fixed |
| AD3, AD4, BB3 | README (the brief's part was not done here, contrary to this row's first wording; build delta 2 added it, BN1): step 4's engine-written exception on the feedback row; 100 m called `subcell_solids.md`'s proposed value of the rule §2.1 states; the O102 readings cited, not restated; the slice cited to plan §4's owner line | fixed |
| AD5 | Kept: `estimable` infers what a draw supports from the set and arm. Both modules are frozen together, so they can't drift apart after the freeze, and a test fails if C2's or an iteration B arm's C0 becomes estimable | rejected (reason above) |
| DD5 | The scorer doesn't compare the installed packages with the lockfile. Trigger: the final test's scoring; until then the README's scoring steps say to run `scripts/check_lock.py` first | deferred |
| WD6 | The checklist's W14 row was marked done before its evidence held; it is done again with the rerun's numbers | fixed |
| W14 | The report now records its arms, prompts and seeds. Rerun on the mini (build 10621, model S, pack `a2d1e446…`, B1 and B3, 10 prompts, seeds 0 1 2): 60 replies, 0 truncated, 60 checked, 0 violations (`evidence/probe_grammar_S.json`), on code identical to 2bf2782's (the run's WIP commit isn't on the branch; build delta 2, WN4). Model R not probed: the grammar is the server's, the same for both models | fixed |
| WD9 | The `$functions` line is intended; nothing has run on the old text; W14's rerun covers the pack's hash | rejected (reason above) |
| X8 (O5) | Test: an overflowed attempt is re-derived as truncated | fixed |
| X9 | Test: `run.main` past provenance writes one file per arm over iteration 1's slice, and the A3 rerun over the dev pool | fixed |
| X16 (O6) | Test: C2's reply with prose around its JSON is re-derived without the grammar it ran without | fixed |
| XD8 | The round 1 account said 50 mutations, the commit 51; the account now says 51 | fixed |

The `test_each_sentence_names_exactly_its_indices` mapping the Bio-faithful reader noted (`plan_form` at step PLAN)
now maps it to step 2.
