# Mass ledger, delta 1: Determinism and replay

Diff reviewed: `dfc76eea..455f0b3a` (the round 1 fold). Date: 2026-12-19. Lens: Determinism and replay
(`docs/code_review.md`, delta procedure). Reader ran in a private export of `455f0b3a`
(`<scratchpad>/delta1/determinism`), with mutations made in a copy of it (`<scratchpad>/delta1/mut`). Every
mutation was restored and checked restored with `diff -r` against the export. Runs used `PYTHONDONTWRITEBYTECODE=1`
and the mass-ledger worktree's venv, read-only.

## Summary

| Severity | Count |
|---|---|
| BLOCKER | 1 (new, introduced by the fold) |
| SHOULD-FIX | 0 |
| NIT | 1 |

The fold closes D2, D3, N1 and N2, and D1 and D4 are deferred correctly. One new BLOCKER: the fold's new pool
validation refuses negative J. But O251 books heat as ρc·T·V above 0 °C, so any solid below 0 °C books negative J.
In a valid scene with a sub-zero ambient, every tick that destroys a cell now raises, rolls back and can never run.

## Fold status of this lens's round 1 findings (reviewer-set)

| Finding | Status | Read from the tree |
|---|---|---|
| D1 (shared with A-B2, W1): `SCHEME` still `raw-1` with two new members | **deferred** | Reason: O251 (owner, 2026-12-19) rules that the ledger merges after 5b's code and takes the scheme after `raw-2`. Trigger: 5b's code merged into this branch. The fold table and roadmap row 132 ("Open: the digest scheme's number and the re-recorded replay golden ... (O236)", "merges after it (O251)") both state this correctly, and both say no prepush PASS is claimed. At the trigger, the same commit must also change `simulation.py::TickReport`'s docstring and `tick_digest.py`'s module docstring, which still say `sha256/raw-1`, and re-record all three goldens: the tick-digest bytes, the replay golden and `intent_log_header.json`. The fold table says "the goldens", which covers that. |
| D2 (shared with A-S1, W2): §9 lists the members under `raw-2 (5b)` | **fixed** | `sim_core.md` §9 member 4 now reads "after `raw-2` (O251), `debris_pool` ... then `air_fill`", so the list no longer puts them in 5b's `raw-2`. "Per member in order" is restored (W5). Naming the next scheme in §9's heading and recording the break in §12 belong to D1's trigger. |
| D3: `tests/test_determinism.py::digest` can't see the pool | **fixed** | `h.update(repr(g.debris).encode())` is added. I re-proved it: with `+ float(hash("debris") % 7)` planted in `debris.booked`'s air-fill J, `test_runs_in_processes_with_different_hash_seeds_agree` went red at 0.2 and 0.1 m (2 failed, 2 passed, `-k "hash_seeds or bit_identical"`). With the plant removed, 4 passed. `repr` of Python floats is shortest round-trip, so it is deterministic. |
| D4: the replay session destroys nothing | **deferred** | Reason: the golden can only be re-recorded at the new scheme. Trigger: D1's re-record. The fold table names the two things to add then: a destroying strike in the session, and a check that the pool is non-zero. Nothing to verify in the tree until then. |
| N1 (shared with A-N4, W7): `MaterialGrid` defaults the pool to empty | **fixed** | `MaterialGrid.__init__` now takes `debris: Debris` as a required keyword-only argument. Only `MaterialGrid.empty` supplies `nothing_destroyed`, and `checked` refuses a pool that has a different row count from the grid's table. The only `MaterialGrid(` calls in `src/` are `checkpoint.py::Checkpoint.world` (passes `self.debris`) and `empty`. One part of the W7 half of this fix causes the new BLOCKER below. |
| N2: nothing ties the registry's `digested`/`saved` flags to members and the checkpoint | **fixed** (see NIT X1) | `test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints` can fail. Mutations: (M1) `air_fill` member dropped from `StateDigest.rest`: red. (M2) `contact_exchange` unreserved, a new saved and digested non-cell field with no member and no slot: red ("Extra items in the left set: 'contact_exchange'"). It holds one direction only: X1. |

## New findings

### X0. BLOCKER: the fold's `DebrisPool`/`AirFill` validation refuses heat below 0 °C, so a destroying tick in a sub-zero world can never run

`src/simcore/core/debris.py::DebrisPool.__post_init__` and `AirFill.__post_init__`, through `_amount`
(`v >= 0.0`). The fold adds the claim "never negative, as nothing is drawn out". But `booked` computes
`j = bincount(ids, weights=temps) * rho_cp * V`, where `temps` is the temperature field in °C. O251 rules that the
pool books "each material's full ρc·T·V above 0 °C", so a solid below 0 °C books negative J, and so does the air that
fills its cell. The scene format allows that: `scene.py` reads `ambient_c` as `Real(lo=-273.15, lo_open=True, ...)`.

