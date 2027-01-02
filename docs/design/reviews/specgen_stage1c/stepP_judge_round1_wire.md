# Step P judge, round 1: Wire integrity

Reader: Wire integrity lens, on the export of 520f583d (`<scratchpad>/tree`, `<scratchpad>/diff.patch`,
`<scratchpad>/commit-msg.txt`). Stage 1b is absent, so I did not run `judgepage` or `chains`. I rebuilt their numbers
with small `python3 -I` probes that read the committed run files directly: the blinding rule copied from
`judgepage.blind_order`, the fault codes taken from each call's recorded `verdict.code` and `faults`, and shapes parsed
from `raw`. These probes stand in for the tools. They do not replace running the tools.

## Findings

### 1. BLOCKER: `spikes/specgen1c/chains.py::add`, and O293's "clears it ... about half the time (11/24, 17/35)"

**Defect.** `add` counts a fault as cleared whenever the next attempt's codes lack it
(`t.cleared[code] += code not in b.codes`). A rule fault such as `parts_overlap` can only appear if the next attempt
reaches step 5. If that attempt stops earlier, at a plan fault or a refusal, the rule never runs. The code then counts
the overlap as cleared even though nothing checked for it. The same applies to any code from a later step when the next
attempt fails at an earlier one.

**Measured on the committed panel runs,** from the recorded `step5_ran` and `faults` fields:

| run | overlap → next attempt | counted cleared | next attempt never ran step 5 | checked and actually cleared |
|---|---|---|---|---|
| p4-b3 | 24 | 11 | 9 (8 plan_fault, 1 refused) | 2/15 |
| p5-b3 | 35 | 17 | 9 (7 plan_fault, 2 refused) | 8/26 |

**Failure scenario.** O293 records "the feedback clears it on the next attempt only about half the time" and "fails as
often as it works". Pack 4's real repair rate on attempts that were checked is about 1 in 8. So the decision record
cites a number the data does not support, and the next pack is planned from it. The direction of the conclusion
(target the overlap feedback) only gets stronger, but the record is wrong. This breaks the "report results exactly as
they are" rule.

**The guard does not catch it.** The commit message says "a fault counted cleared while still there" was proven by
deletion. `test_a_fault_counts_as_cleared_only_when_the_next_attempt_lacks_its_code` uses only `accepted` attempts, so
it cannot see this case.

**Caveat.** I used the recorded fields, not `rescore.scored_object`'s re-check. If the re-check differs from the record
(it should not), the counts move.

**Fix (unverified).** Count a code as seen or cleared only when the next attempt ran the step that finds it. Then
correct the O293 sentence.

### 2. SHOULD-FIX: no test reads the committed evidence; O293's tally and blinding are pinned only by prose

**Defect.** `test_specgen1c_judge.py` and `test_specgen1c_chains.py` run only on synthetic panel fixtures
(`panel_tests.runs`). Nothing decodes `runs/panel/judgements.jsonl` against `runs/panel/panel-p{4,5}-b3.jsonl` and
checks for `sha256:6448c77a…ffcf714` or the tally 12/9/5/4.

**Failure scenario.** A later change to `panelpage.panel_rows` (draw order), to `runsets` digests, or to the blinding
body changes the digest. After that, `judgepage --verdicts` refuses the owner's file ("its header differs"), and no
test notices. O293's citation then names a tool that can no longer reproduce its numbers. The `chains` figures in O293
have the same exposure.

**Fix (unverified).** Add one test that runs `judgepage.main([... '--verdicts', judgements.jsonl])` on the committed
files and asserts the tally line. If the tree check makes that impossible, add a test of the blinding digest alone.

### 3. SHOULD-FIX: O293's "every other row went to the pack that made one" does not note that one owner note contradicts its decoded sides

**Defect.** The row `m23 at seed 1` decodes to A = p4-b3 and B = p5-b3. In the run files, p4-b3 scored a `plan_fault`,
so it has no object and its side is empty, while p5-b3 was accepted. The owner's note reads "M1 failed on B, A has
weird form with detached wheel". The verdict is B.

The note's letters are the opposite of the decode. The verdict agrees with the decode. In all eight other rows where
one side had no object, the owner's letters match the decode (the g07, g19 and m41 notes all do).

**Failure scenario.** There are two readings:
- The owner swapped letters in the note. Then O293 stands.
- The page showed that row's sides differently from what `decode` assumes. That would be a blinding defect, and it
  could affect every row.

O293 states the clean result without checking which reading is true.

**Fix (unverified).** Re-render the page from the committed runs and look at m23 seed 1: which side is empty. Record
the result. If it was the owner's slip, say so in O293.

### 4. NIT: O293's overlap counts are fault instances, not attempts

**Defect.** "Overlapping parts is both packs' main fault (174 and 239)" counts `faults` entries, and one attempt lists
many overlap pairs. The attempts that had an overlap number 31 of 88 (p4) and 41 of 94 (p5).

**Failure scenario.** A reader takes 174 as a count of attempts. That is impossible against 88 attempts, and it
misstates how widespread the fault is.

**Fix.** State the unit.

## Checked and sound

- **Run files.** The sha256 of both panel runs, `5d542a23…` and `467517a2…`, matches the commit message. Each run has
  30 samples, and the headers name p4-b3 and p5-b3 with the pipeline digests listed in `state/closed.yaml` step P.
- **Blinding digest.** Recomputed from the run headers, the panel order (f16 … m41 at seeds 0 to 2) and
  `blind_order`'s rule, it is `sha256:6448c77a952a…ffcf714`. That equals the header of `judgements.jsonl` and O293.
- **Tally.** Decoded: p5-b3 better 12, p4-b3 better 9, same 5, both bad 4, matching O293.
- **The 23 rows where both made an object.** 7 to 7, with 5 same and 4 both bad. Pack 4 made 25 objects (M1 pass of
  the scored attempt) and pack 5 made 28. The 7 one-sided rows each went to the side that had an object. All of this
  matches O293.
- **Keep-rule numbers.** 18/40 for p4 against 14/40 for p5 reproduce from the `labels/P-b0{1,2}` key and labels files,
  with 40 samples per arm across `runs/P-b0{1,2}-*`.
- **f44.** The scored objects have 10, 11 and 7 primitives for p4 against 6, 5 and 10 for p5 (medians 10 and 6).
  Height medians are 1.20 m and 1.20 m. Drawer parts number three each for p4 against 2, 1 and 2 for p5. The `chains`
  docstring's "22 cm tall with one drawer" (p5, seed 1) is also correct.
- **Shrinking.** The median last-to-first ratio is 1.00 for both primitives and height, in both runs. The raw count
  of `parts_overlap` instances is 174 and 239.
- **Callers.** `judgepage.main` (`--out`, `--verdicts`) and `chains.main` are the CLI entries the docstrings name.
  `panelpage.render(items, rows, extra)` is called by both `panelpage.build` and `judgepage.build`. The `outcomes`
  spec is set only on M1 pass, so "made an object" means the same thing on the page as in O293.
- **Commit message.** The A/B rule is the SHA-256 of prompt id, seed and pipeline digest, as the message says. The
  strip moves into the verdict card (the `_MAIN_STRIP` removal plus `_CARD`). `scrollIntoView` is replaced by strip
  `scrollLeft`. `chains` takes the scored attempt (`rec["scored"]`), not the last. The decision index carries O293.

Findings: BLOCKER 1, SHOULD-FIX 2, NIT 1.
