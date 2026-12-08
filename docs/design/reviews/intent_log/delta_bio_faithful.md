# Delta round, Bio-faithful integration

Reviewer: Bio-faithful integration lens, read-only. Diff: `git diff bfe5365..3299cc1` on `phase1/intent-log`. I
read O152, lesson 54, the "Round 1's fold" claims, `boundaries.md` §6.2–§6.3, `sem_stimuli.md` §5 and the checklist.
I ran import-linter 2.17 (the worktree's venv) against a `git archive 3299cc1` copy in the scratchpad, clean and with
plants, and ran a scratch replay probe from the worktree with `PYTHONDONTWRITEBYTECODE=1`. Nothing in the worktree
was written; `git status` stayed clean.

## Summary

No BLOCKER. One SHOULD-FIX: the new `host-reaches-no-maxim` contract leaves out `simcore.host.environment`, the module
every replay calls for its environment. A membrane import planted there passes all twelve contracts. Two NITs. Of
round 1's findings, BF1, BF2, BF5 and BF6 are fixed. BF3 and BF4 are deferred, and I change BF3's trigger.

## Round-1 statuses

- **BF1: fixed.** `sem` has left `WORLD_KEYS`, and replay reports the slots (`Replay.sem`) without refusing.
  `exact` ignores them. I reran the round-1 scenario: I took a recorded log (`tests._log.recorded`), filled
  `sem.rows` with `digest(["skin_temperature"])`, re-canonicalized the header and replayed it. Result:
  `sem=('rows',)`, `first_difference=None`, `exact=True`, no refusal. Filling `receipt_version` too gave
  `('receipt_version', 'rows')`. `tests/test_replay.py` (the `stimulus_schema_version` case at line 156) holds this.
  One half is not addressed: the reserved `rows` and `lanes` are still single digests, which can't carry §5's
  lane-by-lane comparison. It is now a 5a question, and the checklist doesn't carry it (NIT D3).
- **BF2: fixed for the three modules it names, with a gap (D1).** `pyproject.toml::host-reaches-no-maxim` forbids
  `maxim` and `simcore.adapters.sem` from `intent_log`, `recorder` and `replay`, with indirect imports checked.
  `tests/test_tooling_config.py::test_replay_and_its_log_reach_no_agent_indirectly_included` pins its sources,
  targets and `allow_indirect_imports`. The clean copy shows 12 kept. Planted plus linted:
  - `import simcore.adapters.sem.bridge` in `protocol/strict_json.py` breaks the contract, and the realtime
    contract breaks too. `maxim-through-adapters` stays KEPT. This matches the commit message and lesson 54.
  - `import maxim` in `core/inputs.py` breaks it, together with the sealed-core and membrane contracts.
  - `import simcore.adapters.sem.bridge` in `adapters/loaders.py` breaks it alone.

  The optional fresh-interpreter check was not built. That is acceptable now that the static contract leads.
- **BF3: deferred, and I replace the trigger.** The fold narrowed the default: when only `issued_tick` is given,
  `observed_tick` is now `issued − 1`. A record built with neither still records `apply − 1` as if measured. The
  author proposed the SEM 5a half as the trigger. Step 7 comes first: its new checklist item makes the host step only
  through `Recorder`, with live player intents whose client sees frame N and acts later. Trigger: **step 7's host
  recorder, or the SEM 5a half's port, whichever records live intents first.** At that point the path must pass both
  ticks.
- **BF4: deferred, trigger the SEM 5a half (confirmed).** `SEM_SLOTS.receipt_version` still doesn't say which
  receipt version it holds. The deferral lives only in the review README; see D3.
- **BF5: fixed.** Checklist "Step 5a" now reads "the header slots 6c reserved (`intent_log.SEM_SLOTS`, null in v0 and
  reported apart from the world part; 5a fills them …)".
- **BF6: fixed.** Lesson 54 is used. I checked its claims against what ran:
  - The bound-reference evidence (`SensorReading.__module__` still `maxim.embodiment.sem` after the block) is my
    round-1 measurement, cited correctly.
  - The plant claim (`strict_json`, red through the chain, `maxim-through-adapters` green) reproduces exactly; see
    BF2.
  - The consequence ("state the separation as a forbidden import contract on that path's modules") is right. The
    fold doesn't fully apply it to its own path (D1).

