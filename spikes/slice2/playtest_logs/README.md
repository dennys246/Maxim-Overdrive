# Slice 2's playtest logs, redacted

Every session log slice 2's playtests wrote, with each `say` intent's text and each spoken line's text blanked by
`slice2_server redact` (O139, O140; the AI's requests are kept, O196). The originals are off the repository;
`SHA256SUMS` here hashes the redacted copies. Replay and `metrics` were run on each original and its copy on the Mac
mini, at the commit named below: both gave the same output, and every log's replay MATCHES the recorded end.

| Log | What it is (`docs/design/reviews/slice2_build/playtests.md`) | Replays on |
|---|---|---|
| `20261217T222148.jsonl` | session 1, the owner's untuned baseline (checked 2026-12-17) | `994de1d` |

To check one: `git worktree add <dir> <commit>`, then from `<dir>/spikes/slice2`, with a venv whose `simcore` is that
commit's (`PYTHONPATH=<dir>/src`), run `python -m slice2_server replay <log>` and `metrics <log>`.
