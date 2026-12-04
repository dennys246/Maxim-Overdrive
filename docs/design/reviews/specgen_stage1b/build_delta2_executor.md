# Stage 1b build, delta round 2: Executor

Reviewed: the diff 1de3889..15f2f80 (fold 2bf2782, rulings 15f2f80). Lens: Executor. I traced each fold on the shipped paths: `scorer.score` → `runset.load` → `_labels`/`labelled`, `scorer.check`/`_with_out`, `run._run` → `runcell.choose_prompts`, and `labelpage._items`. I ran the package's tests once on a scratch copy at 15f2f80, a `git archive` committed as its own repo: **321 passed** (836 s on this loaded Mac), with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. Then I ran 53 single mutations on a second scratch copy, each against the test module that guards it (`-x`). Evidence is in `<scratchpad>/review/delta2/executor/`: `muts.py`, `muts.json`, `mutate.py`, `mut.log`.

**Process slip, corrected.** My first mutation run started on the same scratch copy the full suite was still running in. I stopped it within seconds. That left `scorer.py` mutated (XD1-pop), and I restored it with `git checkout`. The mutations then ran on a separate copy. The suite still passed 321. That mutation could only have made a test fail, never pass, so the pass stands. The worktree was never touched.

**Mutation tally: 53 run, 46 red, 7 green.**
- 2 of the greens are equivalent: TD2-ids (a non-text id is refused anyway by `_check_prompts`'s `!= expected`) and RCP-src (the header's `prompts.source` is read by nothing).
- 1 green hits a line from before the fold (O5b).
- The other 4 are below as findings.

The author's claim of 33 mutations, all red, holds wherever my mutations overlap theirs: XD1 (both the slice filter and the population flag), WD1, WD2, SD2, WB1, TD3 (three of its four branches), AD1 (ids, stray sample, missing test file), RS3, TD2, A2, XD7, DD4, A7, TB6 (duplicate id, vectors, rgb, radius, material), O5, O6, SC1–SC4, TD4, X17, RC4, RN1, X9 (run split), plus freeze membership of `runcell.py` and `__init__.py`. All red.

## Statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| XD1 | fixed | `scorer.labelled` limits an iteration set's cells to `prompts.slice_ids(k)`. Both mutations are red: XD1-pop (population never limited) and XD1-filter (`cs = every`). The CLI test now runs a dev A3 rerun over all 150 prompts beside the slice's B arms, and asserts `samples == 20` and C0 = slice C0 candidates / 20. A `samples` count over the whole pool is red too (LBL-sample). Driving the iteration draw from every prompt instead of the slice is red (DR-iter-slice) |
| XD2 | fixed | SC1 (rescore flag renamed), SC2 (`--labels` dropped), SC3 (child failure ignored), SC4 (relative `--runs`) and SC5 (`--decide` dropped) are all red |
| XD3 | fixed | RS3 and SD2 red |
| XD4 | fixed | The domain test sits at ±10,001 cm and 10,000 cm gets the reach sentence. TD4 (`>=`) and TD4b (a 1 km limit) are red |
| XD5 | fixed | RC4 and RN1 red. LB7 checked by reading, not mutated: the new test asserts both `missing keys ['cut']` for a key and `unknown keys ['cut']` for a labels header. An optional `cut` would raise KeyError at `head["cut"]`, which fails the `FileRefused` match |
| XD6 | fixed | `Outcome.run` is gone; grep finds no reader |
| XD7 | fixed | The dead branch is removed. Dropping `_OVERLAP_ALLOWED` from the refusal is red |
| XD8 | fixed | `build_round1_fold.md` now says 51 |
| X8 | fixed | The half round 1 named, `_b_outcome`'s overflow mapping, is guarded (O5 red). The same mapping in `_a3_outcome`, from before the fold, is untested (XN3) |
| X9 | fixed | `run.main` past provenance is tested; RUN-split is red. SD2 and SC1–SC5 are red. Iterations other than 1 are untested (XN4) |
| X16 | fixed | O6 (`constrained = True`) is red. RU2 was already red in delta 1 |
| X17 | fixed | Dropping `int(top)` from `_reach_cm` is red (cylinders topping out at 301 and 10,000 cm) |

## New findings

No BLOCKER. No SHOULD-FIX.

### NIT

