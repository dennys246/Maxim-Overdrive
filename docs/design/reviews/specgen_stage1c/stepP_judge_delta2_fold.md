# Step P judge, delta 2: the fold

Delta 2 read the delta-1 fold (636d087c) with three readers: Executor (with Trust boundary), Wire integrity, and
Architecture with Client and rendering. Their reports sit beside this one. They set delta 1's statuses from the tree:
Exec S1, Exec N2, Wire N1–N4, Arch NIT 1 and Arch NIT 2 fixed. Exec N1 fixed only in part: the delta-1 fold table
claimed it fixed, but a "same" or "bad" on a forfeit row was still tallied with the fully judged rows (open). No
committed number moves: all 7 forfeit rows in the owner's file are picks of the object.

Their new findings, and what this fold did. Each status is **the author's claim**; the next reader sets it.

| Finding | Lens | What the fold did | Author's claim |
|---|---|---|---|
| A "same" or "bad" on a forfeit row tallied as a judged one | Exec N1 (open half) | `decode` adds ", one side made no object" to any verdict on a forfeit row that isn't a pick; a test gives both | fixed |
| No test reads the "(in N attempts)" line O293 cites | Exec NIT 1, Wire D2-1 | the evidence test asserts pack 5's line, "of 94 attempts: parts_overlap 239 (in 41 attempts)" | fixed |
| The garbled-file test no longer shows an OS error refused, which Arch N5's rejection cited | Exec NIT 2 | the comment says what the test shows, and that the judge test's missing verdicts file shows the reader refusing an OS error | fixed |
| `CSS_TAIL` and the `<style>` anchor both spell stage 1's `:root {` | Arch NIT (new) | the anchor is `"<style>" + CSS_TAIL`: one spelling | fixed |

Guards proven by deleting what they guard, each restored after (checked with `cmp`):
- no suffix on a forfeit row's "same" or "bad": the judge test failed;
- the report printing fault instances, `(in {v} attempts)`: the evidence test failed.

The anchor change is byte-identical (`"<style>" + CSS_TAIL == "<style>\n:root {"`), so no test can tell it apart; it
removes a second spelling, not a behaviour.
