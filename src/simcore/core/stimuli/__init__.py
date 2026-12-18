"""The SEM stimulus contract's core half (`docs/design/sem_stimuli.md`): what the world digests for its stimuli.

5a's half holds the row lanes (§5): their keys and their per-tick digests. The rows, frames and bindings that fill
them land with the agent line; until then only a test-only row of probe points builds a lane (O191).
"""
