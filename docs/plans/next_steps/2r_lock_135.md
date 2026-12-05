# Move the lock to pymaxim 1.3.5 and retire O75's gates (`phase1/lock-135`)

Maxim released 1.3.5 on 2026-12-05 (PyPI, 04:45 UTC), and its merge freeze has lifted. This is O78's second move:
the lock goes from 1.3.4 to 1.3.5, and O75's three strict red gates come out. The owner asked for this brief
(2026-12-05). It replaces the "Trigger for the repeat" and "For the 1.3.5 repeat" paragraphs of
[`2_drift_and_lock.md`](2_drift_and_lock.md), which stay as they were. Follow [`rules.md`](rules.md).

**Measured before this brief** (2026-12-05, a peer session, on main `cf1bf2e`'s tree, whose `src/`, `tests/`,
`scripts/`, `constraints/` and `pyproject.toml` match `ff025a9`'s; the py3.12 lock with only pymaxim swapped to
1.3.5). Rerun each of these yourself before you rely on it:
- OD-I3's and OD-I6's gates go `XPASS(strict)`. OD-I6 was read from the installed package's dist-info.
- OD-I1's gate, and its stand-in `test_the_zero_time_gate_passes_once_zero_is_honoured`, both fail with a
  `DeprecationWarning` from `cost_tracker._ignore_caller_clock`. Under `filterwarnings = ["error"]` that is a
  failure, not an XPASS.
- The five OD-I1 sites: `attention/salience_map.py:227` and `salience/salience_network.py:222` use `is not None`, so a
  world time of 0.0 is honoured. `CostTracker.record`, `get_totals` and `get_per_provider_totals` no longer take a
  caller time at all: they warn and use the wall clock (D-WC5, Maxim #1769). Overdrive's `src/` calls no
  `CostTracker`.
- pymaxim's declared dependencies, 1.3.4 against 1.3.5: `rich` goes from `<14.0` to `<16.0`, and
  `opentelemetry-api` joins only the `comms`, `console` and `llm-server` extras, none of which Overdrive installs.
  numpy and scipy are unchanged.
- Every test that imports `maxim` passed on 1.3.5, the SEM bridge and `test_sem_compat.py` included, except four
  `git ls-files` tests that can't run outside a checkout.

## Your job, in order

1. **Move the lock.** Set `pymaxim==1.3.5` in `constraints/py3.12.txt` and `py3.14.txt` by compiling into the existing
   files with `--upgrade-package pymaxim`. Restore the header lines `--no-header` drops. List every pin that moved.
   If numpy, scipy or anything else `src/` imports moves, stop and ask the owner: the replay goldens are recorded on
   that stack. Reinstall your venv from the new lock. If a replay golden or digest moves, stop and report it:
   `simcore.core` imports no `maxim`.
2. **Retire the gates.** Delete `tests/test_maxim_fixes_pending.py`: the three gates and their three stand-ins. Before
   OD-I1's goes, ask the owner for a ruling: the gate's bar (a world time of 0.0 reaches `get_totals` as 0.0) is moot,
   because `CostTracker` now ignores caller time by design, not because the defect was fixed there. Record that
   ruling as O141.
3. **Close the rows.** In `docs/roadmap.md`, close OD-I3 and OD-I6 the way OD-I5's row was closed (a **Done:** naming
   the release and your PR). Close OD-I1 with the
   five sites as you read them in the release and O141, not as "fixed". Add your step's row to the next-steps table.
4. **Raise import-linter** if the owner agrees when you ask at the start. `pyproject.toml` says to raise
   `import-linter==2.6` and `grimp==3.13` once pymaxim lifts its `rich` cap, and 1.3.5 does. Do it in its own
   commit, with the newest pair that resolves, which moves `rich` in the lock too. If `lint-imports` reports anything
   different from before, other than its version line, stop and ask: a release can change how a contract is read.
   If the owner says no, leave the pins and the comment as they are and record that in your PR body.
5. **Stage 1b.** Moving `constraints/` makes stage 1b's scorer refuse runs made on the old lock
   (`spikes/specgen1b/provenance.py`). Before your first push, tell the stage 1b session and the owner.

**Not yours:** the upstream lane's reconciliation at 1.3.5 (O77, brief 3) and any other Phase 3 row. If you find
something Maxim should change, it becomes a Phase 3 item for the lane, not work here.

## Files you may touch

`constraints/py3.12.txt`, `constraints/py3.14.txt`, `tests/test_maxim_fixes_pending.py` (delete), `pyproject.toml`
(the import-linter and grimp pins and their comment, only under part 4), `docs/roadmap.md` (the OD-I1, OD-I3 and
OD-I6 rows and your step's row), `docs/design/reviews/lock_135/`, and the records your ids are for.

## Review

Executor, Architecture, Wire integrity, plus Determinism and replay (the lock moves the stack the goldens are recorded
on). One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

O141 (OD-I1's ruling) and O142, lesson number 61 (what a fix that arrives as a deprecation does to a strict gate, if
the work bears it out), and B66 and B67. Release any you don't use in your PR body.

## Exit test

```bash
set -e
grep -qx 'pymaxim==1.3.5' constraints/py3.12.txt && grep -qx 'pymaxim==1.3.5' constraints/py3.14.txt
.venv/bin/python scripts/check_lock.py
test ! -e tests/test_maxim_fixes_pending.py
! grep -rq 'test_maxim_fixes_pending' tests scripts src pyproject.toml || exit 1
test -f docs/design/decisions/boundaries/O141-*.md
for id in OD-I1 OD-I3 OD-I6; do   # closed the way OD-I5's row was: a **Done:** naming the release
  grep -E "^\| $id \|" docs/roadmap.md | grep -E '\*\*Done:\*\*' | grep -q '1\.3\.5' || { echo "$id not closed at 1.3.5"; exit 1; }
done
grep -E "^\| OD-I1 \|" docs/roadmap.md | grep -q 'O141' || { echo "OD-I1 doesn't cite O141"; exit 1; }
.venv/bin/pytest -q tests/test_sem_compat.py tests/test_sem_bridge.py tests/test_determinism.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read. After the owner's go-ahead for the push, also dispatch the drift
job on your branch (`gh workflow run drift.yml --ref phase1/lock-135`) and read it: with the lock at the newest
release, it must be green. A red drift run files public issues, so list any it opens for the owner.