**XN1. `runset.py::_check_what`: the `a3-rerun` arm half is untested.**
- Mutation TD3d (`"a3-rerun": a3_pack`, dropping `arm == A3_RERUN`) stays green across all 63 scorer tests.
- The parametrized test covers a B arm relabelled `a3-rerun` on a real pack (refused by the pack half) and a B arm on `stage1-a3` labelled `b-arms`. It never covers a B arm labelled `a3-rerun` on `stage1-a3`.
- Failure scenario: under the mutation, such a header passes `_check_what`. Re-derivation then dispatches on the arm and looks up pack `stage1-a3` among the B packs. The file fails later, with a different error, or a less clear one, instead of TD3's sentence.
- Fix (unverified): add `("B2", ("a3-rerun", "dev", None), {"pack": {"number": None, "sha256": None, "key": "stage1-a3"}})` to `test_a_runs_kind_matches_its_arm_and_pack`.

**XN2. `labelpage.py::_number`: the fold's `math.isfinite` check is untested.**
- Mutation TB6-finite (dropping it) stays green: 24 passed.
- `strict.read_jsonl` uses plain `json.loads`, which accepts `NaN` and `Infinity`.
- Failure scenario: under the mutation, an items file with `"min": [NaN, 0, 0]` passes `_items` and is built into the page. The item then draws nothing, or something wrong, with no refusal. This is the case TB6 named.
- Fix (unverified): one `_prims_ok`/`_items` case with `float("nan")` and one with `float("inf")` in a vector.

**XN3. `outcomes.py::_a3_outcome`: the overflow-to-`length` mapping (`finish = "length" if last.get("context_overflow") ...`) is untested.**
- Mutation O5b stays green across all 63 scorer tests.
- The line predates this diff, and X8 named only `_b_outcome`, so this is not a fold regression. It is the A3 twin of X8's gap.
- Failure scenario: under the mutation, an A3 rerun attempt that overflowed the context is re-derived by `protocol.classify` with `finish=None`. It becomes a parse failure instead of truncated, which shifts the A3 rerun's class mix, and the drift reading depends on it.
- Fix (unverified): the X8 test's overflow reply, run through `runcell.a3_sampler`.

**XN4. `run.py::_run`: the X9 test drives only iteration 1, so an iteration that never reaches `choose_prompts` goes unnoticed.**
- Mutation RUN-iter (`iteration=1` hard-coded in the `choose_prompts` call) stays green.
- Failure scenario: under the mutation, `b-arms --iteration 3` samples slice 1's prompts while the header's `run.iteration` says 3. `runset._check_prompts` refuses the file only at scoring, after the model time is spent. The refusal is loud, which is why this is a NIT.
- Fix (unverified): drive the test at an iteration other than 1, or two iterations.

**XN5. `tests/_support.py::TEST_IDS` is `prompts.slice_ids(2, INST)`, the same list as the scorer tests' `SLICE`, so no test can tell a test run's expected ids from slice 2's.**
- Mutation AD1-testexp (`expected = prompts.slice_ids(2, inst)` for a test run) stays green across all 63 scorer tests.
- Failure scenario: under that refactor, every real final-test run is refused at scoring, because its ids are the sealed file's and not slice 2's. The tests stay green.
- Fix (unverified): stand-in test ids drawn from dev ids outside slice 2.

**XN6. The account's WD2 row overstates what `scorer._labels` does.**
- The row says the test label set scores "`test` for the final test, none for an A3-alone scoring". In the code, `wanted` is keyed by `ctx.split`, and `runset._context` returns `("test", None)` for a test A3 rerun scored alone. So the `test` label set is accepted for an A3-alone test scoring.
- The C0 that results is a sound number, since every A3 C0 candidate is labelled at weight 1.
- But adding `--decide` passes the `split != "test"` check, then raises an uncaught KeyError at `decision`'s `cells[(model, a)]`, because there are no B-arm cells. The run ends in a traceback, not a `refused:` line.
- Found by reading. I did not run it.
- The crash path predates this diff. The inaccurate claim is new.

## Counts

0 BLOCKER, 0 SHOULD-FIX, 6 NIT (XN1–XN6). Every delta 1 Executor finding (XD1–XD8) and the four round 1 rows still open (X8, X9, X16, X17) are set to fixed from the tree. Package tests: 321 passed. Mutations: 53 run, 46 red, 7 green (2 equivalent, 1 from before the fold, 4 reported as XN1, XN2, XN4 and XN5).
