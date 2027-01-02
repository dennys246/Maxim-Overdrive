# Determinism and replay, delta round on cc2f1d54: the raw-4 fold

Reader: Determinism and replay lens (D). Copy: `<scratchpad>/delta_raw4/determinism` (export of cc2f1d54), scratch in
`<scratchpad>/delta_raw4/determinism-scratch`. Interpreter: `<venv>/bin/python`, run from the copy's root with
`PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`. `simcore.__file__` resolves inside the copy. Every run below was
one test file or one probe, run directly and serially. Nothing went through box_quiet.

Unplanted runs on the copy:
- `tests/test_determinism.py -k "hash_seeds and fuel"`: 1 passed.
- `tests/test_replay.py`: 39 passed, the new gap gate among them.
- `tests/test_tick_digest.py`: 22 passed.

All plants are restored. Each planted file was compared with `cmp` against its pre-plant copy in the scratch
directory, and `grep -rn "# PLANT" src` finds nothing.

## Statuses

- **Dr1: fixed.** `tests/test_determinism.py::fuel_digest`'s docstring now names a plant that moves only the fuel
  store: `fuel_rows.component_order` returns `tuple(set(chemistry.components))`. I re-ran it through pytest:
  - Planted, with member 10: `test_runs_in_processes_with_different_hash_seeds_agree[fuel-0.2]` failed 3 of 3
    (parent seeds 11, 22, 33; `AssertionError: PYTHONHASHSEED=0`). Direct runs over seeds 0, 1, 3, 4 and 7 gave
    3 distinct strings. The test's child seeds 0, 3 and 4 already disagree with each other, so the test is red
    whatever the parent's seed.
  - Planted, with member 10 dropped (`StateDigest._fuel` returns 0): passed 3 of 3, and seeds 0, 1, 3, 4 and 7 gave
    one string.
  - Member 10 dropped, unplanted: passed.

  The fold message corrects 0820a521's citation of Do1's plant.
- **Dr2 = Er2: fixed.** The new test is
  `test_ticks_that_leave_the_store_rehash_none_of_member_10_and_a_restore_steps_on_bit_for_bit`. It steps a fuelled
  world 3 ticks, then restores it with its documents and steps both runs 7 more ticks, so the ticks include quiet
  ones and a physics tick. It asserts equal `(digest, digest_bytes_hashed)` pairs and 0 member-10 bytes on all 14
  steps. It can fail. I planted two moving keys in `StateDigest._fuel`:
  - Key `object()`: red, `[83868, 83868, ...] != [0, 0, ...]`. This is the author's 83,868 bytes.
  - Key `(fuel.version, id(fuel))`, the round-1 report's "snapshot identity" scenario: red,
    `[83868, 0, 83868, 0, ...]`.

  The test that only calls `rest` is renamed.
- **Dr3: deferred (accepted).** The reason is unchanged: limits and components stay outside member 10, as
  `ActionLimits` do. The trigger is PR (4)'s run-time inserts or step 9's loader, and `raw4_fold.md` records it. It is
  not carried into `docs/plans/checklists.md`, where the PR (4) and loader sessions read their items. See Dx2.
