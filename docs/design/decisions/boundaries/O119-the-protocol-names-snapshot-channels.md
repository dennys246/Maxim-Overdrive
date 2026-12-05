---
version: 1
id: O119
slug: the-protocol-names-snapshot-channels
title: The protocol names snapshot channels and the field registry names fields (owner, 2026-12-05).
date: '2026-12-05'
who: owner
owner_section: []
---
**The protocol names snapshot channels and the field registry names fields (owner, 2026-12-05).** Step 6a's first build gave each registry field a `snapshot` column, as `sim_core.md` §6 then said ("its snapshot channel and quantization"), and its round-1 review found it restated names the wire catalogue (`simcore/protocol/catalogue.py::V0`) owns, already in disagreement: `glow`, which isn't on the wire, and no channel for `region_id`, from which V0's `region` comes (`docs/design/reviews/sim_digest/round1_architecture.md` A3, `round1_wire_integrity.md` W3). The owner chose the protocol: the core registry carries no channel names, `simcore.protocol.encoding.CHANNELS` maps each cell field to its channels and a test holds it to the registry, and a field with no entry is drawn raw under its own name, so a field the registry gains still reaches the snapshot. `sim_core.md` §6 says so in place.
