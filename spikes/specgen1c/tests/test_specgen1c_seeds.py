"""The seed schedule (brief §7, "Seeds"): every allowed input maps to its own seed, and no input outside the
schedule gets one."""

from __future__ import annotations

import pytest
from specgen1c import rounds, seeds
from specgen1c.seeds import GEOMETRY, LIST, ROUND, SeedRefused, call_seed


def _every_call() -> dict[str, list[int]]:
    """Every allowed (s, role, attempt, round)'s seed, by role."""
    out: dict[str, list[int]] = {GEOMETRY: [], LIST: [], ROUND: []}
    for s in range(seeds.BASE_SEEDS):
        for role in (GEOMETRY, LIST):
            out[role] += [call_seed(s, role, attempt=a) for a in range(seeds.RETRIES + 1)]
        out[ROUND] += [call_seed(s, ROUND, round_k=k) for k in range(1, rounds.ROUNDS + 1)]
    return out


def test_the_roles_ranges_are_disjoint_and_no_two_calls_share_a_seed() -> None:
    by_role = _every_call()
    every = [seed for found in by_role.values() for seed in found]
    assert len(every) == len(set(every)) == seeds.BASE_SEEDS * (2 * (seeds.RETRIES + 1) + rounds.ROUNDS)
    assert not set(by_role[GEOMETRY]) & set(by_role[LIST])
    assert not set(by_role[GEOMETRY]) & set(by_role[ROUND])
    assert not set(by_role[LIST]) & set(by_role[ROUND])


def test_the_seeds_are_the_briefs() -> None:
    assert seeds.RETRIES == 3
    assert [call_seed(7, GEOMETRY, attempt=a) for a in range(4)] == [7, 107, 207, 307]
    assert [call_seed(7, LIST, attempt=a) for a in range(4)] == [10007, 10107, 10207, 10307]
    assert [call_seed(7, ROUND, round_k=k) for k in (1, 2, 3)] == [21007, 22007, 23007]
    assert (min(_every_call()[ROUND]), max(_every_call()[ROUND])) == (21000, 23099)


@pytest.mark.parametrize(
    ("s", "role", "attempt", "round_k", "match"),
    [
        (100, GEOMETRY, 0, None, "base seed"),
        (-1, GEOMETRY, 0, None, "base seed"),
        (True, GEOMETRY, 0, None, "base seed"),
        (1.0, GEOMETRY, 0, None, "base seed"),
        (0, "judge", 0, None, "role"),
        (0, GEOMETRY, 4, None, "attempt from 0 to 3"),
        (0, LIST, -1, None, "attempt from 0 to 3"),
        (0, LIST, False, None, "attempt from 0 to 3"),
        (0, GEOMETRY, 0, 1, "no round"),
        (0, ROUND, 0, None, "round from 1 to 3"),
        (0, ROUND, 0, 0, "round from 1 to 3"),
        (0, ROUND, 0, 4, "round from 1 to 3"),
        (0, ROUND, 1, 1, "attempt 0"),
        (0, ROUND, False, 1, "attempt 0"),
    ],
)
def test_every_input_outside_the_schedule_is_refused(
    s: object, role: str, attempt: object, round_k: object, match: str
) -> None:
    with pytest.raises(SeedRefused, match=match):
        call_seed(s, role, attempt=attempt, round_k=round_k)  # type: ignore[arg-type]
