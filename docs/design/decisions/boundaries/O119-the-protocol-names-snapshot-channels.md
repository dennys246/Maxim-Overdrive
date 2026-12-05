---
version: 1
id: O119
slug: the-protocol-names-snapshot-channels
title: The protocol names snapshot channels and the field registry names fields (owner, 2026-12-05).
date: '2026-12-05'
who: owner
owner_section: []
---
**The protocol names snapshot channels and the field registry names fields (owner, 2026-12-05).** Step 6a's first build gave each registry field a `snapshot` column, as `sim_core.md` §6 then said ("its snapshot channel and quantization"), and its round-1 review found it restated names the wire catalogue (`simcore/protocol/catalogue.py::V0`) owns, already in disagreement: `glow`, which isn't on the wire, and no channel for `region_id`, from which V0's `region` comes (`docs/design/reviews/sim_digest/round1_architecture.md` A3, `round1_wire_integrity.md` W3). The owner chose the protocol: the core registry carries no channel names. The wire's channels stay `client_rendering.md` §4.2's, their one owner, which `catalogue.V0` implements. `simcore.protocol.encoding.CHANNELS` is the legacy snapshot's display set (the slice viewer's): it maps each cell field to the channels `snapshot` draws, a test holds it to the registry, and a field with no entry is drawn raw under its own name, so a field the registry gains still reaches the snapshot. It differs from V0 (`glow`, no `region`) until step 7 builds the wire's frames from fields (delta DA1). `sim_core.md` §6 says so in place.
