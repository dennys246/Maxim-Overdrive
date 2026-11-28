---
version: 1
id: B11
slug: everything-in-pre-push
title: Everything in pre-push
date: unknown
rule: Everything in pre-push
lands_with: '**done** (first green run at cf4020e, all four jobs)'
status: done
done_in: first green run at cf4020e, all four jobs
---
`.github/workflows/test.yml` runs `scripts/prepush.sh` on Linux and macOS for every PR and every push to main (option B's Linux-only PRs, owner 2026-11-21, reversed when the repository went public, 2026-11-22). It has not yet run on GitHub; the first push verifies it, and a red first run is fixed in the workflow, not by loosening the gate.
