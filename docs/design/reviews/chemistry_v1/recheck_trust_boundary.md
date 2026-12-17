# Recheck, Trust boundary lens: DT1's fix (O190 R7), phase1/chemistry-v1 at 46e5219

Reader: Trust boundary. Scope: `git diff b5b1a64..46e5219` in `src/simcore/core/fuel_closure.py` (`atoms_close`,
`_solve_all`, `_error`, `_solved`) and the tests that guard it in `tests/test_chemistry.py`. Everything ran in my own
export of 46e5219 (`<scratchpad>/recheck/export`, `simcore` confirmed to import from it), plus a copy for mutations and a
fix check (`<scratchpad>/recheck/mut`). Probes are in `<scratchpad>/recheck/probes/`. The worktree was not touched.

## Summary

Statuses: **DT1 fixed, DT3 fixed (with a small residue noted), DP1 fixed as titled.** RT2 shows that names can still
decide admission through ties.

New findings: **0 BLOCKER, 3 SHOULD-FIX, 0 NIT.**

- RT1 SHOULD-FIX. The wave solves a name from the best move available *in that wave*, not the best move it will ever
  have. Adding a trace reaction refuses a chemistry that loads without it.
- RT2 SHOULD-FIX. Ties in the bound are common: every solve of a reactant from given products scores exactly
  `ATOM_TOLERANCE`. A tie still goes to the first move in name order, so whether a file loads still depends on its
  reactions' names. The commit's claim that it no longer does is false in general.
- RT3 SHOULD-FIX. The new open-mode fuzz mixes `junk` and `shift` edits, and `_shift` crashes on a non-numeric yield
  (a `TypeError` in the test helper). The gate's fuzz can go red at random. It failed once in my first three runs, and
  I reproduced it deterministically.

The soundness half of the fix holds. I found no chemistry that loads a solved composition far from 1 or far negative,
no crash in the loader, and no unbounded loop.

## Statuses (reviewer-set, from the tree at 46e5219)

| Id | Status | Basis |
|---|---|---|
| DT1 | **fixed** | DT1's probes, rerun through YAML: `dt_chain.py` is refused `atom_balance` ("'z''s yield 6.1e-07 solves it only to 8.06"). `dt_chain2.py` at 20, 21, 22 and 45 is refused at m19 ("solves it only to 6.29e-06"). Before the fix these built `w {C: 8.37e6}` and `x44 {C: 18.6}`. Random fuzz of `atoms_close` (60,000 graphs of 3 to 14 names, yields log-uniform 1e-7 to 1, compositions and yield sums perturbed within `SUM_TOLERANCE`): 27,400 built and 73,800 solved names. The worst \|Σ−1\| is 3.47e-6 and the worst element is ≥ 0. Analytically the bound is sound: \|Σx_n − 1\| ≤ (\|Σc\| + Σ\|c_m\|δ_m)/\|c_n\|, and `ATOM_TOLERANCE` covers the yields' slip plus the given names' weight ≤ 2. |
| DT3 | **fixed** | A counting plugin over one run of the 300-example fuzz recorded 1,453 `_solved` calls, 487 of them reading a solved name (carried error > 0). 69 `_error` calls had a coefficient below 1e-3. Hypothesis statistics: 6.7% "refused atom_balance (a solve's precision)". Residue (NIT-level, not raised): no *admitted* solve below a coefficient of 1e-2 (8 below 0.1, 1,445 at 0.1 or more), so the negative check at a small admitted yield is held only by the deterministic tests. Mutations: setting the carried error to 0 turns 2 of the 5 new tests red. "First move wins" turns `..._knows_it_best_whatever_the_order[True]` red. |
| DP1 | **fixed** (as titled: the precision floor no longer decides by name) | `test_a_name_is_solved_from_the_move_that_knows_it_best_whatever_the_order` passes in both orders and goes red under the "first wins" mutation. The class DP1 named (admission depending on reaction names) survives at ties: see RT2. |

## New findings

### RT1 SHOULD-FIX. src/simcore/core/fuel_closure.py::_solve_all: a name is solved from the best move of its first wave, never the best overall, so one extra trace reaction refuses a precise chemistry

`_solve_all` solves every candidate whose bound is ≤ 5e-6 in the wave where it first appears, and never revisits it.
A move that only becomes a candidate a wave later, because it reads a name solved in this wave, can know the name far
better. It is ignored, and the coarse bound is carried down the chain. R7 says "each name is solved from the move that
knows it best". That holds within a wave, not overall.

Input (`greedy.py`, through YAML and through `atoms_close`): components g, h, u given `{C:1}`; p, s, t solved;
species v given. `melt_h: h → p`. `a_trace: g → {v: 1−1e-6, s: 1e-6}` (bound 3e-6, precise, wave 1).
`b_main: p → {v: 0.5, s: 0.5}` (bound 1.2e-11, but only in wave 2). `c_down: s → {v: 0.5, t: 0.5}`.

- With `a_trace` the chemistry is **refused**: "reaction c_down: 't''s yield 0.5 solves it only to 6.00001e-06".
- Without `a_trace` it **builds**, with t = {C: 1.0}.

At a trace yield of 1e-5 the chemistry builds, but t comes out as {C: 0.99999999999090} instead of 1.0. The coarse
route is the one used. The refusal is loud and at load, so nothing is corrupted. But adding information (one more
route) refuses a chemistry whose names are all known to 1e-11. The refusal message also blames `c_down`, which is
innocent.

Fix (unverified): solve one name per step, the global minimum bound among all current candidates (Dijkstra-like). Or,
after the waves finish, re-solve each name from its best final move and recompute the bounds to a fixpoint. The bound
is not monotone along a chain, since a reactant solved from small-yield products can have a smaller bound than they
have, so check that the chosen rule converges. Add `greedy.py` as a red-first test.

