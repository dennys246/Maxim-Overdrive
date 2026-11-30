---
version: 1
id: O102
slug: macos-is-advisory-on-pull-requests-and-required-nightly
title: macOS is advisory on pull requests and required nightly (owner, 2026-11-30).
date: '2026-11-30'
who: owner
owner_section: []
---
**macOS is advisory on pull requests and required nightly (owner, 2026-11-30).** GitHub's hosted macOS pool cancels a queued job it can't place within about 15 minutes ("not acquired by Runner of type hosted"), and no workflow setting extends that wait; on 2026-11-30 it blocked #92, #93 and #94 for hours though every job that ran passed. Pull requests keep running the gate on macOS (`test.yml`), but merging no longer waits on it: after this lands, the owner's `main-protection` ruleset drops `prepush (macos-latest, 3.12)` and `prepush (macos-latest, 3.14)` from its required checks, and keeps golden and both Linux jobs. `nightly.yml` runs the same gate on macOS against main each night; any night that isn't a pass, a failure or a capacity cancel, opens or updates one issue. A failed night is a bug on main, fixed first. Linux still runs both Pythons on every pull request, so a macOS-only break is found within a day rather than before merge: that is the accepted cost. The alternatives weighed were an automatic rerun of capacity-cancelled jobs (a workflow holding `actions: write`), a paid or Intel macOS pool, and a self-hosted runner on the owner's machine.
