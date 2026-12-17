---
version: 1
id: B68
slug: the-slices-copied-log-reader-has-no-equality-check
title: The slices' copied log reader is held equal by no check (slice 2's build review, delta 5, 2026-12-14)
date: '2026-12-14'
rule: Separation of concerns; no god functions
lands_with: 'the next fold to either copy or a third spike that copies them; step 10 deletes both spikes and closes this row'
status: done in part
done_in: 'phase1/slice2, week 2 (2026-12-17)'
---
Slice 1 and slice 2 each keep `logbook.py`, `redact.py`, `server.py` and `config.py`, copied by hand. After renaming
the package, the first three are byte for byte equal and `config.py` differs by 36 diff lines (2026-12-14), but no test
holds them so: a fix made to slice 2 alone would leave slice 1's reader open, and slice 1's is the reader of the
committed playtest logs (delta 5, Architecture D5-SF3). Each fold so far was copied by a script. The check: a test that
compares each pair after the rename, which passes today. Recorded under O135.

Done in part, 2026-12-17: `spikes/slice2/tests/test_slice2_copies.py` holds `logbook.py` and `redact.py` equal with the
package and log names read as one. The check was shown to fail by appending a comment to slice 1's `redact.py`. It landed
late. Slice 2's week 1 had already folded `server.py`, adding the welcome's `see_through` and `room_box`, without it.
Week 2 adds the AI's lines, and what differs between the slices now lives in each `config.py` (`LINE_STATES`), so the
readers stay one. `server.py` and `config.py` are left out on purpose. They write and configure each slice's own
session, and slice 1's are no longer run, so a fix to slice 2's can't leave a committed log unread. Still open: step 10
deletes both spikes.
