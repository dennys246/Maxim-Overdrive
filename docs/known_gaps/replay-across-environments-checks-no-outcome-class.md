---
version: 1
id: replay-across-environments-checks-no-outcome-class
slug: replay-across-environments-checks-no-outcome-class
title: A replay on another environment checks no outcome class.
date: '2026-12-08'
kind: trust boundary
gate: 'none: tests/test_replay.py compares no digest where a bit entry differs, and nothing else is compared'
closes_at: 'unscheduled: the outcome-class comparison needs outcome classes per tick, which no step defines yet; the step that first defines one (fire''s binary outcomes, 6.1) is the trigger to ask'
---
**A replay on another environment checks no outcome class.** `boundaries.md` §6.3 says an environment mismatch
"downgrades the replay to an outcome-class check, and says so". Tier-1 replay says so (`Replay.environment` names the
entries that differ, and `exact` is false), but it checks nothing in their place: `replay` compares per-tick digests,
which differ by design across machines, and there is no outcome class to compare. So the committed replay golden (the
newest directory under `tests/fixtures/replay/`, recorded in ubuntu:26.04 on linux/amd64) is compared digest for digest
only where every bit entry matches: on CI's pinned Linux runners whose CPU features equal the recording's. On every
macOS job, every developer's Mac, and a Linux runner with other CPU features, the golden checks only that its world part
matches and that replay doesn't raise (step 6c delta round, Determinism NS2). A law change that moves outcomes on arm64
alone would pass every such run. Measured on `v0/alley.log`: the golden's 14 digests are equal under numpy's X86_V2 and
X86_V3 dispatch, and on ubuntu 24.04 and 26.04; an arm64 recording (macOS) differs from it in tick 3's digest alone, of
14. On `v1/alley.log` (step 5a, re-recorded after the code round's fold), an arm64 recording (macOS, numpy 2.5.5)
again differs in tick 3's digest alone, of 14, and in nothing else but the header's environment; the x86 dispatch and
ubuntu-version comparisons are unmeasured on `v1/`.
