# Stage 1c step 5b, round 1: fold

Round 1 read step 5b at 2687b6f, each reader on an export of its own. There were three readers: Executor,
Architecture with Wire integrity, and Trust boundary with Determinism and replay. Their reports are
`step5b_round1_<lens>.md`. They found 0 BLOCKER, 19 SHOULD-FIX and 18 NIT, several of them the same finding seen
from two lenses.

**A correction comes first.** The commit message of 2687b6f lists "the request check" and "drift" among the guards
proved by mutation. Both were overstated (E4, E5): four of drift's seven fields and the replay's seed comparison
could be removed with every test green, and C4's, A8's and O164's counts were tested as functions only, never
through an outcome (E7). Dropping either of `c1_candidate`'s other conditions stayed green too (E3).

Every status below is the author's, to be set by the delta round's reader (O25).

## SHOULD-FIX

| Finding | Fold |
|---|---|
| S5, SF-3, E13 (a labels file joins any draw of its set's name) | Every set file's header names its **draw**, the SHA-256 of the key's rows. `read_key` refuses a key whose ids aren't in blind order, whose draw isn't its rows' digest, or which holds a sample of another step than its set's; `read_labels` refuses labels of another draw. The page's header and browser storage carry the draw. The scorer refuses a label whose sample is another batch's than its set's. |
| SF-4, S4, E1 (a judge's labels scored as R&D) | The scorer refuses a set whose rater isn't the owner (brief §7: the owner labels R&D). |
| S3 (a judge's file re-saved as the owner's) | The page resumes only a file whose header is its own exactly, rater included. |
| S1 (the page saves notes Python splits) | The page's line writer escapes U+0085, U+2028 and U+2029. |
| S2 (the page resumes files `read_labels` refuses) | A resume takes only canonical lines, ones the page's own writer would make of the row they parse to: a key twice, `1.0`, a blank line, spacing, CRLF and a BOM are refused, and the header must match exactly. |
| S6, E12 (no test runs the page's script) | Deferred (plan step 5, "Deferred here"): the gate has no node, and adding it is a toolchain change for the owner. Checked by hand (below). |
| SF-1 (panel runs can't be scored at a later step) | A panel run's instrument is checked by its re-derived draw, not by the instrument's hash, and a panel run is always rescored on this tree, the moves named (O187 (2): run once, shown at later steps). Batch runs keep both checks. |
| SF-2 (a set drawn from one pipeline or a short run) | `draw` refuses incomplete runs and fewer than two pipelines. |
| SF-5, E9 (C1 over batches with no set) | C1 is yes over the samples of the batches whose sets were read; the result names them (`label_sets`). |
| E2 (a yes on a sample no longer a candidate) | Yes and not-yes count only current candidates' labels; the rest are `labelled_not_candidates`. |
| SF-6, E11 (`--check` writes nothing) | On a pass, `--check` writes the checked result to `--out` and says so; a missing `--out` directory is a refusal. |
| E3 (C1's other conditions untested) | A test takes each condition alone. |
| E4 (four drift fields untested) | The drift test moves each of the seven alone. |
| E5 (the seed comparison untested) | The record reader refuses a seed off the schedule before the replay sees it, so a file can't reach the replay's check; a test holds both: the reader's refusal through a file, and `Recorded` refusing a request at another seed with the same messages. |
| E6, N-1 (an overflow is never replayed) | The fixture's fake can answer a context overflow; a run with overflows replays with no disagreement. |
| E7 (counts never checked through an outcome) | A test builds an outcome from calls carrying a `parts_budget` refusal, two world `out_of_range` faults and a long overlap message, and one sums every count of hand-built outcomes. Not through a run file: no fixture reply makes those faults. |

## NIT

| Finding | Fold |
|---|---|
| E8 (the retry test hits the extra-calls path) | A test edits a retry's messages digest; the refusal names call 1. |
| E10, N-3 (fields never read) | `Rederived.scored` and `list_faults`, `Outcome.stratum` and `list_faults` removed. |
| N-2 (a round's check hard-codes T2) | Kept: a round without T2 is O182's, unbuilt; the assert says so. |
| N-4 (`score` draws as a side effect) | `main` loads, scores and draws as three steps. |
| N-5 (`SET_NAME` restates the steps and batch count) | `set_batch` reads `draws.R_AND_D` and the instrument's `max_batches`. |
| N-6 (`noqa`s, an ignore, `sheet.jsonl` unread) | The `noqa`s say why; the ignore is stage 1b's duck-typed reader, said there; the sheet is for reading beside the page, said in `write_set`. |
| N-7 (a missing run file is a traceback) | Refused. |
| N-8 (plan) | The panel page's deferral takes the exit test's last clause; §2 lists the new spawns. |
| Trust N1 (a set written half or over another) | `write_set` writes in a sibling directory and moves it in whole, never into an existing directory. |
| Trust N2 (unknown keys in calls and provenance) | Rejected (author): an extra key in a call is a difference `_differs` counts as `verdicts_disagree`; an extra provenance key feeds nothing the scorer computes. |
| Trust N3 (wall time summed in order) | `math.fsum`. |
| Trust N4 (`.pyc` from `--check`'s children) | The children run with `PYTHONDONTWRITEBYTECODE=1`. |
| Trust's `--check` note | The scorer's docstring says `--check` is a smoke test, the replay's digests and the blind order the per-call checks. |

## Evidence

The page, rebuilt, was driven in node with the save and resume handlers extracted from it, as the Trust reader's
harness did. A save with a note holding U+2028, U+0085, U+2029 and a vertical tab passed `read_labels`, and the page
resumed it. Of 19 file variants, the page refused every one `read_labels` refuses, and three more: a judge's file,
spaced JSON and CRLF line ends.

Each guard the fold added or first tested was broken and its tests run (the scorer's and the labels'); all 24 went
red: the panel's instrument and moved-tree exemptions, the lockfile and stage 1's spike tree in drift, the key's
blind order, its draw, the labels' draw, a key row's step, the set written in place, the batch bound, the judge's
labels, a label's batch, yes on non-candidates, C1 over every batch, a draw from short runs or one pipeline,
`--check` writing nothing, wall time, the replay's seed comparison and overflow answer, C1's M2 and step 5
conditions, and the budget refusals in an outcome and in the counts. The spike suite passed (762, the slow
`--check` test included), with the determinism and isolation scans and the standards and paths lints. The mini
gate did not run at 2687b6f: its SSH asked for a check only the owner can answer.