Failure scenario, reproduced (`<scratchpad>/delta1/probes_det/cold.py`): I took `tests/test_determinism.py`'s
`SCENE` with `dataclasses.replace(SCENE, ambient_c=-10.0)`, ran 4 ticks, then the 2e7 J strike on `wall` at tick 5.

- At 20 °C, the strike books 537.6 kg.
- At -10 °C, it raises `ValueError: a debris pool is one finite, non-negative float of kg and of J per material id`
  from inside `MaterialGrid.destroy` in the step's window.

The window rolls back, so the state stays consistent. But the tick cannot be completed, and resubmitting the same
record raises again. A live session in a cold scene stops at its first destruction, and a log recorded through one
can't be replayed past it. A cell cooled below 0 °C in a warm scene would also do it. The same fault would raise in
step 9's checkpoint loader on a legitimately negative pool.

Before the fold, `dfc76eea` booked these values: the diff adds both `__post_init__` methods. The fold also writes the
behaviour into a test. `tests/test_debris.py::test_a_pool_that_cant_be_one_is_refused[negative]` asserts that
`DebrisPool((-1.0,), (0.0,))` is refused. That is right for kg and wrong for J. No current shipped scene is below
0 °C (not exhaustively checked), so the crash is latent, but every input `ambient_c` accepts must be able to run its
own physics. A world-ending raise on valid input is the "never a crash" rule broken.

Proposed fix (*unverified*, a finding, not a design): the non-negative test belongs on kg only. The air fill's J and
each row's J are finite floats of either sign, because the reference is 0 °C. Alternatively, the owner rules a
different reference temperature for the books. That is an O251 amendment and moves every booked value. Also add a
sub-zero destruction case to the tests, so a reintroduced bound goes red.

### X1. NIT: the registry-flags test holds one direction, so a flag can go false while the code still digests and saves the field

`tests/test_tick_digest.py::test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints` checks
two things: every digested registry field is a member, and every saved one has a slot.

- **The reverse direction is unchecked.** I set `air_fill` to `saved=False, digested=False` in `fields.py` (M3) while
  its member and checkpoint slot stay. This test passed. The only red was
  `test_fields.py::test_the_committed_artifact_is_the_registry_byte_for_byte`, which a regenerated
  `docs/generated/fields.md` turns green. So the registry, and its published artifact, can say a field isn't digested
  while every tick digest hashes it. A reader of `fields.md`, such as step 9's save design, would then leave it out.
- **The cell half is assumed, not checked.** `f.name in cells` passes any cell field without looking at the
  checkpoint's `fields` mapping. M4 dropped `integrity` from `checkpoint.take`: this test stayed green. Other tests do
  catch M4 (24 failures in `test_checkpoint.py`/`test_debris.py`, because `MaterialGrid` refuses the missing channel),
  so nothing is unguarded there today.
- **The slot check reads names only.** It confirms that a `Checkpoint` dataclass field named `debris` exists, not
  that it carries the pool. `test_debris.py::test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused`
  covers that.

Failure scenario: a later edit flips `debris_pool`'s flags, or a reserved field's when it is built, and the members
keep the field. The registry and the digest then disagree, and no test of the tie goes red. Proposed fix
(*unverified*): also assert that every member named after a registry field is a digested one (members not in the
registry, such as `sources`, `records` and `pilots`, are exempt).

## Checked and found sound in the fold

- **Required `debris`.** It is keyword-only in both `CellStore.__init__` and `MaterialGrid.__init__`. `checked` runs
  before `CellStore.__init__`, so a wrong-table pool is refused before anything is built. The three test call sites
  that the fold changed pass `g.debris`.
- **Floats exactly.** `_amount`'s `type(v) is float` keeps the digest's encoding stable: a Python `int` would be
  written as u64 by `record_member`. `booked` wraps every sum in `float(...)`, and `fill.kg + float(...)` is a float,
  so no `np.float64` reaches the check (which `type(...) is float` would refuse). Restore paths carry frozen floats.
- **The read gate.** `MaterialGrid.debris` now requires both `debris_pool` and `air_fill`. The gate's checks are
  reads, so they change no state and no digest.
- **`booked`'s order is unchanged.** The fold moves `_rows` and adds `nothing_destroyed`/`checked`. Neither changes
  the arithmetic or its order, so tick digests on non-cold scenes are as at `dfc76eea`, apart from the three known
  golden failures, which are not re-reported here.
- **The rollback test's precondition** (Executor N1) watches `MaterialGrid.destroy` through `monkeypatch`. It wraps,
  so the real destroy still runs, and the patch is undone after the test, so no other test sees it.
