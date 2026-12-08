---
version: 1
id: O153
slug: step-6c-delta-rulings-checkpoints-carry-documents-ci-pinned
title: 'Step 6c''s delta rulings (owner, 2026-12-08): a checkpoint carries its run''s documents, CI''s Linux runner is pinned to ubuntu-26.04 and the golden is recorded there, and the required checks are renamed.'
date: '2026-12-08'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
amends:
- O152
- O102
---
**Step 6c's delta rulings (owner, 2026-12-08): a checkpoint carries its run's documents, CI's Linux runner is pinned
to ubuntu-26.04 and the golden is recorded there, and the required checks are renamed.** Each answers a BLOCKER of the
delta round in `docs/design/reviews/intent_log/`. (1) **A checkpoint carries its run's identity** (Architecture D1,
Determinism NS1): O152 (1) compared only the material table and action limits on `restore`, so a segment's header
could name a scene, chemistry, world limits or recipes its world wasn't built from. A checkpoint now holds its run's
`Identity`; `restore` inherits it, and `restore(documents=)` refuses `content_mismatch` unless every entry matches,
or when the checkpoint's run had no documents. (2) **Pin `ubuntu-26.04` and re-record** (Determinism B1): GitHub moved
`ubuntu-latest` to 26.04, whose glibc differs from O152 (4)'s 24.04 recording, so CI's Linux jobs would fail the
image check. `test.yml` and `drift.yml` name `ubuntu-26.04`, and the golden is recorded in ubuntu:26.04 (linux/amd64)
on the locked stack; a move of the pin re-records it. (3) **The required checks are renamed** `prepush (ubuntu-26.04,
3.12)` and `prepush (ubuntu-26.04, 3.14)` (`scripts/check_ruleset.py`); the owner updates `main-protection` at merge.
This amends O102's names and nothing else in it. A lock move changes numpy, scipy or the BLAS, which are bit entries,
so the golden compares no digest across one: O142's state-digest check (B66) still holds for lock moves.
