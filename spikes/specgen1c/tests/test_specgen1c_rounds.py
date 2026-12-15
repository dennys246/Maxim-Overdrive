"""The round's replacement rule and the scored object (brief §5, T3), including the two failure scenarios the review
raised: a fault count summed across step 5 and the list, and an M2 flag traded for another."""

from __future__ import annotations

from dataclasses import replace

import pytest
from hypothesis import given
from hypothesis import strategies as st
from specgen1b.outcomes import Outcome
from specgen1b.records import SampleKey
from specgen1c.rounds import (
    DONE,
    FAILED_M1,
    KEPT,
    LIST_REFUSED,
    NOT_KEPT,
    UNREAD,
    Loop,
    RoundReply,
    Standing,
    ended,
    outcome,
    replaces,
    run_rounds,
)

CLEAN = Standing(True, frozenset(), 0, 0)
# Stage 1b's outcome of one sample; only the fields its C1 rule reads change below (build round 1, Architecture N3).
_OUTCOME = Outcome(
    key=SampleKey("a" * 64, "R", "B3", "p1", 0), stratum="possible", family=None, seen=None, klass="accepted",
    code=None, m1_pass=True, degenerate=False, s2_codes=(), step5_faults=0, components=1, com_over_base=False,
    attempts=1, scored_disagrees=False, tokens=0, wall_s=0.0,
)  # fmt: skip


def _c1(s: Standing) -> bool:
    """Stage 1b's C1 candidate rule (``Outcome.c1_candidate``) on a standing: M2's flags are its ``degenerate``."""
    return replace(_OUTCOME, m1_pass=s.m1_pass, degenerate=bool(s.m2_flags), step5_faults=s.step5_faults).c1_candidate


def _s(m1: bool = True, flags: tuple[str, ...] = (), step5: int = 0, lists: int = 0) -> Standing:
    return Standing(m1, frozenset(flags), step5, lists)


def _rev(s: Standing) -> RoundReply:
    return RoundReply("revision", s)


def test_a_revision_that_trades_a_step_5_fault_for_a_list_fault_is_not_kept() -> None:
    """Review scenario 1: summed, 1 + 0 and 0 + 1 tie and the revision would be kept with a part gone missing."""
    current, revision = _s(step5=1, lists=0), _s(step5=0, lists=1)
    assert not replaces(current, revision)
    assert not replaces(revision, current)  # and the other way round


def test_a_revision_that_trades_one_m2_flag_for_another_is_not_kept() -> None:
    """Review scenario 2: counted, one flag for one flag ties and the regression would be kept."""
    assert not replaces(_s(flags=("one_primitive",)), _s(flags=("one_material",)))
    assert replaces(_s(flags=("one_primitive", "one_material")), _s(flags=("one_material",)))


@pytest.mark.parametrize(
    ("current", "revision", "kept"),
    [
        (_s(step5=2, lists=1), _s(step5=1, lists=1), True),
        (_s(step5=2, lists=1), _s(step5=2, lists=1), True),  # no worse on every count: kept (it may look better)
        (_s(step5=0, lists=0), _s(step5=1, lists=0), False),
        (_s(step5=0, lists=0), _s(step5=0, lists=1), False),
        (_s(), _s(m1=False), False),
        (_s(), _s(flags=("one_primitive",)), False),
    ],
)
def test_each_count_is_compared_on_its_own(current: Standing, revision: Standing, kept: bool) -> None:
    assert replaces(current, revision) is kept


def test_outcomes_and_the_scored_object() -> None:
    better = _s(step5=0)
    loop = run_rounds(_s(step5=2), [_rev(_s(m1=False)), _rev(_s(step5=3)), _rev(better)])
    assert loop.outcomes == (FAILED_M1, NOT_KEPT, KEPT)
    assert (loop.scored, loop.standing) == (3, better)
    assert run_rounds(_s(step5=2), [_rev(_s(step5=1)), RoundReply(DONE)]).scored == 1
    assert run_rounds(_s(step5=2), [RoundReply(UNREAD)]) == Loop((UNREAD,), 0, _s(step5=2))
    assert outcome(CLEAN, RoundReply(DONE)) == DONE


def test_the_loop_ends_at_done_an_unread_reply_or_the_third_round_and_refuses_more() -> None:
    assert not ended([])
    assert not ended([KEPT, NOT_KEPT])
    assert ended([KEPT, NOT_KEPT, FAILED_M1])
    assert ended([DONE])
    assert ended([KEPT, UNREAD])
    with pytest.raises(ValueError, match="after the loop ended"):
        run_rounds(CLEAN, [RoundReply(DONE), _rev(CLEAN)])
    with pytest.raises(ValueError, match="after the loop ended"):
        run_rounds(CLEAN, [_rev(CLEAN)] * 4)


def test_the_loop_runs_only_on_an_object_that_passed_m1() -> None:
    with pytest.raises(ValueError, match="passed M1"):
        run_rounds(_s(m1=False), [])


def test_a_revision_whose_list_is_refused_is_not_kept_and_the_loop_goes_on() -> None:
    """O165: under T2 a round may revise the list; a refused list ends nothing, and the object stays as it was."""
    start = _s(step5=2)
    loop = run_rounds(start, [RoundReply(LIST_REFUSED), _rev(_s(step5=1))])
    assert loop == Loop((LIST_REFUSED, KEPT), 2, _s(step5=1))
    assert not ended([LIST_REFUSED])
    assert run_rounds(start, [RoundReply(LIST_REFUSED)] * 3) == Loop((LIST_REFUSED,) * 3, 0, start)


@pytest.mark.parametrize(
    ("kind", "standing"), [("revision", None), ("done", CLEAN), (LIST_REFUSED, CLEAN), ("maybe", None)]
)
def test_a_round_reply_is_done_unread_or_a_revision_with_its_standing(kind: str, standing: Standing | None) -> None:
    with pytest.raises(ValueError, match="round reply"):
        RoundReply(kind, standing)


_FLAGS = st.frozensets(st.sampled_from(["a", "b", "c"]))
_STANDING = st.builds(Standing, st.booleans(), _FLAGS, st.integers(0, 4), st.integers(0, 4))
_REPLY = st.one_of(
    st.just(RoundReply(DONE)),
    st.just(RoundReply(UNREAD)),
    st.builds(RoundReply, st.just(LIST_REFUSED)),  # built per draw, so a broken reply fails a test, not collection
    _STANDING.map(lambda s: RoundReply("revision", s)),
)


@given(
    st.builds(Standing, st.just(True), _FLAGS, st.integers(0, 4), st.integers(0, 4)),
    st.lists(_REPLY, max_size=3),
)
def test_the_loop_never_lowers_m1_or_a_c1_candidate_nor_raises_any_count(
    start: Standing, replies: list[RoundReply]
) -> None:
    usable = []
    for r in replies:  # a reply after the loop's end is never sent
        usable.append(r)
        if r.kind != "revision":
            break
    end = run_rounds(start, usable).standing
    assert end.m1_pass
    assert end.m2_flags <= start.m2_flags
    assert end.step5_faults <= start.step5_faults
    assert end.list_faults <= start.list_faults
    assert _c1(end) or not _c1(start)
