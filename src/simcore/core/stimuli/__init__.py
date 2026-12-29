"""The SEM stimulus contract's core half (`docs/design/sem_stimuli.md`): what the world digests for its stimuli.

5a's half holds the row lanes (§5): their keys and their per-tick digests. Agent line part 1 adds what crosses the
agent channel (`wire`), the rows and the binding table's format (`schema`), the receipt map (`receipts`) and the apply
rule (`timing`). No shipped world builds a row's lane yet: only a test-only row of probe points does (O191).

It imports nothing: an agents module reaching `wire` runs this file, which no forbidden contract sees (§7.3).
"""
