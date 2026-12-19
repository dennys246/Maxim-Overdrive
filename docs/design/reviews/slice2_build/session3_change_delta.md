# Slice 2, session 3's change: delta review

Lenses: Executor, Trust boundary, Wire integrity. One reviewer read the code diff `800555b..5c31453` (`spikes/` only)
on an export of `5c31453` without the sealed set, 2026-12-18. The reviewer's report, condensed; its numbers are as
the reviewer gave them.

**Verdict: no BLOCKER, no SHOULD-FIX, four NITs.** The commit does what it claims on the shipped path.

What the reviewer ran:
- `test_slice2_ai.py`, `test_slice2_ai_server.py` and `test_slice2_metrics.py`: 149 passed, 1 skipped (the slow
  replay, which passed under `MAXIM_OVERDRIVE_ALL_TIERS=1`).
- "No version bump" holds: the committed fixture, rebuilt with `_build_fixture`, was byte-identical. Its only say
  has no fire word, and replay reads the logged `ask`, never `request_from`.
- Six mutations, each red: `fire_meant` ignoring `burning` (3), the first burning fuel (1), `max` for `min` (2), no
  plea (1), a fire word not naming the target (5), `hear` passing `fire=None` (1).
- Callers: `request_from` has one production caller, `hearing.hear`, which `Server._hear`, the fixture builder and
  tests call. Timing: a say is heard between ticks, when `_douse_by` is empty, so `fire_meant` sees the fires the
  AI's perception sees. Trust: only `spray_stall` or `spray_dumpster` can come back, a burning crate gives None, and
  over-reading ("don't spray the fire") is accepted by design under S2-3. Determinism: `math.dist` and `min`, ties to
  iteration order.

| # | Finding | Status |
|---|---|---|
| 1 | `ai.py::request_from`'s docstring counts (5 lines, 3 naming the fire) can't be traced to `playtests.md` (now `session3.md`) | fixed (author's status): the counts are in the record's "change for session 3", which the docstring cites |
| 2 | `data/ai.yaml` `inputs.request` doesn't say the request now carries a world reading | fixed (author's status): it names the oracle; the fixture rebuilt, its header alone changed, and it replays to a match |
| 3 | `hearing.py::fire_meant`'s tie rule is untested | left (author's status): it needs an exact distance tie; the reviewer rated it low value |
| 4 | the end-to-end test stops at `hearing.hear` | no change: the reviewer called it a scope note; the log and replay path is unchanged and covered |

The fixes to 1 and 2 were not read by a reviewer.
