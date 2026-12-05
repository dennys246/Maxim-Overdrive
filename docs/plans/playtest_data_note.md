# Where playtest data lives: a decision for the owner

**What this is.** The planning brief for step 6 (2026-12-04) asked for a proposal on where playtest data should live
durably, "as a decision for me, not a ruling". The planning PR left it out of scope, so this note carries it on its
own branch. It proposes and recommends; it rules nothing. The owner's decision, once made, is recorded as a decision
record by whichever step carries it out, and this note gains a line pointing at it.

## 1. The problem

The slice verdict (`docs/plans/vertical_slice_verdict.md`, "The three playtests on the current rules") rests on three
replays, each "replay MATCHES the recorded end": sessions 2, 3 and 4 (`20261124T211433.jsonl`, `20261124T231031.jsonl`,
`20261203T163328.jsonl`). Those logs exist in one place: the Mac mini's `~/overdrive-gate/slice-playtest-logs/`, with a
`SHA256SUMS`. `spikes/slice/sessions/`, where the server writes them, is gitignored (`spikes/slice/.gitignore`). One
disk failure, or one cleanup by a session that didn't know, and the verdict's evidence can no longer be rerun. The
same will hold for every later playtest unless a home is chosen now.

## 2. What the files are (measured 2026-12-04, read-only on the mini)

- Six slice logs, 1.2 MB on disk and about 100 KB gzipped together. All six pass `shasum -c SHA256SUMS`.
- By file: `20261124T102756` 158 KB, 1,448 lines; `T211214` 27 KB, 125; `T211433` 142 KB, 1,345; `T212542` 258 KB,
  2,286; `T231031` 409 KB, 4,094; `20261203T163328` 233 KB, 2,243.
- What a log holds (read from the code at `ff80d15`, `spikes/slice/slice_server/`): a `meta` first line (the layout and
  rules versions, the grid, the engine's cadence and the data files played on, whose only address is the loopback
  model host); one line per tick with its intents; the vendor's lines (`npc_line`: text, source, latency, whether it
  was a reply); stats; join, leave and end records with the final digest.
- **The owner's typed speech is in them.** A `say` intent carries its text, up to 200 characters
  (`intents.py::MAX_SAY`). Lines containing `say` per file: 1, 0, 0, 3, 14, 11. That count is a grep, not an exact
  count of utterances. The vendor's lines are LLM output whose prompts include the player's words (`voice.py`'s
  docstring), so they can quote that speech too.

**Size decides nothing.** Committing them, a release asset and Git LFS are all cheap at 1.2 MB, and the repo already
holds 78 MB of research data (`docs/design/research/person_reid_probe/`). **Privacy decides it.** The repo and CI's
logs are public, and the design already treats speech as private by default: bug reports redact `speak` text,
keeping lengths (`docs/design/boundaries.md` §6.2).

## 3. Whether redaction would break the replays (read from the code, not run)

It wouldn't, by construction, but no redacted file has been replayed yet:
- `Sim._take` returns at once for a `Say`: "words reach the vendor's voice on the server, never the simulation"
  (`sim.py`). `Sim.digest` hashes cells, body, command, heat, the vendor's numbers, fires and sources, never text.
- Vendor lines are telemetry; replay ignores them (`server.py::_send_line`).
- The metrics read only a line's source, latency, queue time and reply flag, and count `Say` intents
  (`metrics.py::line_numbers`, `said`), never their text.
- The parser refuses an empty or over-long `say` (`intents.py`), so a redaction must keep each text non-empty and
  within 200 characters: the same length of one placeholder character satisfies both and keeps lengths, as §6.2 does.

So replacing each `say` text and each `npc_line` text with a same-length placeholder should leave every replay
verdict and every number in the verdict unchanged. The step that redacts would prove it: replay and `metrics` on each
file before and after, identical output, run on the mini.

## 4. The options

| Option | Durable? | Private? | Verdict rerunnable by anyone? | Cost |
|---|---|---|---|---|
| A. Commit as they are | yes (git) | no: speech public forever | yes | one small PR |
| B. Commit redacted copies; originals kept private | yes | yes | yes, all three matches and every number | a redaction script with a before/after test; a second, private copy |
| C. A private store (a private repo, or a restricted release asset) | yes, if backed up | yes | only for those with access | a second store to keep and gate |
| D. Leave on the mini, plus one off-machine backup | yes, if the backup is kept | yes | no: only from the mini or the backup | a habit, not a check |

Two more things hold whatever is chosen:
- **Replay needs the code too.** Session 1 replays only on `a147467`, sessions 2 to 4 on `6e105cc` (the verdict).
  Git keeps those commits, and nothing should force-move them; a stored log names the commit it replays on.
- **The rule goes forward.** Step 5b's playtests and later ones will produce more. The choice should say where new
  logs go when a session ends, and who copies them, so the next verdict doesn't depend on one disk.

## 5. Recommendation

**B**, for these reasons. The verdict's evidence becomes durable and checkable by anyone reading the public repo,
while the owner's words stay out of it. It matches the design's own default for bug reports (§6.2), and the code shows
that redaction can't change a replay. Its cost is one script and one test, which the save format will want anyway when
5a's intent log redacts `speak` (boundaries §6.2). A against B: A is cheaper, but it publishes the owner's speech for
good, and a public commit can't be taken back. C and D keep the evidence private but leave it unreadable to anyone
checking the verdict, and D has no check at all.

If B is chosen, the step that does it: writes the redaction as a slice-server command beside `replay` and `metrics`;
commits the redacted logs with their own `SHA256SUMS` and the commit each replays on; keeps the originals on the mini
plus one off-machine copy the owner names; and adds a line to `spikes/slice/README.md` saying where a session's log
goes when it ends. Which step that is, and the decision record's id, are for the owner or the planning session to
assign; this note reserves no ids.

**The owner decides:** A, B, C or D, and if B or C, where the private originals live.
