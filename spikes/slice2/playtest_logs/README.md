# Slice 2's playtest logs, redacted

Every session log slice 2's playtests wrote, with each `say` intent's text and each spoken line's text blanked by
`slice2_server redact` (O139, O140; the AI's requests are kept, O196). The originals are off the repository;
`SHA256SUMS` here hashes the redacted copies. Replay and `metrics` were run on each original and its copy on the Mac
mini, at the commit named below: both gave the same output, and every log's replay MATCHES the recorded end.

| Log | What it is (`docs/design/reviews/slice2_build/playtests.md` and its session files) | Replays on |
|---|---|---|
| `20261217T222148.jsonl` | session 1, the owner's untuned baseline (checked 2026-12-17) | `994de1d` |
| `20261218T124656.jsonl` | session 2, the owner's re-baseline after O199's fix pass (checked 2026-12-18) | `800555b` |
| `20261218T132617.jsonl` | session 3, the owner's, with the fire-word change (checked 2026-12-18) | `6856621` |
| `20261218T150330.jsonl` | session 4, the owner's, with the heard label (checked 2026-12-18) | `e876583` |
| `20261218T200035.jsonl` | session 5, the owner's, with the puddle moved (checked 2026-12-18) | `27a19b5` |
| `20261218T202709.jsonl` | session 6, the owner's, session 5's rules replayed to reach the puddle (checked 2026-12-18) | `27a19b5` |
| `20261218T223655.jsonl` | session 7, the owner's, with the voices grounded (checked 2026-12-18) | `bda2450` |

Sessions 2 to 4 are `slice2-log-6` logs on `slice2-rules-6`; from session 5 (the puddle moved) logs are
`slice2-log-7` on `slice2-rules-7`, so today's server refuses the older ones by name: replay them on their commit.

To check one: `git worktree add <dir> <commit>`, then from `<dir>/spikes/slice2`, with a venv whose `simcore` is that
commit's (`PYTHONPATH=<dir>/src`), run `python -m slice2_server replay <log>` and `metrics <log>`.
