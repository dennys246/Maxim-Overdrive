---
version: 1
id: O295
slug: a-binding-table-s-document-has-a-byte-cap
title: 'A binding table''s document has a byte cap, so every join a reader accepts is one the writer logs (owner, 2026-12-30).'
date: '2026-12-30'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/sem_stimuli.md
  cell: §3.2
amends: [O268]
---
**A binding table's document has a byte cap, so every join a reader accepts is one the writer logs (owner,
2026-12-30).** Amends O268. Source: the owner, relayed by the coordinating session: "agreed with your recommendations
on all five", item 1: "O268: option A. The binding-table format gets a document byte cap, derived exactly in a test so
the largest accepted table's join line fits MAX_LINE_BYTES. A bigger table is refused by the table's reader at stage 1.
Add one sentence to §3.2. Record O295 amending O268 and quote the ruling verbatim. O295 is now yours. When the cap
lands, the strict red gate flips; then remove it."
O268's counts (768 bindings of 256 sites) admit a table whose `join` line measured 14,655,470 bytes against the
intent log's 1,048,576, so the recorder refused it `over_budget` before §3.2's logged `bindings_invalid` path (delta
review, Wire N-WI-1). Settled:
- **The cap.** A table's document in c14n-1 UTF-8 bytes is at most `MAX_TABLE_BYTES` (`core/stimuli/wire.py`),
  1,010,861: `MAX_LINE_BYTES` less the bytes of the longest `join` line with a null table (37,719, less the four of
  `null`). That line has every other member at its longest text: the largest tick and actor id, four-byte characters
  in each identity key, an ASCII body key of escaped quotes, 64 initial stores with a float's longest repr, the
  extreme CIELAB values and the writer's two lanes. `test_agents_log` derives it exactly and builds a table at the cap
  whose longest `join` line is `MAX_LINE_BYTES` to the byte.
- **Where it is refused.** `BindingTable` refuses a larger document `over_budget` wherever one is made, so the table's
  reader refuses it at stage 1; the counts are checked first and bound the work.
- **The red gate.** `test_the_largest_table_takes_the_logged_bindings_invalid_path` flipped and is an ordinary test.
