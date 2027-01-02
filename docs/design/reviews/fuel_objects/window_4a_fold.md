# 6.0b PR (4a), the composed window: review rounds and fold statuses

PR (4a) makes the fuel store a `WindowOwner` whose one write path is `FuelStore.drafting`, held by `World.writing`
around the grid's window and by construction around its own (fire_solid §1.1; O290, amended by O301). Round 1 ran five
lenses on the branch's whole diff; three delta rounds followed its code folds. The rounds stopped at delta 3 on the
coordinating session's stop rule (2027-01-02): after it, only a false claim, a broken gate or a shipped defect folds;
further routes around the source scan are recorded and deferred.

Every status below was set by a reviewer reading the tree, not by the author (O25), except where a line says
**author's**. Each round reviewed a fold-only diff built from two exports with `diff -ruN`, never from commits, and
every export excluded `spikes/specgen1b`.

## The reports

| Round | Lenses | Reports |
|---|---|---|
| 1 | Executor, Architecture, Wire integrity, Determinism and replay, Concurrency and lanes | `window_4a_<lens>.md` |
| Delta 1 | the same five | `window_4a_delta1_<lens>.md` |
| Delta 2 | Executor, Architecture, Wire integrity, Concurrency and lanes | `window_4a_delta2_<lens>.md` |
| Delta 3 | Executor, Architecture, Wire integrity (each with a closing "Status check") | `window_4a_delta3_<lens>.md` |

## Counts

| Round | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| 1 | 0 | 6 | 15 |
| Delta 1 | 0 | 2 | 11 |
| Delta 2 | 1 (Executor E4) | 0 | 9 |
| Delta 3 | 1 (Executor E10, the same as Wire W4-1) | 0 | 7 |

Both blockers were the author's: a test that failed the gate's mypy (E4), and citation edits that broke ruff's line
length (E10). Each was found by a reader running the gate's own command, which the author had not rerun after the edit.

## Round 1 (statuses set in delta 1)

| Finding | Status | Note |
|---|---|---|
| Executor E1, E2, E3 | fixed | |
| Architecture A1, A3, A4, A5, A6 | fixed | A3: the store's window is `WindowOwner`'s lifecycle |
| Architecture A2, Concurrency C1 | deferred | Owner ruling O301, option (b); trigger PR (4b), tested on the real path (`docs/plans/checklists.md`, "Mid-tick fuel") |
| Wire W1, W2, W3, W5, W6 | fixed | |
| Wire W4 | fixed | O301 amends O290; O290's file is unchanged (records_layout §4) |
| Determinism D1 | deferred | 4a ships no fuel writer; trigger PR (4b) ("the world window's first writer") |
| Determinism D2 | fixed | |
| Concurrency C2, C3, C4 | fixed | |

## Delta 1 (statuses set in delta 2)

| Finding | Status | Note |
|---|---|---|
| Executor N1 (= Architecture N-A1) | fixed | An AST test holds where the store's state is written |
| Executor N2 | fixed | The one-owner refusal names its store; the world test matches the fuel store's |
| Executor N3, Architecture N-A2 (part 2) | fixed | A module's own `__all__` strings are no reach; `world_of_inputs` is no owner |
| Architecture N-A2 (part 1) | rejected | Set in delta 3: a string equal to an owned name counts as a reach, which is what catches `getattr(x, "drafting")`; a false positive fails loudly and is fixed by a rename or an owner entry |
| Architecture N-A3, N-A4, N-A5 | fixed | |
| Wire N1 (= Determinism DD1), N2, N3 | fixed | The reports are committed under the names O301 cites |
| Concurrency N1 | fixed | |

## Delta 2 (statuses set in delta 3)

| Finding | Status | Note |
|---|---|---|
| Executor E4 (BLOCKER) | fixed | Bare mypy clean on 312 files |
| Executor E5 | fixed | Whole-module scan, `_draft` watched, keywords matched |
| Executor E5, a name computed at run time | rejected | No scan of the source sees it; the test's docstring says so |
| Executor E6, Concurrency N4 | fixed | Only `__all__`'s string constants are exempt; the "in-all" plant is kept |
| Concurrency N5 | fixed | |
| Architecture N2-A1, N2-A2 | fixed | O301 names its round-1 reports exactly and cites the test |
| Wire N4, N5, N6 | fixed | |

## Delta 3 (statuses set in each reader's status check)

| Finding | Status | Note |
|---|---|---|
| Executor E7, Wire W3-1 | fixed (claim); deferred (reflection) | The docstring and O301 no longer claim SLF001 holds reflection off. Reflection from another module is deferred, trigger PR (4b) (`docs/plans/checklists.md`, "The store's state, beyond its source scan") |
| Executor E8 | deferred | Ruff's PLE0604 and B009 refuse it in the gate; same checklist row |
| Executor E9, Architecture N3-A1 | fixed | `FuelStore` is `final`; an aliased subclass fails mypy |
| Architecture N3-A2 | fixed | The allowlist holds (place, field) pairs |
| Wire W3-2 | fixed | Round-1 citations name "4a's round 1" |
| Executor E10 = Wire W4-1 (BLOCKER) | fixed (**author's**) | Raised in the status check, after which the rounds stopped. The six lines are rewrapped; the gate's `ruff check` and `ruff format --check` pass on the final tree, whose output went to the coordinating session with the slot request |

## Mutation proofs the author ran

Each went red and was restored, checked with `cmp`, under `PYTHONDONTWRITEBYTECODE=1`:

- **Round 1 folds:** a draft that takes appends after close; a window that never closes its draft; a commit that always
  bumps the version; an install that does nothing; a public `commit(draft)`; the fuel window inside the grid's.
- **Delta 1 folds:** a public `install(tables)` and a `setattr` in the store; `World.writing` without its fuel window;
  the `__all__` exemption removed.
- **Delta 2 folds:** `__dict__.update(_tables=...)`; a call inside `__all__`; a public `install`;
  `vars(self).update(_version=0)`; a planted `_draft` committed by hand; a module-level `setattr`; a subclass in
  `world.py`.
- **Delta 3 folds:** `_open_window` bumping the version; `_close_window` installing on rollback; an aliased subclass,
  which mypy refuses.

## What stays open, and where

- **Mid-tick fuel reads** (C1, A2; O301) and **the world window's first writer** (D1): PR (4b).
- **The store's state beyond its source scan:** reflection from another module, a string `getattr` inside `__all__`,
  a store method calling its window hooks directly, and a name computed at run time; trigger PR (4b).
