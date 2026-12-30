---
version: 1
id: B95
slug: sealed-set-encrypted
title: The sealed set encrypted, read only by a scoring script
date: '2026-12-28'
rule: Sealed sets stay unread
lands_with: the sealed-set encryption branch, after the spec-gen session's timing (O292)
status: open
---
The spec-gen sealed test set is replaced in the tree by one encrypted archive whose key lives outside the repository,
and a scoring script is the only reader: it decrypts in memory and prints totals, never a label or a prompt. A test
holds that no other code opens the archive, and the gate's corpus check (`tests/_spec_corpus.py`), which today reads
the folders and prints only counts and hashes, moves to that script. Until it lands, `.ignore`, the rule's text and a Claude-only hook hold the
set, and none of them stops a deliberate read. Git history keeps the plaintext either way.
