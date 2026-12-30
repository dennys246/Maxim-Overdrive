---
version: 1
id: O286
slug: a-citation-is-no-part-of-a-replay-identity
title: 'A citation is no part of a replay identity: each document is digested less its provenance records (owner, 2026-12-24).'
date: '2026-12-24'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §6.3
---
**A citation is no part of a replay identity: each document is digested less its provenance records (owner,
2026-12-24).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on all
five", answering "should citations sit outside every replay identity, option (a), with the two tests?" Found in 5b PR
(3b)'s code round (Architecture and Determinism AD-4): a citation edit to an archetype or `tissue.yaml` changed the
world's identity, so replay refused every recorded log, while the same edit to a need file changed nothing, and
`need_files._values`' docstring claimed the two matched. One closed vocabulary (O281) had two replay rules.
- **The rule.** Every identity entry digests its document as read, less every `provenance` record its schema made, at
  any depth (`provenance.uncited`); the need registry's digest already carries none. A citation edit names the same
  world; a value edit names a different one, by its document's logical name. `boundaries.md` §6.3 owns it.
- **Its condition.** Nothing in the simulation or the membrane reads a tag or a source, so what the identity leaves
  out no world state can depend on. `tests/test_provenance.py::test_only_the_provenance_modules_read_a_citation`
  holds it: only the vocabulary's module, the schema and the agent data's B92 verification tags may read the record
  by its key.
- **The two tests** (`tests/test_inputs.py`): a citation edit leaves the identity unchanged, at the top level, in a
  nested record and per value; a value edit names exactly its document; and the need registry likewise.
- **Consequence.** The three cited documents' digests moved (chemistry, body archetype, tissue reservoir), so a log
  recorded before this change is refused as a content mismatch even where its values are equal. Every pre-3b log is
  refused anyway (laws, registry), so no log that replayed before stops replaying.
- Option not taken: citations inside every identity, strict but refusing every log on a documentation fix.
