---
version: 1
id: B11
slug: everything-in-pre-push
title: Everything in pre-push
date: unknown
rule: Everything in pre-push
lands_with: —
status: done
done_in: first green run at cf4020e, all four jobs
---
`.github/workflows/test.yml` runs `scripts/prepush.sh` on Linux and macOS for every PR and every push to main (option B's Linux-only PRs, owner 2026-11-21, reversed when the repository went public, 2026-11-22). It has not yet run on GitHub; the first push verifies it, and a red first run is fixed in the workflow, not by loosening the gate. Since O102 (2026-11-30) the macOS jobs still run on every PR but don't gate the merge; `nightly.yml` is the required macOS signal, and B49 tracks what the tree can't see of it.
