# Slice week 4: the pre-push review

**Scope:** `phase1/slice-week4` against main (`git diff origin/main...HEAD`), at `24a63f3`. That covers the slice's
code changes (`spikes/slice/`: the echo and drag orbit, Overdrive while held, the vendor answering the player, and
cooling made readable), their tests, the playtest notes, the verdict note and the roadmap's rows 5b and 10.

**Lenses** (step 5's brief): Executor, Architecture, Wire integrity, and Client and rendering, since `main.gd`
changed. Charter: `docs/code_review.md`. Each lens is an independent reader, and the reports are kept verbatim
beside this file.

**The stop rule**, written before round 1 and binding on it:
- Every BLOCKER and SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call, fixed in a fold or left. Either way it is recorded here with its reviewer's trigger.
  It becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## Round 1 (at `12d3159`)

Four reports, kept verbatim beside this file: `round1_executor.md`, `round1_architecture.md`,
`round1_wire_integrity.md` and `round1_client_rendering.md`. The text is each reviewer's own hand-back, extracted
from the transcript without retyping. One substitution was made: a scratchpad path in the Wire integrity report is
written `<scratchpad>`, because the repository is public. No BLOCKER. SHOULD-FIX: Executor 2, Architecture 6, Wire
integrity 3, Client and rendering 1, with overlaps (the third wall-clock test; the unbounded answer queue). Every
status is `open` until a reviewer reads the folds.

## The folds (author's account; the delta round sets each status)

Owner's rulings before folding (2026-12-03): fold Wire S2 (over the earlier "leave it a finding"), fold the answer
queue as one answer in flight, fix B47 now, file the owner-only ruling as O112. main moved and was merged first
(`8576387`, Architecture N10).

| Finding | What the fold did | Where |
|---|---|---|
| Executor S2, Architecture S3 (B47) | Server takes a clock and can start after the hello; every slice test runs at test pacing, held by `conftest.py::_no_real_pacing`; B47's record says the slice's part landed | `cb590b3`; B47 record |
| Wire S2 | `client` joined and left records; metrics count only the player's ticks | `81b2d5d` |
| Wire S1 | `RULES_VERSION` in the log header; a mismatch says why, worded per case | `0ec66be` |
| Wire S3, Executor N3, Architecture N14 | One answer in flight; `said` counted beside the answers | `ab0da78` |
| Executor S1, N6, N7, Architecture N15 | Tests of an answer's state, facts and log record; an answer is told the temperature now | `ab0da78` |
| Client S1, N1, N3, N4; Wire N5; Architecture N11 | Steam from `heat.boiling_w`; tick from `welcome`; cues stop on disconnect; answers shown as answers; two comments corrected | `6e105cc` |
| Architecture S1 | Row 5b separates the owner's idea from the note's unruled recommendations | `docs/roadmap.md` |
| Architecture S2 | The verdict names the vendor change after session 2 | verdict |
| Architecture S4, Executor N4 | Coverage measured again at `6e105cc` | verdict, row 10 |
| Architecture S5 | Records written before the delta round: lesson 46, O112, B47's update; B58 to B60 released unused | records |
| Architecture S6 | The four remaining findings are in row 5b, with its design session as owner and trigger | `docs/roadmap.md` |
| Executor N5 | The three logs' SHA-256 in `session4.md` | notes |
| Wire N4 | Plan §3.5 and §3.7 describe the answer, the join and leave records and the rules header | plan |
| Architecture N7, N8, N9 | The research note's frozen-type cost, inference and nearest Maxim plan corrected | note |
| Architecture N13 | The verdict names the commit its replays ran on | verdict |

**NITs left, with their reviewer's trigger:** Client N2 and Architecture N12 (the echo shows before the server accepts
a line; the 200-character limit is a copy of `MAX_SAY`): when the slice's wire moves into `simcore.protocol`, where
`welcome` can carry the limit.

## Delta round (at `9ab36e4`, the folds' diff `8576387..9ab36e4`)

Two readers, reports verbatim beside this file: `delta_executor_wire.md` and `delta_architecture_client.md`. Each set
the round-1 statuses from the tree: every round-1 finding is `fixed`, except Architecture N12 and Client N2, `deferred`
(trigger: the slice's wire moves into `simcore.protocol`, where `welcome` can carry `MAX_SAY`). No BLOCKER.

**Folded under the stop rule, with no further round** (author's account; no reviewer read these folds):

| Finding | What the fold did | Where |
|---|---|---|
| Executor-Wire S1 | The guard refuses only the real pacing on the wall clock; tests of the default pacing (fake clock) and of `serve`'s default start (a real client). The reviewer's m1 and m12 each turn one red | `12c0a8d` |
| Executor-Wire S2 | The counted window is clamped to the log's ticks; red first (the new test reproduced the `IndexError`) | `12c0a8d` |
| Architecture-Client S-1 | Lesson 46, the verdict and `session4.md` say what the prompt did carry: `warn`'s "you can't put it out", with no cause and no record of what the body did | records, verdict, notes |
| Executor-Wire N3 | A crashed or cut-off log says so before naming rules (tested) | `12c0a8d` |
| Executor-Wire N4, Architecture-Client N-2 | `Voice.merged` removed | `12c0a8d` |
| Executor-Wire N5 | `serve`'s docstring says it waits for a player even with `ticks` set | `12c0a8d` |
| Architecture-Client N-3 | The puddle label is hidden on disconnect | client |
| Architecture-Client N-6 | The verdict's "the plan (§3.5)" now reads "the plan first", since §3.5 describes the answering vendor | verdict |
| Architecture-Client N-7 | `fire_model.md:232` | note |

**NITs left, with their reviewer's trigger:**
- Executor-Wire N1 (a rejoin counts the gap as play): when a session's log has more than one `joined` record.
- Executor-Wire N2 (intents applied at the leave tick fall outside the window; lines and stats aren't windowed):
  when a metrics number is read for a session whose player left before the end.
- Architecture-Client N-1: held by Executor-Wire S1's fold (`serve`'s default is now tested).
- Architecture-Client N-4 (the new steam condition has never been seen in a drawn frame): the next playtest, slice
  2's first.
- Architecture-Client N-5 (the client needs `boiling_w` while `WIRE_VERSION` stays `slice-0`): the slice's wire moves
  into `simcore.protocol`.
- Architecture-Client N-6, the plan edits outside "state only": the author's call, kept; they describe the slice as it
  now runs and were asked for by Wire N4.