## New findings

### D1 (SHOULD-FIX). `host-reaches-no-maxim` leaves out `simcore.host.environment`, which every replay calls

**Where:** `pyproject.toml::[[tool.importlinter.contracts]] id = "host-reaches-no-maxim"` (`source_modules`), and
`tests/test_tooling_config.py::test_replay_and_its_log_reach_no_agent_indirectly_included`, which pins the same
three sources.

**Defect:** `replay(log, simulation, *, environment=...)` is driven with `simcore.host.environment.capture()`.
`tests/test_replay.py`'s golden test calls `capture()` both to record and to replay, and so would any real replay
tool. `replay`, `intent_log` and `recorder` don't import `environment`, so the contract never reaches it. The
contract covers some modules only by accident: `loaders` is covered because `recorder` imports `MAX_LOG_BYTES`, and
`inputs` because `simulation` imports `build`. A refactor that drops either import silently drops that module from
the fence.

**Failure scenario, verified:** I planted `import simcore.adapters.sem.bridge` in `src/simcore/host/environment.py`
and ran `lint-imports --no-cache`. Result: `Contracts: 12 kept, 0 broken`. The layer contract allows host to import
adapters, and `maxim-through-adapters` fences only direct `maxim` importers. A plausible real version: tier 2 wants
the pymaxim version recorded as an environment entry, and someone reads it through the bridge. Every replay then
loads the membrane, and with Maxim absent the bridge falls back to `_compat`. Bar 4's runtime block stays green,
because the bridge was imported at collection. This is exactly the route lesson 54 says the import graph closes.

**Fix (verified):** add `"simcore.host.environment"` to `source_modules` and to the test's pinned list. On the
scratch copy, with that source added, the planted copy went `11 kept, 1 broken` (this contract) and the clean copy
stayed `12 kept`. Listing `simcore.adapters.loaders` and `simcore.core.inputs` explicitly would end the accidental
coverage (unverified, but the loaders plant above shows the contract reads them today).

### D2 (NIT). `Replay.sem` compares the log with a constant, not with the replaying world

**Where:** `src/simcore/host/replay.py::replay` (`_differ(log.header.sem, EMPTY_SEM)`), and the `Replay`
docstring ("``environment`` and ``sem`` name the entries that differ from the recording's").

**Defect:** the replay side is always `EMPTY_SEM`, so `sem` really means "slots the log fills", not "slots that
differ". That is correct in v0, where nothing fills them. It is a hard-coded v0 assumption with no marker and no note
in the 5a item.

**Failure scenario:** 5a's recorder fills the slots, and a replay of an unchanged log on an unchanged build reports
every filled slot as differing. A report that always fires is soon ignored, and that includes the case §5 says must
refuse (a bound lane changed).

**Trigger:** the SEM 5a half, which must take the replaying side's slots from the world, as `world_of` does for the
world part.

### D3 (NIT). Checklist "Step 5a" says only that 5a "fills" the slots

**Where:** `docs/plans/checklists.md`, the "SEM stimulus contract's 5a half" item.

**Defect:** filling the slots as typed doesn't give §5's replay rule. §5 compares row lanes by key, refuses when a
changed lane is one an NPC bound, and reports skipped lanes. `rows` and `lanes` are each one opaque `Digest`, so a
replay can't tell which lane changed or whether it was bound. Two more things are missing:
- O152's "reported, never refused" sits next to §5's bound-lane refusal, and the item doesn't say which governs once
  slots are filled.
- BF3 and BF4 are deferred to this step, and the item doesn't mention them. Their only record is the review README,
  which is the failure mode BF5 named.

**Failure scenario:** the 5a session fills `rows` and `lanes` with digests as reserved. No bound-lane change is ever
refused, and retyping the slots later is a header version bump that refuses every v0 log, the cost O123's
reservation was meant to avoid.

**Fix (unverified):** the item names the per-lane typing question (a v1 header, or §5's lane keys carried elsewhere),
the D2 replay side, BF3 and BF4.

## Pushback and Phase 3

Nothing in the fold touches a Maxim decision. `invocation` is unchanged (null, `not_a_pid`; G17 as in round 1), and
no new import of Maxim or the membrane enters the host. No Phase 3 item is due.