- **Er1: fixed (my reading; Executor's own delta sets its status).** The fold message now gives the scope of the
  count: "17 red" was over the touched modules only, not the suite. The finding's fix asked for the module names or
  the full count, and the message gives neither. "The touched modules" can only be recovered from 0820a521's file
  list. That is imprecise but no longer misleading, so I count it as fixed.

## The ran bit, checked

- **Live and replay agree on every tick.** `runs` (`Simulation.step`) is computed only from things a replay
  reproduces: the batch, `tick % physics_every`, the law tuple's per-tick laws (`_ticking`), the body store's rows
  (`_store_due`) and `BodyState.busy` against the topology version. `bar_4` passes from construction and from a
  checkpoint (in the 39), so a restored run makes the same run decisions on the scripted session. That session has 5
  quiet ticks.

  Plant: the trailer held constant at `(1,)`. Only the new gap gate went red (1 failed, 38 passed). On this Mac the
  committed golden compares no digest (its bits differ from the recording environment), so the gap gate is the only
  check here that sees the bit. On CI's Linux image the golden would see it too. That fits the known
  cross-environment gap and is not a new defect.
- **Rolled-back tick.** After a rollback, `step` calls `StateDigest.rest`, which leaves `records` alone. That member
  still holds key T−1, so the retry's `update(tick=T)` rehashes it with its own `ran`, exactly as an uninterrupted
  run does. No path can leave `records` at key T and then retry T: the clock advances before `_tick_digest`.

  Probe (`determinism-scratch/probe_rollback.py`): `test_simulation`'s heat-raises-once strike at tick 5, a retry,
  then 6 more ticks (quiet ticks and the physics tick 10), against a clean run. All 7 TickReport digests and all 7
  `digest_bytes_hashed` were equal (32993 / 3306 ×4 / 21306 / 3306). The existing
  `test_a_rolled_back_tick_leaves_no_cache_a_later_state_reuses` compares `work` and the cell digest, but not
  `TickReport.digest`. The probe covers that, and it is not a finding.
- **The seed at construction and restore is never combined.** `tick_digest` is called only from
  `Simulation._tick_digest`, after `update` has refreshed `records` at the tick's own key. `checkpoint` hashes a
  fresh `rest()`, which has no `records`. `_state_members` filters `PER_TICK = ("records",)` for both the checkpoint
  comparison and `_adopt`'s restore comparison. The seed's only effect is to fix member order: `records` is inserted
  after members 1–4 and before the bodies and fuel.

  Plant: the seed changed to `records=((7,),), ran=False`. `test_replay.py` (39), `test_tick_digest.py` (22) and the
  hash-seed fuel case stayed green, so the seed's value reaches no digest.
- **The 8 bytes are counted consistently.** The trailer `(int(ran),)` is an exact `int`, so `_value` encodes it as
  one `<Q`, 8 bytes, and `record_member`'s `nbytes` is `len(data)`, trailer included. `records`' key is the tick, so
  it is rehashed on every tick, ran or quiet, live, replayed or restored. `update`'s return goes into
  `work.digest_bytes_hashed`, and the seed's and `rest`'s returns are dropped. Only `test_tick_digest.py` pins
  absolute byte counts (`RAN_BYTES = 8` on the quiet tick 1 and the physics tick 5), and both pass. Every other test
  compares work relatively.
- **Bytes moved without a version change.** raw-4's bytes changed under the same scheme name. A raw-4 log recorded
  between 0820a521 and 7700091a would be accepted and would differ at its first quiet tick instead of being refused.
  The fold says no such log is kept and none reached main. I checked that `alley-raw3.log` remains and that
  `alley.log`'s header is unchanged. I accept this on the stated grounds, branch-only bytes.

## New findings

### Dx1 NIT: the fold message puts its corrections of 0820a521 in the middle, not first

Location: `R/fold_msg.txt` (cc2f1d54's message).

CLAUDE.md's first principle says: "A correction of your own earlier claim goes first in a message, not last." Two
paragraphs of the message correct 0820a521's claims. Dr1 corrects the cited hash-seed proof, which never isolated
member 10. Er1 corrects the "17 red" count. Both come after Ar1, Ar2, Ar3 and Wr1.

Failure scenario: a reader of the log who reads 0820a521, then the head of cc2f1d54, believes the Do1 plant proves
member 10's hash-seed coverage, because the retraction sits fifth in a long body.

Proposed fix (unverified): the signed commit stays as it is. Lead the PR body, or the next fold's message, with the
two corrections.

### Dx2 NIT: the raw-4 round's deferrals are only in the fold note, not in the checklist the PR (4) and loader sessions read

Locations: `docs/plans/checklists.md` (the "PR (4), the composed window" and "A loader of stored fuel tables" items)
and `docs/design/reviews/fuel_objects/raw4_fold.md` ("Deferred").

The previous round's deferrals (`store_*`) were carried into `checklists.md` under PR (2)'s remaining items. This
round's are not:
- Dr3: limits and components outside member 10.
- Tr3: the forged `_built` index.
- Ar4: moving the type checks to `Checkpoint.check`.
- Ar5: the scan on `constructed` and `check_documents`.
- Tr6: a world without the ambient cap holding fuel.

Their triggers are PR (4) and step 9's loader. A search of `docs/plans` and `docs/roadmap.md` finds no raw-4
reference.

Failure scenario: PR (4)'s session works from `checklists.md`'s PR (4) item. It adds `imagine` inserts into a store
restored without documents and never sees Dr3 or Tr6. A restored run with swapped component names then misreads a
density column, and the digests agree until that tick.

Proposed fix (unverified): one line each under the two checklist items, citing `raw4_fold.md`'s Deferred list.

0 BLOCKER, 0 SHOULD-FIX, 2 NIT
