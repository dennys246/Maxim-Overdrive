# Step 5b review: Trust boundary and Determinism and replay lenses

Reviewer: Trust boundary + Determinism. Commit 2687b6f (diff `origin/main...2687b6f`), read in the export
`<scratchpad>/rev5b/tree`; all runs and mutations in a copy, `<scratchpad>/rev5b/trust` (given a scratch git repo,
unsigned and never pushed, so the slow `--check` test's `engine_tree` could read git). The venv was
`<worktree>/.venv` (read only), and every run used `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. Probe scripts are in
`<scratchpad>/rev5b/trustwork/`. At the end the copy matched the export again (`diff -rq` was empty). I read none of the
sealed paths.

Baseline: `test_specgen1c_labels.py` and `test_specgen1c_scorer.py` passed (66); the slow `test_specgen1c_scorer_check.py`
passed under `MAXIM_OVERDRIVE_ALL_TIERS=1`; `tests/test_isolation.py` passed (74).

**Summary:** no BLOCKER. Six SHOULD-FIX findings, five of them on the label path: the page can save a file that
`read_labels` refuses, the page's loader accepts files that `read_labels` refuses, the page stamps a judge's labels as
the owner's, the scorer ignores the rater, and nothing ties a labels file, key or browser store to one particular draw.
The sixth is that nothing tests the page's JS. The run-record checks held against every forgery I tried, except forged
replies, which they can't catch by design (that is stated below, not counted as a finding). The scorer's output turned
out not to depend on order; `--check` would not catch an ordering bug in the aggregates, but the replay's
messages-digest check and the draw comparison do catch hash-seed dependence where it matters.

---

## Findings

### S1. SHOULD-FIX: the page saves files `read_labels` refuses (U+2028, U+2029, U+0085 in a note)
`labelpage.py::substitutions` (`_SAVE`), with `specgen1b/strict.py::read_jsonl`.
**Scenario:** the owner pastes a note from a PDF or word processor that holds a U+2028 line separator. `JSON.stringify`
leaves U+2028, U+2029 and U+0085 unescaped, and `read_jsonl` splits on `str.splitlines()`, which treats all three as
line ends. The saved file is refused: `labels.jsonl line 3: not strict JSON (Unterminated string ...)`. The page itself
reloads the same file without complaint, so the owner learns about it only when scoring.
**Ran:** `trustwork/harness.js` (node, running the page's own save and load handlers extracted from the built page),
then `readlabels.py`. Note `"line sep"` → REFUSED; the page loads it fine.
**Fix (unverified):** `read_jsonl` splits on `"\n"` only (the JSON-lines definition), or the page escapes the three
characters (`.replace(/[  \u0085]/g, ...)`). The reader is the root, but it is stage 1b's and shared.

### S2. SHOULD-FIX: the loader accepts files `read_labels` refuses; the docstring says it refuses them
`labelpage.py::_LOAD`; the module docstring says the page "refuses it whole if any row is one `labels.read_labels` would
refuse".
**Each one confirmed with the harness against `read_labels`, both accepted by the page and refused by `read_labels`:**
a key repeated in a row (`"value":"not_yes","value":"yes"`; `JSON.parse` keeps the last value); a blank or
whitespace-only line (the loader filters them out); a header `version` of `1.0` or `1e0` (equal to `1` in JS); a U+2028
inside a note (S1). By the Encoding spec, a browser's `Blob.text()` also strips a leading BOM, which `read_jsonl`
refuses. I did not check that in a browser: node's `readFileSync` keeps the BOM, so the harness refused it.
**Scenario:** the owner hand-fixes a labels file (deletes a row and leaves a blank line), reloads it in the page, sees
"Loaded N label(s).", keeps labelling, saves (the page rewrites it cleanly, which hides the problem), or scores the
hand-edited file directly and is refused. That is loud, not silent corruption, but the docstring's claim is false.
**Fix (unverified):** either make the loader check the line text (refuse blank lines, refuse repeated keys by
scanning, `Number.isInteger` plus a textual `"version":1` check), or correct the docstring to list where the two
differ. The second costs nothing and is honest.

### S3. SHOULD-FIX: the page stamps a judge's labels as the owner's
`labelpage.py::substitutions` (`HEADER` with `rater="owner"`, and `_LOAD`'s `RATERS.includes(h.rater)`).
**Scenario:** a judge's labels file (`rater: judge`, which brief §8 allows) is loaded into the page to look at it, and
then Save writes `"rater":"owner"` over the judge's values.
**Ran:** `harness2.js loadsave set/v_judge` printed a saved header with `"rater":"owner"` and the judge's row unchanged.
Brief §7 says "The owner labels R&D" and "T4's trigger reads the owner's labels", so this mixes up exactly the
distinction the format exists to keep.
**Fix (unverified):** the loader refuses a rater other than the page's (`h.rater !== HEADER.rater`), or keeps the loaded
rater and refuses to merge labels from two raters.

### S4. SHOULD-FIX: the scorer reads labels of either rater and doesn't say which
`scorer.py::read_label_sets` (it drops the rater: `_, found = labels.read_labels(...)`) and `scorer.py::score`.
**Ran:** a probe drew the P-b01 set, wrote `rater: judge` labels, ran `scorer.main --labels` → exit 0, `c1: 0.3` per
pipeline, and the output does not contain the word "judge".
**Scenario:** a judge's file lands in `<set>/labels.jsonl` (or the owner's file is a judge's, relabelled through S3),
and step P's C1 by pipeline is reported as the owner's judgement. Brief §7: the owner labels R&D.
**Fix (unverified):** refuse `rater != "owner"` for an R&D run set (the judge is a final-test matter, §8 and J0), or at
the least put each set's rater in `result["labels"]`.

### S5. SHOULD-FIX: nothing ties a labels file, key or browser store to one draw
`labels.py::read_key`, `labels.py::read_labels`, `labelpage.py::substitutions` (`KEY` is `specgen1c-labels-<set>`).
A set's only identity is its name (`P-b01`), and ids are positions in a hash order over *that draw's* candidates.
Four ways this goes wrong silently:
1. **A key swap or edit is accepted.** `read_key` takes any ids in any order. Swapping r001 and r002's rows (same
   prompt, the two arms) → `read_labels` accepted, and r001's "yes" moved to the other pipeline. Ran:
   `trustwork/swapkey.py`; output: `accepted; r001 labels SampleKey(... 2222... f01 ...) ; drawn r001 was SampleKey(...
   1111... f01 ...)`. An id renamed `r900` was also accepted.
2. **A labels file joined to another draw's key.** The `write_set` refusal itself says "move it aside to draw a new
   set". A redraw under the same name after a rescore on a moved tree (where the C1 candidates differ, so r-numbering
   shifts) gives a key that the old labels file still passes (same header, ids in range), and every label lands on
   another sample.
3. **A stale browser store.** `restore()` reloads `specgen1c-labels-P-b01` from localStorage onto the new draw's items
   by id: the new page opens pre-labelled with the old draw's verdicts on different objects.
4. `read_label_sets` checks that each label's set is one of the batches read and that its sample is one of the runs',
   but not that the sample belongs to *that* set's batch. A key edited across batches passes when both batches are
   scored.

None of these needs malice; 2 and 3 follow from the documented redraw path. Labels are the step's outcome measure, so
I rate this SHOULD-FIX and close to BLOCKER: the owner should weigh it.
**Fix, part verified:** for (1), `read_key` re-derives the blind order and refuses a key whose ids aren't
`r001...` in `labels.blind`'s order. *Verified:* I patched it into the copy; `swapkey.py` was then refused ("its ids
aren't r001... in the blind order of its samples"), and the 66 label and scorer tests still passed. For (2) to (4)
(unverified): the items, key and labels headers carry a digest of the key (or of the sorted sample keys), the page
puts it into `KEY`/`NOTES_KEY` and into the saved header, and `read_labels` and `_LOAD` refuse a mismatch. For (4):
check `labels.set_name(kind, outcome.batch) == lab.label_set`.

### S6. SHOULD-FIX: no test runs the page's save or load JS
`spikes/specgen1c/tests/test_specgen1c_labels.py` only searches the built HTML for strings. The trust question "does
the page's save output always pass `read_labels`, and does its loader refuse what `read_labels` refuses" has no guard,
and S1 to S3 got through because of it. The plan's "labels round-trip" exit test round-trips Python-written files
only.
**Fix (verified feasible):** `trustwork/harness.js` (about 40 lines of node, stubbing `document`, `Blob` and
`setStatus`) runs the built page's real handlers; a test could drive it with the variants in `trustwork/variants.py`.
That needs node on the gate machine and an `ALLOWED_SPAWNS` row, which is the owner's call.

### N1. NIT: `write_set` checks, then writes: no exclusive create, and a failed write leaves part of a set
`labels.py::write_set` checks `exists()` and then calls `write_jsonl` → `write_text` (mode `w`). Two draws into one
directory at once can overwrite each other, and if the items write fails after the sheet and key were written, the
partial set blocks every redraw ("exists"). I found no input that makes it fail mid-way today: a C1 candidate always
has a spec, and `texts` misses are raised before the first write, though they leave an empty `key/`. Fix
(unverified): open each file with `"x"`.

### N2. NIT: the run header's provenance and the calls take unknown keys
`records.check_call` (`set(c) >= CALL_KEYS`) and the provenance (not held to `exact_keys`). Ran: an extra call key
`forged` → accepted, counted only as `verdicts_disagree=1`; an extra provenance key → accepted, nothing flagged. That is
harmless to the score, but a stale header from a later format version would be read as this one.

### N3. NIT: `wall_s` is summed in key order, not by an order-free sum
`scorer.py::pipeline_counts` `round(sum(o.wall_s ...), 1)`. It is deterministic today because `runsets.load` sorts by
key, but see mutation M2: a regression that drops that sort passes every test, because the fixture clock gives whole
seconds (exact sums). `math.fsum` would make the result independent of order outright.

### N4. NIT: the slow `--check` test writes bytecode into the tree
`test_specgen1c_scorer_check.py`'s child env is PATH, HOME and PYTHONPATH, without `PYTHONDONTWRITEBYTECODE`
(the round test's spawn sets it). After one run the copy held `__pycache__` in `src/simcore/*` and `spikes/specgen*`
(gitignored). That is allowed by the isolation rule (inside the worktree), but it is the stale-`.pyc` trap for a later
mutation run that restores a file of the same size.

### Not a finding: forged replies are scored by design
`rescore.Recorded` holds each *request* to its recorded seed and messages digest, and re-derives every verdict. The
replies themselves are trusted. Ran: replacing each faulted final call's `raw` with a good reply → accepted, M1 18→20,
C1 candidates 6→9, flagged only as `verdicts_disagree=7`. Also overwriting the recorded verdicts and `scored` → accepted
with no flag at all. A reply not fed back into a later request is bound to nothing. This is the same as stage 1b and
the docstring doesn't claim otherwise; the integrity of run files rests on where they're kept. I record it so the
owner knows the limit.

---

## Checks that held (each one run)

- **Labels (`read_labels`, `read_key`):** unknown key, extra header key, repeated id, unknown id, a yes with a reason,
  a note that isn't text, NaN, another set, a repeated JSON key, a blank line, a version given as a float: all refused.
  A bool where an int belongs is refused (`type(...) is int`). `SET_NAME.fullmatch` rejects `P-b00`, `P-b11`, `T5-b01`,
  `panel`, and a trailing newline. Set names reach the page and paths only after that regex and `set_name(kind, int)`,
  so no set name can carry a path or markup trick.
- **The page loader also refuses** an unknown id, a repeated id, extra keys, a yes with a reason, a note that isn't
  text, NaN, another set's header and an extra header key (harness, all "Refused"). Its own saved files reload.
- **Runs:** a pipeline block with `t2: 0` or `thinking: 0` (digest recomputed) → refused ("flags"). The draw's `pass`
  given as `0.0` is accepted, but `==` makes it the same draw, and the batch itself is type-checked, so this is
  harmless. The existing tests cover another instrument, a draw mismatch, a sample outside its draw, a moved tree
  without `--rescore-on-this-tree`, two digests under one name, a pack, engine or text hash not in this tree, a
  sampler differing from the header's block, one file passed twice, and a key held by two files.
- **Order:** the scorer's output for `--runs a b` and `--runs b a` is byte-identical (probe). Output is
  `json.dumps(sort_keys=True)`, lists are `sorted`, outcomes are sorted by `SampleKey`, and there is no wall clock (the
  replay's clock is `_zero`; `wall_s` comes from the record). `labels.blind` orders by SHA-256, not `hash()`.
- **Spawns:** `scorer.py::check` and the slow test are in `ALLOWED_SPAWNS`; both pass explicit environments (the
  check's is `os.environ` plus `PYTHONHASHSEED`, and the children's git goes through `protocol.git`, which drops
  `GIT_*`). The temp directory sits beside `--out`. Test outputs go to `tmp_path`, apart from bytecode (N4).

## Mutations

| # | Mutation | Expected | Result |
|---|---|---|---|
| M1 | `scorer.check` seeds `("1","1")` | the unit test goes red | red: `test_check_hands_its_children...` fails (on the `PYTHONHASHSEED=2 failed` message assertion, so it is caught somewhat by accident) |
| M2 | `runsets.load` orders outcomes by `hash` instead of `sorted` | a real order dependence; would `--check` see it? | **survived**: all 67 tests pass, slow `--check` included. Output doesn't change, because every output is an order-free aggregate under `sort_keys` and the fixture's `wall_s` values are whole numbers (N3) |
| M3 | `labels.blind` sorts by builtin `hash()` | red under two seeds | red: the slow test's draw comparison (`drawn[0] == drawn[1]`) fails. In-process `test_the_blind_order_doesnt_depend...` would not catch it (one process, one seed) |
| M4 | `calls.messages_digest` takes in a set's iteration order | red | red: the first child refuses (S-1's messages-digest check), exit 2, `CalledProcessError` |
| P1 | `read_key` re-derives the blind order (S5 fix) | swap refused, suite green | refused; 66 passed |

**Is `--check` a real proof?** Partly. Comparing the digests of two outputs can only see a dependence on hash seed
that reaches the JSON, and by construction almost nothing reaches it: everything is a count or a dict under
`sort_keys`, apart from float `wall_s` sums and the ratios. M2 shows a genuine set-order regression in the scorer
passing. Where order really matters, the proof comes from elsewhere: the replay refuses a request whose messages differ
from the record (M4), and the slow test separately compares draws made under seeds 1 and 2 (M3). `--check` refuses
`--draw`, so on its own it never proves that the blind set is deterministic. What protects the blind set is the slow
test's draw comparison together with `blind()` using SHA-256. I'd say so in the plan's exit-test wording, rather than
claim that `--check` proves it.
