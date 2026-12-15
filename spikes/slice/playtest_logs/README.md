# Slice 1's playtest logs, redacted

Every session log slice 1's playtests wrote, with each `say` intent's text and each vendor line's text blanked by
`slice_server redact` (O139, O140; `docs/plans/playtest_data_note.md` §5). The originals are off the repository;
`SHA256SUMS` here hashes the redacted copies. Replay and `metrics` were run on each original and its copy on the
Mac mini, at the commit named below, on 2026-12-13: both gave the same output, and every log's replay MATCHES the
recorded end.

| Log | What it is (`docs/design/reviews/slice_week4/playtests.md`) | Replays on |
|---|---|---|
| `20261124T102756.jsonl` | session 1, before the Overdrive rule change | `a147467` |
| `20261124T211214.jsonl` | a second server with no player, not a playtest | `6e105cc` |
| `20261124T211433.jsonl` | session 2 | `6e105cc` |
| `20261124T212542.jsonl` | the check run, directed, not a playtest | `6e105cc` |
| `20261124T231031.jsonl` | session 3 | `6e105cc` |
| `20261203T163328.jsonl` | session 4 | `6e105cc` |

To check one: `git worktree add <dir> <commit>`, then from `<dir>/spikes/slice`, with a venv whose `simcore` is that
commit's (`PYTHONPATH=<dir>/src`), run `python -m slice_server replay <log>` and `metrics <log>`.
