# Stage 1c step 5b, delta 1: fold

Delta 1 read the round 1 fold at 2d22500 (`step5b_delta1.md`). It set 32 of round 1's 37 findings `fixed`, 2
`rejected` (N-2, trust N2) and 3 `open` (S6, E12, trust N4), and found 1 new SHOULD-FIX and 4 NIT. The mini gate
passed 2d22500 (`prepush: PASS 2d22500b04e3`).

**A correction comes first.** The round 1 fold note says the page refuses a BOM. That held only in the author's
harness, which read the file with `readFileSync`: a browser's `Blob.text()` strips the BOM and turns bytes that
aren't UTF-8 into U+FFFD, so the page resumed both (D1-N1).

Every status below is the author's, to be set by the next reader (O25).

| Finding | Fold |
|---|---|
| D1-S1 (a header's draw reaches the page's script raw) | `labels.rows` refuses a draw that isn't `sha256:` and 64 hex digits, so `items.jsonl` can't carry script into the page; a test builds the page from a crafted draw and is refused. |
| D1-N1 (a BOM, bytes not UTF-8 and reordered keys resumed) | The page reads the file's bytes and decodes them strictly with the BOM kept, so a BOM fails the header and a bad byte is refused; each row must be exactly the line the save writes for it, keys in its order. |
| D1-N2 (`write_set`'s rename comment) | The comment says what the rename does on a race: an empty directory made meanwhile is replaced, a full one refuses with an `OSError`. |
| D1-N3 (`set_batch` reads `max_batches`) | Not changed: a lower `max_batches` is another instrument, whose batches beyond it can't be run; reading an earlier step's set under it isn't reachable today. |
| D1-N4, S6, E12 (no trigger; the JS guards deletable) | A static test pins each guard in the built page (the escapes, strict decoding, the exact header, the row's line); deleting any turns it red. Running the script stays deferred, with a trigger: before step P's labels close, or on the owner's ruling on node in the gate. |
| Trust N4 (the slow test's spawns write `.pyc`) | Its children run with `PYTHONDONTWRITEBYTECODE=1`. |

## Evidence

Driven in node with the page's handlers given the file's bytes, as a browser's file picker gives them: of 21
variants, the page refused every one `read_labels` refuses (a BOM and a byte that isn't UTF-8 among them), and four
more (a judge's file, spaced JSON, CRLF line ends, reordered keys). Each guard of this fold was broken and the label
tests run: the draw's form, strict decoding, the row's line, the header and the save's escapes all went red; the
escapes first stayed green, because the test read the escape from the module, and now pins its text. The spike suite
passed (765, the slow test included), with the determinism and isolation scans and the standards and paths lints.
