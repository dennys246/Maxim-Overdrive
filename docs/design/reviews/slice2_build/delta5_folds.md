# Slice 2 build, delta round 5: what was folded and what was recorded

Delta 5 read fold 5 (staged on 6a66ca5) with four readers: Physics, Trust boundary, Executor with Wire integrity, and
Architecture. Deltas 2 to 4 ran without an Architecture reader, against the charter; this round's Architecture reader
also read folds 3 and 4. Counts: 0 BLOCKER, 8 SHOULD-FIX (two found by two readers), 9 NIT.

Under O135 only BLOCKERs fold. The owner then ruled (2026-12-14) that four SHOULD-FIX findings with small fixes the
reviewers had verified fold now, with no delta 6: each fold's fault was planted out and turned a test red (13 plants,
13 red). Every status below is the author's, under those rulings, not a reviewer's.

| Finding | Status (author's) | Where, or the trigger |
|---|---|---|
| Trust SF1, Executor DA2: `burnout_fraction` at 1 crashes at the first kindle | fixed | `config._BURNOUT` (1e-6, 0.5); a test runs the top edge through the kindle |
| Trust SF2, Executor DA1: no test holds `MAX_TICK` at two hours | fixed | the 72,001 case; an end at `MAX_TICK` reads |
| Architecture D5-SF1: the cadence checked only in metrics, `tick_s` nowhere | fixed | `logbook._check_meta` checks the cadence and builds the world at the log's tick; `metrics._check_meta` deleted; an empty log is the reader's to refuse |
| Physics DV1: a fire overhead takes a share of the fan | fixed | `room.plume_excess_k` returns 0 at or below the fuel |
| Architecture D5-SF2: the reader discards the meta it checked | deferred | B69 |
| Architecture D5-SF3: the copies are held equal by nothing | deferred | B68 |
| Trust NIT1: at substeps 64 a log replays for about 12 minutes | deferred | known gap `a-slice-log-at-its-bounds-replays-for-about-twelve-minutes` |
| Delta 4 Trust NIT1: the data's strings copied unscanned | deferred | known gap `a-slice-log-s-data-strings-are-copied-unscanned` |
| Trust NIT2: the stale "a day of play" comment | fixed | folded with Trust SF2's case |
| Physics DV2: the `whole <= 0` value can't be observed | deferred | the next change that uses the share other than times `convective_w` |
| Executor DA3: `radiant_fraction=3` listed under the world's refusals | deferred | the next edit to the redact cases |
| Executor DA4: the message's test set and tools unnamed | fixed | fold 5's message names them |
| Architecture D5-N1: `BOUNDS` keyed by a field's leaf name (a body's capacity bounded at 1e9) | deferred | B69's change, or the next field whose name another section shares |
| Architecture D5-N2: `_bounded(_positive(...))` at three sites | deferred | the next edit to `config._section` |
| Architecture D5-N3: `MAX_TICK` in logbook, the other format constants in `__init__` | deferred | B68's check |
| Architecture D5-N4: `sim._fuels` types the table as `object` | deferred | B63 (mypy over the spikes) |
| Earlier Architecture DN1, DN2, DN5's second half, round 1's N1, N4, N6 | open, unchanged | the triggers in `delta5_architecture.md` |
