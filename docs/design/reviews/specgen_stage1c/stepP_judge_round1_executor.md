# Step P judge, round 1: Executor

Reader: Executor lens. Tree: `<scratchpad>/tree` at 520f583d; diff against 1de93bb1. No suites run; probes were
`python3` reads of the committed run files and `judgements.jsonl` only (stage 1b is absent from the export).

## Findings

### BLOCKER 1: `spikes/specgen1c/chains.py::add` counts a fault "cleared" when the next attempt never ran the check that finds it

`add` counts `code` cleared whenever `code not in b.codes`. A step-5 rule fault (`parts_overlap`) can only appear when
step 5 ran. If the next attempt fails earlier (a `plan_fault`, or a refusal before step 5), it carries no rule codes,
so the overlap counts as cleared although it was never checked. The module docstring says "did the next attempt clear
that fault's code?", and O293 records the result as fact.

Measured on the committed panel runs, using each call's recorded `faults` and `step5_ran`. My probe reproduces O293's
numbers exactly: 174 and 239 overlap faults, 11/24 and 17/35 cleared. Of those "cleared" overlaps, **9 of 11 (p4-b3)
and 9 of 17 (p5-b3)** have a next attempt with `step5_ran: false`. Counting only next attempts where step 5 ran, the
overlap feedback clears **2 of 15** (p4) and **8 of 26** (p5). That is not "about half the time".

Failure scenario: this is already on the shipped path. `O293-step-p-drops-pack-5.md` ("the feedback clears it on the
next attempt only about half the time (11/24, 17/35)" and "fails as often as it works") overstates repair by a factor
of about 2 to 5. The next pack's first target is chosen from that line. The conclusion points the same way, and more
strongly, but the recorded numbers are wrong.

`test_a_fault_counts_as_cleared_only_when_the_next_attempt_lacks_its_code` has no case where the next attempt stops
before step 5, so it can't catch this. The fix (count a code only when the next attempt reached the step that
emits it, or report masked cases on their own line, then correct O293) is unverified.

### SHOULD-FIX 1: `spikes/specgen1c/judgepage.py::decode` mixes forfeits into the tally

When one side's scored object failed M1, the page offers the same four verdicts, and a pick of the side with an
object is tallied as "X better", the same as a judged win. On the owner's file, 7 of the 12 + 9 wins are forfeits
(p5 5, p4 2). I reproduced this by recomputing the blinding: the digest matches `sha256:6448c77a…ffcf714`, and the tally
is p5-b3 12, p4-b3 9, same 5, bad 4. O293 had to separate the 23 both-made rows (7 to 7) by hand. Any later run of
`--verdicts` prints a headline tally that reads as a preference when it is mostly failure count. The decode also
accepts verdicts for rows where neither side has an object. The page can't produce those (`JROWS` excludes them), but
a file can, and they are tallied like any other verdict. No test covers either case.

### SHOULD-FIX 2: an owner note in `judgements.jsonl` names the wrong side (row `m23 at seed 1`)

Recomputed sides: A = p4-b3, whose scored attempt failed M1; B = p5-b3, which made an object. The note says "M1 failed
on B, A has weird form with detached wheel". The verdict B is consistent with the data, so the tally holds. The note
is backwards, though, and anyone reading notes with `--verdicts` output ("A was p4-b3") will attribute the
detached wheel to p4. A likely cause, not verified in a browser: when side A has no object, `jgo` opens side B in the
viewer, and nothing in the card next to the viewer says which side is on screen except the strip's highlight. Either
annotate the record or say in O293 that the note is swapped. Whether the UI needs a fix is the author's call.

### NIT 1: `judgepage.py::read_verdicts` header accepts `"version": true` and `1.0`

The header check is dict equality, and in Python `True == 1 == 1.0`. So a header with `"version": true` or `1.0`
decodes. That is a small break of "readers refuse versions they don't know, loudly". Probe (verified):
`python3 -c 'print({"version": True} == {"version": 1}, {"version": 1.0} == {"version": 1})'` prints
`True True`.

### NIT 2: `chains.py::_shrink_lines` and `report` can crash with no message

`statistics.median` over an empty generator raises `StatisticsError` if every shrink chain's first height is 0. The
height can be 0 because `shape` is taken from failing attempts too. `main` catches only `FileRefused`, not `OSError`
(the two page tools catch both). `assert checked is not None` in `chain` is a runtime check that `-O` strips. None
of these is likely on the committed data.

### NIT 3: `judgepage.py::main` can print a traceback on a note holding a lone surrogate

A hand-edited file with `"\ud800"` in a note decodes. The note is then printed after the `try`, and a strict stdout
encoding raises `UnicodeEncodeError` there. The page itself never writes one.

## Checked and sound

- **Blinding reproduces from the committed data.** I recomputed side order from row id, seed and each run header's
  `pipeline.digest` (in panel draw order), and the blinding digest `sha256:6448c77a…ffcf714`. Both match the header in
  `judgements.jsonl`. Both pipelines are side A on 15 rows each. The decoded tally matches O293's 12/9/5/4. Its "25
  objects against 28" and "five failures to two" also match the scored calls' `m1_pass`.
- **`blind`:** items are re-identified as "<label>, side X" and emitted in side order. Columns carry only `side`/A/B,
  and the row dict carries only its label and prompt. A side with no object keeps `-1`. The tests check that no
  pipeline name or digest appears on the page, and that items are in side order.
- **`read_verdicts`:** every refusal branch has a parametrised case. A list-valued `row` short-circuits before the
  dict lookup, so it can't raise `TypeError`. A BOM, a blank line and CRLF all end in a refusal or decode correctly.
- **JS save:** `jline` escapes U+2028, U+2029 and U+0085. `JSON.stringify` already escapes the other characters that
  `splitlines` breaks on (all below 0x20). The Chrome test round-trips a U+2028 note through `read_verdicts`. The
  restore step checks each stored verdict against `VERDICT_SET` and only takes notes that are non-empty strings.
- **Key isolation:** the note's `stopPropagation` and the document handler's `target` check together keep the page
  keys off while typing. The commit's deletion proof covers `stopPropagation`. I couldn't check whether stage 1's own
  handler also binds `a`, `b`, `s` or `d`, because stage 1b is absent from the export.
- **`panelpage` changes:** `render`'s `extra` substitutions are applied to the panel page and must each match once.
  `panelpage.GUIDE` is the text the panel already substituted, so the judge's guide swap matches. The new strip
  scrolling uses `scrollLeft` on the strip alone. Under the judge's `overflow-x: visible` it does nothing, which is
  harmless.
- **`chains.add`:** "made" and `by_prompt` follow the scored attempt, not the last one, and a test guards this. Shrink
  compares the first and last checked objects, as the docstring says.

Findings: 1 BLOCKER, 2 SHOULD-FIX, 3 NIT.
