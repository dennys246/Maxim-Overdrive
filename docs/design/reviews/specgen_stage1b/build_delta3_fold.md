# Stage 1b build, delta round 3 fold: the author's account

Delta round 3 read 15f2f80..59d2dae with the two lenses the delta 2 fold touched, Executor and Trust
(`build_delta3_executor.md`, `build_delta3_trust.md`); the fold changed nothing at the feedback boundary or in the
architecture. Both readers set every delta 2 finding of their lens to fixed. **Every status below is the author's
proposal** (O25).

## How fixes were checked

Each code fold has a test, and each new guard was proven by deletion on the mini, with caches removed and bytecode
writing off (the list and results are in the fold commit). The package's tests pass.

| Id | Kind | Fold | Proposed |
|---|---|---|---|
| TF1 | SHOULD-FIX | `prompts.read_test_prompts` refuses a missing or unreadable path (a mistyped `--test-prompts`, a directory) as `FileRefused` naming the file; tested | fixed |
| N1, TF3 | NIT | `strict.read_jsonl` holds numbers as the wire's strict JSON does: integers below 2**53 and finite reals, through `parse_int` and `parse_float`, so every reader inherits it, `_check_attempt`'s `wall_s` included (a 401-digit integer was an `OverflowError`); `labels._key_row`'s own bound from delta 2 (TE3) is left to the reader, its one owner, since no file can reach it now. The docstring now says what it holds and what it doesn't (nesting depth and lone surrogates, which no reader turns into a verdict); tested | fixed |
| N2 | NIT | The page's boundary row has 2**53 as its only out-of-range value | fixed |
| TF2 | NIT | `runset._check_prompts` reads stage 1's pool outside the `try`, so only `run_ids`' refusal of the file's kind or iteration is reported as the file's fault. Structural: no test can damage stage 1's hashed pool, which `protocol.check_frozen` refuses first | fixed |
| TF4 | NIT | `freeze.read_manifest` refuses a manifest that isn't readable UTF-8 as `FreezeRefused`; tested | fixed |
