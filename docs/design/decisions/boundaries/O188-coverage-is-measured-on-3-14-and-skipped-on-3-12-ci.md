---
version: 1
id: O188
slug: coverage-is-measured-on-3-14-and-skipped-on-3-12-ci
title: 'The pull-request and nightly Python 3.12 jobs run the gate without coverage; the mini''s gate runs on 3.14 (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section: []
---
**The pull-request and nightly Python 3.12 jobs run the gate without coverage; the mini's gate runs on 3.14 (owner,
2026-12-17).** Source: the owner's answers to the velocity-cuts session on the 3.12 gap #153 left. This record, not
`docs/plans/dev_velocity.md` §6, is the ruling: §6 rejected "coverage on 3.14 only", and this reverses it for CI's 3.12
jobs alone.
- **Why.** On 3.12, coverage 7.17.3 measures branches only with its C line tracer; its `sysmon` core can't measure
  branches before 3.14 (it warns `no-sysmon` and falls back). On the mini with four workers, the gate's pytest took 166
  and 225 s on 3.12 with coverage and 98 and 124 s without; on 3.14, 123 and 125 s with it and 118 and 124 s without.
  On CI at 532508f, ubuntu 3.12's pytest took 604 s against 3.14's 240 s.
- **1. CI's 3.12 jobs skip coverage.** `scripts/prepush.sh` honours `PREPUSH_COVERAGE=off` only under GitHub Actions on
  a 3.12 interpreter, so every local gate and every 3.14 job measures branch coverage, its floor and diff coverage; a
  skipping run's PASS line says so. `test.yml` and `nightly.yml` set it on 3.12 legs. It rests on no code branching on
  the Python version (`tests/test_workflows.py::test_no_code_branches_on_the_python_version_outside_its_named_sites`);
  reopen when a site must be added there, or when coverage measures branches with `sysmon` on 3.12.
- **2. The mini's gate runs on 3.14:** CLAUDE.md's command and `scripts/remote_gate.py`'s default. A worktree's venv
  stays 3.12 or 3.14.
- **Withdrawn after review.** (a) Making ubuntu 3.12 advisory: once it skips coverage it is about as fast as 3.14, and
  it was the only merge-blocking run of the suite on 3.12 and of the lockfiles' one numerical stack (now also
  `tests/test_check_lock.py::test_every_lockfile_pins_one_numerical_stack`); O102's list stands. (b) The corpus test
  outside coverage: under xdist pytest-cov 7.1.0's `no_cover` drops the data but the tracer keeps running (129 s marked
  against 26 s without coverage on 3.12).
- **Not done.** The corpus split is deferred as B71.
