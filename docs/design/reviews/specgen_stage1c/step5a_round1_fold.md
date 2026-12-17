# Stage 1c step 5a, round 1: fold

Round 1 read step 5a at 9f2fb0b, each reader on an export of its own. There were three readers: Executor,
Architecture with Wire integrity, and Trust boundary with Determinism and replay. Their reports are
`step5a_round1_<lens>.md`. They found 0 BLOCKER, 17 SHOULD-FIX and 12 NIT, several of them the same finding seen
from two lenses. The mini gate passed 9f2fb0b before the fold.

**Two corrections come first.** The commit and the plan said 5a closed F1 and O164. Both were overstated.
- **F1 was not closed** (AW-1). `parsed_files` keyed each file by its bare name, so stage 1b's `instrument.yaml`
  overwrote stage 1c's, and a header named 8 files for 9 parsed. The test checked names, not hashes.
- **O164 was closed only per invocation** (AW-4, Exec SF3). After `--resume` the summary counted only the samples
  made since, and the count per step was never the runner's to make.

My commit also said 13 of 13 mutants were red. The readers then found 4 survivors of their own: Exec M3, M8 and M10,
and AW's missing truncated-reply comparison. After the fold, 28 mutants (the 13 earlier, those survivors, and one for
each new guard) all go red. The run is `<scratchpad>/mut5/mut.py`, each file restored byte for byte.

The status column is the author's proposal; the delta reader sets each final status from the tree.

| Finding | What was wrong | Fold | Proposed status |
|---|---|---|---|
| AW-1 | the files map keyed by bare name: one instrument's hash lost | keyed by path from the repo root; test compares both instruments' hashes | fixed |
| AW-2 | a hosted arm passed the reader, then crashed after `/props` | the reader refuses a hosted arm (brief §7: R&D is local) | fixed |
| AW-3, Exec SF6 | batches and the panel leave out `impossible`; brief §7 says "the 150-prompt dev pool" | docstring now says it waits on the owner's ruling; no batch runs before it | open: owner |
| AW-4, Exec SF3 | the summary after a resume was partial; plan overclaimed O164 | `run` returns every sample in the file; plan says O164 per run, per step deferred to the scorer | fixed |
| AW-5, Exec SF7 | step `panel` contradicted plan §3 (16) and the records docstring; no stage order for the panel page | plan §3 (16) and the docstring updated; a panel run names `--step`, recorded as `for_step`. Brief §9 still says "step or `final`" | fixed in plan and code; brief: owner |
| AW-6, TD-4, Exec N | `max_batches` read, never enforced; two steps can share a k | deferred to the 5b scorer, which reads every run of a step (plan step 5 lists it) | deferred (5b) |
| AW-7 | the loop counted `seeds.RETRIES`, not `inst.retries` | `alone.Setting` refuses an instrument whose retries differ | fixed |
| AW-8 | a T2 setting without T3 names a placeholder view | not changed: `t2.Setting.view` is required by #151's design; the mechanisms leave it out | rejected (author's reason) |
| AW-9, TD-5 | `--weights-sha256` not shape-checked | refused unless 64 hex digits | fixed |
| AW-10 | the decoding check written twice | `request.check_decoding` is the one check; the reader wraps it | fixed |
| Exec SF1, TD-7 | a line torn by a kill blocked every resume | resume drops bytes after the last newline and says how many | fixed |
| Exec SF2 | a sample was checked only after the whole batch | each sample is checked before it is appended | fixed |
| Exec SF4 | no script had a scored attempt before the last | `[OVERLAP, UNREAD, UNREAD, UNREAD]` added; M3 red | fixed |
| Exec SF5 | the per-stratum fill was untested (seed 4000 draws glass anyway) | test over seeds 4000 to 4009, one owner prompt, four places; M8 red | fixed |
| AW (alone gap) | every script ended `stop` | a truncated script added | fixed |
| TD-1 | resume kept a sample outside the draw | refused | fixed |
| TD-2, Exec N | a list or mapping `arm`/`model` raised `TypeError` | typed before the membership test | fixed |
| TD-3 | `http://[::1` raised `ValueError` outside the guard | `urlsplit` inside the guard | fixed |
| TD-6 | `seeds: [false, true, 2]` passed the redraw | compared as JSON, where `false` isn't 0 | fixed |
| TD-8 | `http://a b:80` passed, then failed as the server | an endpoint with whitespace or a control character is refused | fixed |
| TD-9 | file hashes are a second read, not the parsed bytes | not changed: the window is one process's start-up; the 5b scorer compares a step's headers | rejected (author's reason) |
| Exec N (flush) | `out.flush()` untested | not changed: only a kill shows it | rejected (author's reason) |

## Delta 1: statuses and the second fold

The delta reader (`step5a_delta1.md`) read the tree at 96bdf08 and set the statuses: 17 rows `fixed`; AW-6/TD-4
`deferred` to the 5b scorer; AW-8 and the flush rejection accepted; TD-9's rejection accepted on its first reason
only (the start-up window), not on "the scorer compares headers"; AW-3 and AW-5 wait on the owner. On AW-5 the reader
noted that plan §3 (16), ruled as written by O164, was edited without a ruling, so the owner's ruling covers that edit
as well as brief §9.

**A correction:** my fold claimed each new guard's mutant went red. The delta reader's N3 mutant (the pre-write
mechanisms check removed) stayed green, so that claim was false.

The delta found 2 SHOULD-FIX and 4 NIT, folded in the next commit (author's proposed statuses):

| Finding | What was wrong | Fold | Proposed status |
|---|---|---|---|
| N1 | `cut_tail` rewrote the whole file (a kill mid-repair lost every sample) and ran before the header check | the header is checked first, then `os.truncate`; test: another run's torn file stays byte for byte | fixed |
| N2 | a cut-off header emptied the file | refused, the file untouched, the message says why | fixed |
| N3 | the pre-write mechanisms check was unguarded | test: a well-formed list-only sample on step P's pipeline is refused by it alone | fixed |
| N4 | `for_step` is in neither the file name nor the key: a second panel run of one pipeline is refused, or under another `--out` duplicates keys | not changed: a pipeline's panel samples are one set whatever step shows them, so one file per pipeline is the intended outcome; with AW-5 for the owner | open: owner |
| N5 | a resumed sample whose prompt block was edited was kept | compared with `records.prompt_record` of the draw's row | fixed |
| N6 | `instrument.yaml` implied `max_batches` is enforced | the comment names the 5b scorer | fixed |

After this fold 31 mutants are red (the 28, N1, N3, N5; N2's went red once its test checked the message: without the
branch the header is still refused untouched, only the reason was lost).

## The owner's rulings (O187)

The owner ruled both open items as recommended (O187, 2026-12-16; its review then changed the batch
draw, O187 (3)). Statuses set by the author after the owner's
ruling, marked as the author's:

| Finding | Ruling | Status (author's, after O187) |
|---|---|---|
| AW-3, Exec SF6 | batches leave out `impossible`; brief §7 now says the dev pool's possible strata | fixed |
| AW-5, Exec SF7 | step `panel` stands; brief §9's key reads "step, `final` or `panel`"; plan §3 (16)'s edit approved | fixed |
| N4 | one panel file per pipeline is the intended outcome; the runner refuses a second panel run into one directory (tested) | deferred: the refusal across directories, to step 5b's scorer (a key two run files hold; plan step 5, deferred) |

O187 (3) also retires AW-6/TD-4 above: batches are numbered within their step, so no k is in two steps, and
`draws.batch` refuses a batch beyond `max_batches` (tested), so the scorer no longer holds it.
