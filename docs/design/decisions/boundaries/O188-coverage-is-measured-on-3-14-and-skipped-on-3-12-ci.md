---
version: 1
id: O188
slug: coverage-is-measured-on-3-14-and-skipped-on-3-12-ci
title: 'CI measures coverage on Python 3.14 and skips it on 3.12; ubuntu 3.12 is advisory; the mini''s gate runs on 3.14 (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
---
**CI measures coverage on Python 3.14 and skips it on 3.12; ubuntu 3.12 is advisory; the mini's gate runs on 3.14
(owner, 2026-12-17).** Source: the owner chose four options the velocity-cuts session put to them for the 3.12 gap #153
left, then withdrew the fourth when its measurement came out wrong.
- **Why.** On 3.12, coverage 7.17.3 measures branches only with its C line tracer. Its `sysmon` core can't measure
  branches before 3.14 (it warns `no-sysmon` and falls back). On the mini with four workers, the gate's pytest took 166
  and 225 s on 3.12 with coverage and 98 and 124 s without; on 3.14, 123 and 125 s with it and 118 and 124 s without. On
  CI at 532508f, ubuntu 3.12's pytest took 604 s against 3.14's 240 s, and the corpus test 290 s against 61 s. No code
  under `src/` or `scripts/` branches on the Python version, so 3.14 measures the same lines and branches.
- **1. CI's 3.12 jobs skip coverage.** `scripts/prepush.sh` honours `PREPUSH_COVERAGE=off` only under GitHub Actions and
  refuses it elsewhere, so every local gate measures branch coverage, its floor and diff coverage. Its PASS line says
  so. `test.yml` and `nightly.yml` set it on 3.12 only. Trigger to reopen: code that branches on the Python version, or
  a coverage release that measures branches with `sysmon` on 3.12.
- **2. ubuntu 3.12 is advisory.** `prepush (ubuntu-26.04, 3.12)` no longer gates a merge. This amends O102's required
  list and nothing else in it: the required checks are `golden`, `prepush (ubuntu-26.04, 3.14)` and `windows-shaders`
  (`scripts/check_ruleset.py::REQUIRED`). The owner updates `main-protection` at merge. The 3.12 jobs still run on every
  pull request.
- **3. The mini's gate runs on 3.14.** CLAUDE.md's remote-gate command passes a 3.14 Python; a worktree's own venv stays
  3.12 or 3.14. 3.12 is then checked by CI's 3.12 jobs and the 3.12 nightly. Nothing a PASS promises changes.
- **4. Withdrawn: the corpus test outside coverage.** Under xdist, which the gate uses, pytest-cov 7.1.0's `no_cover`
  drops a test's data but the tracer keeps running: on 3.12 the marked test took 129 s against 26 s without coverage
  (28 s against 96 s on one process). Points 1 to 3 remove that cost from CI and the mini.
- **Not done.** The corpus split (item 4 of #153's follow-ups) is deferred as B71.
