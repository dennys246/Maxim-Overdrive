---
version: 1
id: restore-does-not-check-its-law-tuple
slug: restore-does-not-check-its-law-tuple
title: Simulation.restore takes its law tuple from the caller and never checks it against the run's.
date: '2026-12-24'
kind: trust boundary
gate: 'none: a checkpoint carries no statement of its laws to check against (owner, 2026-12-24, relayed)'
closes_at: 'the save-v1 header (step 9): a checkpoint names its law tuple and restore refuses another'
---
**`Simulation.restore` takes its law tuple from the caller and never checks it against the run's.** A checkpoint
carries its config and is checked against its documents (O152), but its `laws` argument defaults to `DEFAULT_LAWS` and
is adopted unchecked, so a restore under other laws runs a different world from the next tick and nothing says so.
Only a replay catches it, through the log header's hash of the laws, and only when a log is replayed. The body laws
can't be dropped this way, because `Simulation` always adds tissue and the needs, and the needs are checked against
the checkpoint's `body_points` fields. The cell laws can be.
Measured on `tests/_log.py`'s 74-tick session: checkpoint after tick 29, restored once as shipped and once with
`laws=()`. Both restores were accepted. The digests differ from tick 30, the first tick stepped, and by tick 74 the
cells differ by up to 4.98 K in `temperature`, with `integrity` and `material` apart by a whole unit (a strike's
destruction that never happened). Each restore published 40 frames. A reversed tuple gave identical digests on this
session (probe kept with the build's evidence). The owner ruled it a Known gap, closed by the save-v1 header.
