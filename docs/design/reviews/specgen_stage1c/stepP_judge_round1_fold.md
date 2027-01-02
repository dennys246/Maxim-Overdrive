# Step P judge, round 1: the fold

Round 1 read 520f583d with five lenses (Executor, Architecture, Wire integrity, Trust boundary, Client and rendering);
their reports sit beside this one. The gate passed on 520f583d before the fold. Each status below is **the
author's claim**; the delta round's reviewers set the status from the tree (O25).

| Finding | Lens | What the fold did | Author's claim |
|---|---|---|---|
| A retry stopped before step 5 counted an overlap cleared (`chains.py::add`); O293's "about half" | Exec B, Wire B | `Attempt` keeps each fault's step and where it stopped; a fault counts only where the next attempt reached its step, the rest are reported as unchecked. O293 now reads 2/15 and 8/26, and says how the first count went wrong | fixed |
| No test reads the committed evidence | Wire S2 | `test_specgen1c_judge_evidence.py` decodes `judgements.jsonl` against the committed runs: the blinding digest and O293's tally | fixed |
| A forfeit counted as a judged win; a row with no object accepted | Exec S1 | `Blinding.made`; the tally names a pick of the only side with an object apart; such a row is refused | fixed |
| m23 at seed 1's note names the sides the other way round | Exec S2, Wire S3 | O293 says so; the verdict matches the decode. The page captions each strip column "side A/B" and `pos` names the side shown | fixed (recorded) |
| A second strict JSONL reader and line writer | Arch S1 | `read_verdicts` reads with stage 1b's `read_jsonl` and `exact_keys`; the page's `jline` is `labelpage.LINE`, renamed apart from stage 1's own `line` | fixed |
| The row label built twice | Arch S2 | `blind_order` takes each row's label from `panelpage.page_data`, its one owner; the digest is unchanged (the evidence test pins it) | fixed |
| The note box kept the last row's note while focused | Client S1 | `jshow` refreshes the box whenever the row changes | fixed |
| The strip's sideways scroll never ran in a test | Client S2 | a Chrome test narrows the strip and checks both ways and the window | fixed |
| Private anchors copied by hand | Arch N1 | `panelpage.STRIP` and `panelpage.CSS_END`, used by both pages | fixed |
| "stage 1's page" in a delta's refusal | Arch N2 | "the page" | fixed |
| `row={}` placeholder in `chains.chain` | Arch N3 | not changed: the `alone` path ignores the row; a T2/T3 pipeline is refused before it | proposed deferred: trigger, `rescore` reading the row on the `alone` path |
| The blinding doesn't cover the runs' contents | Arch N4, Trust N2 | the docstring says so and to keep the runs beside the file; the evidence test pins today's pair. Changing the digest would orphan the owner's file | proposed deferred: trigger, a second judging round (format version 2 with the runs' digests) |
| `chains.main` lacks an `OSError` catch | Arch N5 | not needed: the run reader refuses an unreadable file itself; a test now shows it | proposed rejected |
| `"version": true` taken as 1 | Trust N1, Exec N | the header's version must be an `int` | fixed |
| A note's terminal escapes, a lone surrogate's traceback | Trust N3, Exec N | `judgepage.shown` escapes control characters and surrogates | fixed |
| The blind can be worked out from the runs | Trust N4 | the docstring says what blind means here: to a glance, for the owner alone | fixed (documented) |
| `chains` tracebacks: `assert`, empty median | Trust N5, Exec N | a refusal; the median says "none" when every first object is flat | fixed |
| `height` on a failed attempt's spec | Trust N5 | not changed: `attempt` reads a spec only when the check converted one with primitives; both panel runs read through | proposed rejected |
| The viewer-height test's margin; "two rows on" | Client N1, N2 | at least 150 px taller; "two items on" | fixed |

Each new guard was proven by deleting what it guards (each restored after):
- the old count (`checked` always true): the stop-before-step test failed;
- the old focus rule: the note test failed;
- the scroll's sign flipped: the scroll test failed;
- no forfeit split: the forfeit test and the evidence test failed;
- no version type check: the header test failed;
- no escaping: the note-printing test failed.
