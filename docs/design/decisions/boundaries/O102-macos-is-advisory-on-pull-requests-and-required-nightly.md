---
version: 1
id: O102
slug: macos-is-advisory-on-pull-requests-and-required-nightly
title: macOS is advisory on pull requests and required nightly (owner, 2026-11-30).
date: '2026-11-30'
who: owner
owner_section: []
---
**macOS is advisory on pull requests and required nightly (owner, 2026-11-30).** GitHub's hosted macOS pool cancels a queued job it can't place about 15 minutes after it was queued ("not acquired by Runner of type hosted"), and we found no workflow setting that extends the wait (`timeout-minutes` counts only once a job runs). On 2026-11-30 that held #92, #93 and #94 for about 1.2 to 1.5 hours each, though every job that ran passed. Pull requests keep running the gate on macOS (`test.yml`), but merging stops waiting on it: after this lands, the owner's `main-protection` ruleset drops `prepush (macos-latest, 3.12)` and `prepush (macos-latest, 3.14)` from its required checks and keeps golden and both Linux jobs. `test.yml` still runs macOS on every push to main, so a macOS-only break usually shows on the merge's own run, as a red commit that tells no one; a capacity cancel turns that commit red too. `nightly.yml` is the reported signal: the same gate on macOS against main each night, then `scripts/nightly_report.py` opens the one tracking issue, comments on it, or closes it after a pass, and names a leg GitHub never placed as a rerun, not a bug. A leg that failed after running is a bug on main, fixed first; attention holds that rule, not a check, and nothing in the tree can see the ruleset (B49). Accepted costs: a break is found after merge, not before; GitHub may delay or drop a scheduled run, and a night that never started opens no issue. The alternatives weighed were an automatic rerun of capacity-cancelled jobs (a workflow holding `actions: write`), a paid or Intel macOS pool, and a self-hosted runner on the owner's machine.