### RT2 SHOULD-FIX. src/simcore/core/fuel_closure.py::_solve_all: an exact tie in the bound still goes to the first move in name order, and ties are common, so admission still depends on reaction names

`bound < best[...]` keeps the first move on a tie. A tie is not rare. Every solve of a name as a reactant (coefficient
−1) from given products has bound exactly `ATOM_TOLERANCE`, and so does every transition from a given name. Two such
moves give two different compositions, each closing its own move exactly. The one chosen then propagates, and a third
move's `_closes` can pass with one choice and fail with the other.

Input (found by `order_min.py`: random graphs, each checked forward and reversed, then minimised;
`order_file2.py` loads it through YAML). Components n0, n1, n3, n4 have mass fractions, each a perturbation within
`SUM_TOLERANCE` of {C: 0.6, H: 0.4−1e-9, O: 1e-9} (exact values in `order_case.json`). n2 and n5 are solved.
Reactions:

- `n2 → {n5: 0.9953431482727648, n1: 0.004587524968361567, n4: 6.932675887361178e-05}`
- `n3 → {n2: 0.1573974234996505, n0: 0.44526309512529133, n4: 0.39733948137523856}`
- `n5 → {n3: 0.9131323489843548, n4: 0.0003777519908724094, n1: 0.08648989902477291}`
- `n5 → {n4: 1.0}`

Named r00..r03 in that order, the chemistry **builds**. Named in reverse order, it is **refused**: "reaction r04: C
doesn't close, 3.36141e-12 per kg of n2". In the 60,000-graph fuzz, admission differed between two orders in 8
graphs.

Every number is inside the schema's tolerances, so this is a file an author can write. The commit says "Whether a file
loads no longer depends on its reactions' names". That is true only away from ties.

Fix (unverified): make the result independent of the tie. Either break ties by a name-free key and check that the
choice can't matter, or, cleaner, check every candidate move of the tied name against the chosen composition with the
tolerance the bound implies. Add the case above with both name orders.

### RT3 SHOULD-FIX. tests/test_chemistry.py::_shift (via _EDIT): the open-mode fuzz now combines a junk edit with a shift, and the test helper itself raises TypeError

This diff adds `shift` edits to open mode (`_EDIT = _GENERIC_EDIT | ... "shift"`), where `junk` and `drop` edits also
run. If a junk edit first replaces a yield with `None`, a string, a list or a dict, then `_shift` computes
`yields[b] * share` and raises `TypeError`. The same happens when `yields` itself is replaced by a junk dict.
Hypothesis reports this as a failure of "never crashes", but the crash is in the test helper, not the loader.

Seen: one failure (`closed=False`, "TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'") in my first
three random-seed runs of the 300-example fuzz. Seeds 1 to 20 all pass, so the failure is rare per run but not
excluded. The gate seeds Hypothesis at random (no `derandomize` or profile in `conftest.py` or `pyproject.toml`), so
`prepush.sh` and CI can go red at random. That conflicts with "Tests are deterministic". Deterministic reproduction:
`_apply(doc, ('reactions','pyrolysis_like','yields', <second yield>), 'junk', None, 1.0)` and then
`_apply(doc, ('reactions','pyrolysis_like','yields'), 'shift', None, 0.5)` raises `TypeError`.

Fix (verified on that sequence, in `<scratchpad>/recheck/mut`): have `_shift` act only when every value is a plain
number, `all(type(v) in (int, float) for v in yields.values())`. The sequence then runs without a crash. Add the
sequence as an example (`@example`) so it stays covered.

## What I checked

- **DT1's probes rerun** at 46e5219 (above), and chained solves at subnormal and tiny yields through YAML
  (`tiny.py`): yield 5e-324 gives "solves it only to inf", 1e-308 gives 3e296 and 1e-200 gives 3e188, each a coded
  refusal. Two chained solves at 6e-7 are refused at the second solve (bound 8.33), and a single solve at 5.9e-7 is
  refused. No `ValueError`, `ZeroDivisionError` or `OverflowError`: yields are held above 0 by the schema, and an
  infinite bound only fails the ≤ comparison.
- **Soundness under branches and many readers**: the 60,000-graph fuzz (`fuzz.py`, three seeds) covers names read by
  several solves, with no crash. The worst solved-sum deviation is 3.47e-6 and no element is negative. A cycle of solves
  can't occur: a solved name is solved once, and a cycle of moves with no given name leaves two unknowns per move, which
  is refused "are all solved".
- **Termination and time**: each wave either solves at least one new name or returns or raises, so there are at most
  511 waves. Worst case inside the budgets (`waves_time.py`): a 255-melt chain solved one name per wave, while 256
  reactions of 33 names each keep an imprecise candidate re-scored every wave. `atoms_close` takes 1.3 to 3.0 s
  (profile: 1.6 s, 65,792 `_error` calls, at load average about 45). That is quadratic but bounded, and it is paid once
  per chemistry file, not per recipe. Not raised.
- **Real chemistry refused?** The deepest admitted chain of solves at one yield: 1e-3 → 2, 1e-2 → 3, 0.1 → 6, 0.3 → 11,
  0.5 → 19. A third solve at 1e-3 really can amplify 1e-12 of authored slop to 1e-3, so these refusals follow the rule.
  The fixture chemistry and the existing tests load: `test_chemistry.py` and `test_fuel_catalogue.py` pass 199 of 200,
  and the one failure is RT3.
- **Guards proved by mutation** (in `mut`): carried error set to 0 turns 2 of 5 tests red, and first-move-wins turns
  1 red. Both were restored and checked byte-identical.
- **Fuzz reach** via a counting plugin and `--hypothesis-show-statistics` (DT3 row).
