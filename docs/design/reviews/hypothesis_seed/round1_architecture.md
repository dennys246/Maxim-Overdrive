# Round 1: Architecture

Reader: Architecture lens (`docs/code_review.md`, "The always-on lenses"). Diff: `origin/main...dbf966f` (966b69d,
dbf966f). Read against CLAUDE.md, the charter, O193, the stop rule and author flags, and Hypothesis 6.170.15's
`providers.py` and `constants_ast.py` in the worktree's venv.

## Verdict

No BLOCKER. Two SHOULD-FIX, four NIT. Within what upstream allows, the design fixes the root cause: the dependence
on imports sits in one module-level function, and the diff empties it at its source instead of re-seeding or
special-casing each test. It lives at the right layer. The weak spots are in the bookkeeping. The private patch and
the lost exploration have no tracked way out, and the docs name fewer private dependencies than the code has.

## What I checked

- **Does the patch take effect?** `HypothesisProvider._local_constants` (a `cached_property`) calls
  `_get_local_constants()` by global-name lookup in `providers`, so `setattr(providers, ...)` reaches every provider
  built after `load()`. `CONSTANTS_CACHE` starts empty, and nothing draws before the root conftest runs. In this
  release no other site reads the `_local_constants` global.
- **Does it fail loudly on an upgrade?** It fails in three ways. (1) `load()` raises if the name goes away. (2) If a
  release keeps the name but mines the pool along another path, `load()` stays silent, but
  `test_a_tests_examples_do_not_depend_on_which_local_modules_are_imported` catches it. That test imports a module of
  200 string literals from `tmp_path`. Its path has no `test`/`tests` part and no `test_` stem, so
  `is_local_module_file` treats it as local. (3) The private attributes in `unfixed`, and the `Constants` import, fail
  with AttributeError or ImportError. *Verified*: in my export I replaced the `setattr` in `load()` with `pass` and ran
  `tests/test_hypothesis_profile.py` with `PYTHONDONTWRITEBYTECODE=1`. Two tests went red, the profile test and the
  import test; restored, all 12 passed. This matches the commit's "pool left full" claim.
- **Is it a band-aid?** Read against CLAUDE.md's definition, it doesn't hide a symptom. A test's examples really did
  depend on unrelated imports, and the cause is removed where it lives, once, not at each call site. Hypothesis has
  no public setting for this. The other option, a frozen pool, is rejected in O193 for a sound reason: examples would
  move whenever any literal in `src/` changed. Replacing a private function is the root fix at our layer. The owner
  ruled on it (O193), and the stop rule says so. It isn't a scheduled band-aid, so having no `TEMPORARY` marker is
  correct. Its removal still needs a trigger (S1).
- **Layer and owner.** The test paths span `tests/` and `spikes/*/tests`, so a root `conftest.py` is the narrowest
  file pytest loads before both. The profile module sits in `tests/`, where `src` can't import it (import-linter
  forbids `tests`), and it isn't gate tooling, so `scripts/` would be wrong. The source scan lives in a test module,
  as `tests/test_determinism.py`'s scans do. The root conftest is two statements and holds no logic.
- **Standing rules.** The root conftest joins `RUFF_PATHS`, mypy's `files` and `prepush.sh`'s ruff steps in the same
  commit, and `test_tooling_config.py` holds all three. ruff passes on every changed Python file in my export. Each
  new function is short and does one job. `_hypothesis_profile.py` holds three things, the profile, the pool patch
  and the refusal, but all serve one rule and change for one reason. The O193 body is about 370 words, under the
  400-word decision budget (records_layout §6, checked by `lint_records.py`). The README is 343 words and the upstream
  draft 367. CLAUDE.md's "Tests are deterministic and fast" now cites both new guards by `file::test`.
- **Docs honesty.** The commit's numbers match O193: 1 of 5 matched, so 4 of 5 differed, and 5 of 5 matched with the
  pool empty. "The values Hypothesis's own ci profile already set" is accurate: derandomize, no database, no deadline,
  `too_slow` suppressed. "derandomize implies no example database" holds: `_settings.py` refuses a database passed
  alongside derandomize=True, so a test can't bring back a database behind the profile.
- **Does a CLI flag bypass the profile?** `--hypothesis-seed` loses to `derandomize`
  (`core.get_random_for_wrapped_test` checks `@seed`, then derandomize, then the global seed). `--hypothesis-profile`
  is applied in the plugin's `pytest_configure`, after the conftest loads. A profile with derandomize off is then
  refused by the hook, and any other profile fails the profile-name assertion. No workflow passes a Hypothesis flag
  (grep of `.github/workflows`).
- **Reach compensation.** The `@example` cases and the enumerated non-mapping section test replace luck with named
  cases. That is the right way to win back reach, not a widened tolerance.

