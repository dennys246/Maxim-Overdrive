# 6.0b PR (4a), the composed window: delta 1, Wire integrity

Reader: Wire integrity. I reviewed `FOLD_DIFF.diff` in my own export (`exp_wire/`), working from the post-fold tree.
Nothing under `spikes/specgen1b` was read or searched.

## Status of round 1's findings (read from the tree)

| ID | Status | Evidence in the tree |
|---|---|---|
| W1 | fixed | `test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too` now carries a comment saying the fuel store refuses first. The new `test_the_grid_refuses_a_second_holding_while_one_is_held` holds the grid's refusal of a second `holding` directly, and `test_one_window_at_a_time_and_none_at_rest` already held its `writing`. Both guards are now one function, `WindowOwner._refuse_a_second_owner`. M5 below shows the world test goes red when only the fuel guard is removed. |
| W2 | fixed | `_same_store` compares by `tables is` plus `version`, in both world-window tests. |
| W3 | fixed | The test was replaced by `test_no_public_method_of_the_store_takes_a_draft`, which scans `FuelStore`'s public signatures. M3 turns it red. |
| W4 | fixed | O301 amends O290, and O290's file is not in either diff, so it is unchanged. The `fire_model.md` row and `decisions_index.md` both read "live; amended by O301". The records check with no base (`check_records(..., base=None)`) gives 0 findings: the index matches its regeneration, and the `amends` target, section and budget are valid. See N1 for O301's one dangling citation. |
| W5 | fixed (scan half). The owners half is covered by a behaviour test. | `token_uses` now catches names, attributes, import aliases and exact strings. The `bound`, `getattr` and `alias` plants are red under the old Call-only scan (M4). Round 1 proposed no fix for the two-owner half. If `world.py` stops calling `drafting`, the world-window tests in `test_fuel_objects` go red (round 1's probe 4), so that half is held by behaviour, not by the scan. |
| W6 | fixed | The `fuel.py` module docstring now says "a tick that raises inside its window changes nothing here (a publication that raises after it leaves the tick standing, `Simulation.step`)". That matches `simulation.py:356` ("tick stands"). |

## New findings

### N1 SHOULD-FIX: O301 and the checklist cite review reports that do not exist in the tree

- `docs/design/decisions/fire_model/O301-the-composed-window-closes-o290-s-limit.md` cites
  `reviews/fuel_objects/window_4a_*.md`. No `window_4a*` file exists under `docs/design/reviews/fuel_objects/` (88
  files listed; the last family there is `store_own_*`).
- `docs/plans/checklists.md`, in the entry "PR (4b), the world window's first writer", cites
  `reports/round1_determinism.md`. That path is neither repo-relative nor under `reviews/fuel_objects/`. It looks
  like a scratchpad path. Every `round1_determinism.md` in the tree belongs to another step.
- Failure scenario: if the round's reports are not moved into `docs/design/reviews/fuel_objects/` under names that
  match `window_4a_*.md` before hand-off, both citations point at nothing. The decision record cannot be edited
  afterwards: decisions are immutable and are amended only by a new record. The candidate probe that the checklist
  sends PR (4b) to ("a verified candidate") would also be lost when the scratchpad is wiped.
- Fix (unverified): commit round 1's reports as `docs/design/reviews/fuel_objects/window_4a_<lens>.md` in this branch,
  and point the checklist at `reviews/fuel_objects/window_4a_determinism.md`. The records lint checks that sections
  exist, but it did not catch this citation.

### N2 NIT: `src/simcore/core/fuel.py::FuelStore` docstring claims "on one thread"

The docstring reads "one owner at a time, on one thread, as the grid's". `WindowOwner` holds a plain `_open` bool with
no thread check, and no other docstring in `src/simcore/core/` says "one thread". So this is a precondition, not a
guarantee. Failure scenario: 4b's author, or a later threaded host, reads it as enforced. Two threads can both pass
`_refuse_a_second_owner` before either sets `_open`, and the second `_open_window` replaces `_draft`. Suggested fix
(unverified): "used from one thread (the simulation lane), as the grid's is".

### N3 NIT: `docs/plans/checklists.md`, the PR (4a) entry: "`constructed`'s and `check_documents`' to `Simulation`"

The fold adds `simcore/core/world_of_inputs.py` to the owners of both names in `OWNED_CALLS`, because the
string-constant match now sees that module's own `__all__`. The test's comment says so. The checklist still says
"to `Simulation`". It is true in effect, because `test_each_owned_call_is_made_by_one_of_its_owners` needs a real
`Call`, which only `simulation.py` makes. But it no longer states the scan's rule: `world_of_inputs.py` could now call
`constructed` itself without a finding. Failure scenario: minor. A reader trusts the checklist over the scan.
Suggested fix: add "(and their own module)" to the checklist, or exempt `__all__` entries in `_referenced` instead of
widening the owner set.

### Checked and clean (no finding)

- **Callers on the shipped path.** `FuelDraft.close` is called only by `FuelStore._close_window`, which
  `WindowOwner.writing`'s `finally` runs on every window. That path runs every tick (`World.writing`) and at
  construction (`world_of_inputs.constructed`). `FuelStore._open_draft`, `_open_window`, `_prepare_commit` and
  `_roll_back` are all reached through `drafting` → `self.writing(writer=None)`. `_same_store` and `_referenced`
  are test-only and used.
- **Gate rows.** `lint_gates.check_gates` over src, scripts and tests returns `[]`. The new row
  `fuel.py::FuelDraft.close` is needed: `close` is a new public callable. `FuelStore` now inherits public `writing`,
  `holding` and `is_writing` from `WindowOwner`. The lint does not ask rows for inherited members, which is the
  same as the grid's treatment.
- **The inherited `FuelStore.writing` and `holding`.** These are a second public way into the fuel window.
  `window_openers` (`WINDOW_OWNERS`, which now lists `FuelStore.drafting`) flags any `.writing(` or `.holding(` call
  in src outside the listed owners. Through them no draft is reachable without private access (`_draft`,
  `_open_draft`; SLF001), and an empty window commits nothing (M6's guards). So O301's "the store changes only inside
  `FuelStore.drafting`" holds.
- **O301's claims.** The public `draft` and `commit` are gone. `drafting` is a `WindowOwner` window (one owner,
  commit or roll back). `World.writing` holds it around the grid's window. `test_ownership.py` names it in
  `WINDOW_OWNERS`. The "Mid-tick fuel" entry exists in `checklists.md` and names O301, option (b), and trigger
  PR (4b). The `§1.1` owner section resolves, as the records check confirms.
- **Digest and replay.** `test_tick_digest`, `test_replay`, `test_checkpoint`, `test_golden_fuel`,
  `test_fuel_fixtures` and `test_inputs` are green with no golden changed. M6 shows the golden digests still pin
  "the version moves only when the tables do" through the new `_prepare_commit`.

## What I ran

- Import proof: `simcore.__file__` resolved to `exp_wire/src/simcore/__init__.py`.
- Tests (`PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, `-n 4`): test_fuel_objects,
  test_ownership, test_scene_fuel, test_scene_v1, test_tick_digest, test_replay, test_checkpoint, test_records,
  test_golden_fuel, test_fuel_fixtures and test_inputs. Result: 729 passed, 2 xfailed, 1 failed. The failure is
  `test_records::test_lint_records_runs_alone_on_this_repository`, which runs `git ls-files` and fails because the
  export is not a git checkout. That is a problem with my environment, not with the branch.
- I also ran test_determinism, test_simulation, test_frames, test_laws and test_imagination*: 393 passed, 1 skipped,
  2 xfailed, 1 failed. The failure is `test_imagination_corpus::test_a_verdict_line_is_the_recorded_form`, with
  `ModuleNotFoundError: specgen1b`, because I did not put `spikes/` on the path. The fold does not touch that test.
- `ruff check`, `ruff format --check` and `mypy` on fuel.py, test_fuel_objects.py, test_ownership.py and
  gate_rows_fuel.py: all clean.
- `lint_gates.check_gates`: `[]`. `lint_records.check_records(files, base=None)` over docs/ plus the root `.md` files:
  0 findings. The base-relative check needs git and could not run here. O290's immutability was checked by diff
  instead: neither diff touches O290's file.
- Mutations. Each was restored afterwards, and a diff against the backups was clean.
  - M1: `append` without the `_closed` check. 3 red: the closed-draft test and both cases of the after-window test.
  - M2: `_close_window` without `close()`. 2 red: both after-window cases.
  - M3: a public `adopt_draft(self, draft: FuelDraft)` on `FuelStore`. `test_no_public_method_of_the_store_takes_a_draft` red.
  - M4: `token_uses` back to Call-only. The `bound`, `getattr` and `alias` plants are red.
  - M5: `FuelStore._refuse_a_second_owner` made a no-op, affecting the fuel store only.
    `test_the_store_has_one_window_at_a_time` red, and the world-window test red too. The world test fails through
    the outer commit reading a cleared draft, not through the grid's message, but it does go red.
  - M6: `_prepare_commit` always bumps the version. 7 red: 3 in test_fuel_objects and 4 in test_tick_digest, the
    golden bytes among them.

## Counts

Round 1: W1–W6 all fixed. W5's owners half is held by behaviour tests, as round 1 proposed no fix for it.
New: BLOCKER 0, SHOULD-FIX 1 (N1, dangling review citations in O301 and the checklist), NIT 2 (N2, N3).
