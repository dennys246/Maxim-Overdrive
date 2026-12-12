"""The seed schedule (brief §7, "Seeds"): every call a sample makes takes a seed from its base seed ``s``, the call's
role, its attempt and its round, and no two calls of one sample can share one.

- **geometry:** ``s``, plus ``100 * attempt`` on a retry: stage 1's ``protocol.retry_seed``, unchanged;
- **list** (the parts list, T2): ``10000 + s``, plus ``100 * attempt`` on a retry;
- **round** k (T3, never retried): ``20000 + 1000 * k + s``.

With ``s`` < 100, attempts up to stage 1b's retries (3) and rounds 1 to 3 (brief §5), the three roles' seeds lie in
0 to 399, 10000 to 10399 and 21000 to 23099. Anything outside those inputs is refused, never wrapped, so the ranges stay
disjoint (the test enumerates every allowed input).
"""

from __future__ import annotations

import protocol  # stage 1's, read-only
from specgen1b.instrument import load_instrument

from specgen1c.rounds import ROUNDS

GEOMETRY, LIST, ROUND = "geometry", "list", "round"
SCHEDULE = (LIST, GEOMETRY, ROUND)  # the roles, in the order a sample's calls run (brief §4, §5)
ROLES = SCHEDULE
BASE_SEEDS = 100  # s < 100 (brief §7)
LIST_OFFSET = 10_000
ROUND_OFFSET, ROUND_STRIDE = 20_000, 1_000
RETRIES = load_instrument().retries  # stage 1b's loop rules (brief §4: the list call retries up to 3 times)


class SeedRefused(ValueError):
    """A (base seed, role, attempt, round) outside the schedule: a bug in the caller, never a seed."""


def _whole(v: object, lo: int, hi: int) -> bool:
    return type(v) is int and lo <= v <= hi


def call_seed(s: int, role: str, *, attempt: int = 0, round_k: int | None = None) -> int:
    """The seed of one call. A geometry or list call names its attempt (0 to the retries) and no round; a round call
    names its round (1 to 3) and attempt 0, since a round is never retried."""
    if not _whole(s, 0, BASE_SEEDS - 1):
        raise SeedRefused(f"a base seed is a whole number from 0 to {BASE_SEEDS - 1}, not {s!r}")
    if role not in ROLES:
        raise SeedRefused(f"a call's role is one of {list(ROLES)}, not {role!r}")
    if role == ROUND:
        if not _whole(round_k, 1, ROUNDS) or attempt != 0 or type(attempt) is not int:
            raise SeedRefused(
                f"a round call names a round from 1 to {ROUNDS} and attempt 0, not {round_k!r}, {attempt!r}"
            )
        assert round_k is not None
        return ROUND_OFFSET + ROUND_STRIDE * round_k + s
    if round_k is not None or not _whole(attempt, 0, RETRIES):
        raise SeedRefused(
            f"a {role} call names an attempt from 0 to {RETRIES} and no round, not {attempt!r}, {round_k!r}"
        )
    seed = protocol.retry_seed(attempt, s)
    return seed if role == GEOMETRY else LIST_OFFSET + seed