## Findings

### S1 (SHOULD-FIX): the two "Not done" items of O193 have no tracked home and no trigger

`docs/design/decisions/boundaries/O193-every-hypothesis-test-draws-fixed-examples.md::5. Not done` and
`docs/design/reviews/hypothesis_seed/upstream_hypothesis_local_constants.md`.

O193 trades search power for reproducibility. Every property test now draws one fixed set of examples, forever,
until its source changes. The only plan to win back exploration is a scheduled unfixed run "proposed for the owner to
rule on". The private patch is permanent unless Hypothesis grows a public switch, and the ask for one is a draft in a
review folder. Neither is a backlog row, a roadmap item or a Known gap, and neither has a trigger. Review folders are
audit trails nobody rereads.

Failure scenario: months from now a Hypothesis release ships a public setting for the pool. Nothing in the repo
points anyone at it, so the private `setattr` stays until a later release breaks it on the drift job, under time
pressure. Or: a defect that a random draw would find, of the kind the local-constants pool used to find by luck, is
never found by the gate, because nobody owns the exploration job the decision itself names as missing.

CLAUDE.md asks that a deferred item be named with a trigger ("a finding with no code to mark is deferred as a backlog
row or a known gap"). The fix is a home with a trigger for each: (a) the unfixed exploration run, as a backlog row
or a Known gap with this branch's measured reach loss (four branches over 15 files at five seeds); (b) retiring
`_hypothesis_profile.load`'s private replacement, with "Hypothesis ships a public pool setting, or the issue is
answered" as its trigger, cited from the profile module's docstring. *Unverified* (a proposal; the owner may prefer
a roadmap item).

### S2 (SHOULD-FIX): the private-API surface is understated

`docs/design/reviews/hypothesis_seed/README.md::What the author flags`, the O193 record, and
`tests/_hypothesis_profile.py::unfixed`.

The author flags one private dependency, `providers._get_local_constants`. The module has two more:
`hypothesis.internal.constants_ast.Constants`, imported in both the profile module and the test, and the wrapper
attributes `_hypothesis_internal_use_seed` and `_hypothesis_internal_use_settings`, read in `unfixed` (hidden from
SLF001 behind an `Any` cast). All three fail loudly, as ImportError or AttributeError at conftest import or at
collection, so nothing goes quietly wrong.

Failure scenario: the session that upgrades Hypothesis, or answers the drift job, reads O193 and looks for one moved
function. It then meets an AttributeError in the collection hook that no document predicted, with no line saying the
hook also leans on private attributes, and no line saying that `is_hypothesis_test` plus `settings` introspection is
the public path where one exists. Fix: list all three in the module docstring and in the README's author flags. If
there's a public way to read a wrapped test's settings, use it; I didn't find one in 6.170.15. *Unverified.*

### N1 (NIT): the scan exempts its own file wholesale

`tests/test_hypothesis_profile.py::_test_files` drops the profile module and the test module itself. The test module
must hold `@settings(derandomize=False)` and `@seed(1)` fixtures, so the exemption is deliberate. But a real
violation added there later, in a nested `@given` the hook can't see, would go unflagged. It's low risk; the fixtures
could move to a fixture module that is exempt on its own. Trigger: the next edit of this file.

### N2 (NIT): the profile depends on conftest discovery

`conftest.py::_hypothesis_profile.load`. A run with `--noconftest`, or a `--confcutdir` below the root, loads
neither the profile nor the hook. Tests then draw unfixed examples and nothing refuses them, unless
`test_hypothesis_profile.py` happens to be selected. `addopts = ["-p", "tests._hypothesis_profile"]`, with the hook
defined in that module, would load it on every invocation that reads `pyproject.toml`, and the root conftest would
go away. *Unverified* (plugin import order against `pythonpath` would need checking). Nobody runs those flags today.
Trigger: anyone adding a conftest-skipping invocation to a script or workflow.

### N3 (NIT): CLAUDE.md's Layout doesn't list the root `conftest.py` or `tests/_hypothesis_profile.py`

The Testing rule names the root conftest, but the Layout section, which lists the repo's structural files, doesn't
mention either file. A reader looking for where test-wide settings live won't find it there. Trigger: this branch's
fold, or the next Layout edit.

### N4 (NIT): the upstream draft is filed under `docs/design/reviews/`

`docs/design/reviews/hypothesis_seed/upstream_hypothesis_local_constants.md`. Review folders hold lens reports. The
repo's convention for outward drafts is a dedicated folder (`docs/maxim_upstream/` for Maxim). A draft for a
third-party project has no folder yet, and filing it as review evidence makes it easy to lose, which ties into S1.
Trigger: the owner's decision to post it.
