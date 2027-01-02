---
version: 1
id: B95
slug: sealed-set-encrypted
title: The sealed set encrypted, read only by a scoring script
date: '2026-12-28'
rule: Sealed sets stay unread
lands_with: the sealed-set encryption branch, after the spec-gen session's timing (O292)
status: done
done_in: the owner's seal, 2027-01-01 (archive sha256 bb187b7e...)
---
The spec-gen sealed test set is replaced in the tree by one encrypted archive whose key lives outside the repository,
and a scoring script is the only reader: it decrypts in memory and prints totals, never a label or a prompt. Built on
`phase1/sealed-encrypt` (owner, 2026-12-30): the gate's corpus check (`scripts/spec_corpus.py`) skips the set by name,
and only `scripts/score_sealed.py` and `scripts/seal_set.py`, which the owner runs, read it; a test holds that no other
code reaches them by an import, a name or a string, `tests/test_isolation.py` that a process starts only at its
allowlisted sites (the owner's age at `scripts/age_cli.py`), and both commands refuse a shell with no terminal, as a
session's is (`docs/agents_reference.md`, "The sealed set's key"). The terminal check stops an accident, as the hook
does, not a session set on faking a terminal. The sealing commit runs the spike's `freeze.check()` with the folders
gone, records the result in O298, and stops for an O111 ruling if it fails. Done 2027-01-01: the owner ran
`seal_set.py`, and the archive replaced the plaintext in the tree (16 files); `freeze.check()` passed with the folders
gone (O298). Git history keeps the plaintext either way
(known gap `sealed-set-plaintext-in-public-history`).
