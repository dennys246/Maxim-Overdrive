---
version: 1
id: a-slice-log-s-data-strings-are-copied-unscanned
slug: a-slice-log-s-data-strings-are-copied-unscanned
title: A slice log's data strings are copied into its redacted copy unscanned.
date: '2026-12-14'
kind: trust boundary
gate: 'none: no test scans the data section of a redacted log'
closes_at: 'the first of: a data field a non-owner can write (creator content), a voice host that could name a private address (B45), or a log from a machine the owner does not control; step 10 deletes both spikes otherwise (O135)'
---
**A slice log's data strings are copied into its redacted copy unscanned.** Since fold 2 a slice log's meta carries
the data files it was played on (`config.raw`), so replay runs the tuning the session had, and `redact` keeps that
section as it is: the vendor's persona, the canned lines, the voice model and host, and the material names. Only the
player's words are removed. Today every one of those strings is authored by the owner in the repository's `data/`
files, so the committed copies hold nothing a player wrote. Fold 4 cited O140 for this; O140 doesn't say it (slice 2's
build review, delta 4, Trust NIT1; delta 5, Trust). Recorded under the owner's ruling O135 rather than folded. The fix
when a trigger comes: the redactor checks the data section against the shipped data, or scans its strings as it scans
the player's.
