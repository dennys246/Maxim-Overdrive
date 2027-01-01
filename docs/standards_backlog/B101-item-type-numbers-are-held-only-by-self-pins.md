---
version: 1
id: B101
slug: item-type-numbers-are-held-only-by-self-pins
title: Item type numbers are held only by pins a resolver edits with them
date: '2026-12-30'
rule: Determinism and replay
lands_with: the next change to the item type index (type_index, O176)
status: open
---
Item type numbers, which digest member 9 writes, are declared permanent (O176), but only `type_index_golden.txt` and a
literal mapping in `tests/test_item_types.py` hold them, and a merge resolver edits both with the index. Swapping two
lines in the index and the golden left the order test green (refusal ratchet delta, Wire Wi6). A move is loud, not
silent: the world document's digest is in the log header, so an older log or checkpoint is refused as
`content_mismatch` rather than replayed wrong. Holding them as an `item_type` vocabulary in
`docs/generated/digest_numbers.md` (O296) would make a move a finding before merge.
