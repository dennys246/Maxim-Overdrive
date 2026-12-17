"""Row lanes (`sem_stimuli.md` §5) and the intent log's lane chains (`sim_core.md` §14), the SEM 5a half (O191).

A test-only row of probe points (`tests/_rows.py`) gives 5a's lanes something to digest: shipped worlds build none.
The plants are checklist "Step 5a"'s: a reduction moved by one quantum under an unchanged `derivation_version` makes the
replay inexact while every world digest stays equal, naming the tick from `lanes` and the lane from `lane_chains`; a
bumped `derivation_version` is reported by lane name; a producer two hops upstream changes the key; an added row
stays green.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import pytest

from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.lanes import LaneKey, Site, check_rows, lane_digest, lane_key
from simcore.host.intent_log import encode_line, read_log
from simcore.host.lane_chains import INTERVAL, NO_LANES, Chains, LaneLine
from simcore.host.recorder import tick_line_bytes
from simcore.host.replay import replay
from tests._log import ENVIRONMENT, Tape, recorder, run, session, start
from tests._rows import ProbeRow

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "formats" / "v1" / "lane_chains.json"
TICKS = INTERVAL + 5  # past the second lane_chains line: ticks 1 and 101 carry them


def _recorded(rows, ticks=TICKS) -> str:
    tape = Tape()
    run(recorder(start(rows=rows), tape), ticks, session())
    return tape.text


def _lines(text: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in text.splitlines()]


# -- the key -----------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class _Law:
    name: str
    version: int
    reads: tuple[str, ...]
    writes: tuple[str, ...]


def test_a_lanes_producers_are_every_law_upstream_of_its_reads():
    """A3-S5: a producer two hops upstream, bumped alone, changes the key; a law downstream or aside doesn't."""
    laws = (
        _Law("near", 1, ("material",), ("temperature",)),
        _Law("far", 1, (), ("material",)),  # writes what `near` reads: two hops from the row
        _Law("aside", 1, ("temperature",), ("integrity",)),  # reads the row's field, writes elsewhere
    )
    row = ProbeRow()
    key = lane_key(row, laws)  # type: ignore[arg-type]  # the key reads only name, version, reads and writes
    assert key == LaneKey("probe", 0, (("far", 1), ("near", 1)))
    bumped = (laws[0], replace(laws[1], version=2), laws[2])
    assert lane_key(row, bumped).producers == (("far", 2), ("near", 1))  # type: ignore[arg-type]
    assert lane_key(row, (laws[0], laws[1], replace(laws[2], version=9))) == key  # type: ignore[arg-type]


def test_the_shipped_world_builds_no_lane_and_a_probe_row_is_keyed_on_the_laws_upstream():
    assert start().lanes == ()
    assert start(rows=(ProbeRow(),)).lanes == (LaneKey("probe", 0, (("heat", 1),)),)


@pytest.mark.parametrize(
    ("rows", "match"),
    [
        ((ProbeRow(), ProbeRow()), "each row once"),
        ((ProbeRow(name="a:b"),), "a row's name"),
        ((ProbeRow(derivation_version=-1),), "positive, finite quantum"),
        ((ProbeRow(quantum=0.0),), "positive, finite quantum"),
        ((ProbeRow(quantum=math.inf),), "positive, finite quantum"),
        ((ProbeRow(reads=("pressure",)),), "which no field is"),
        ((ProbeRow(sites=(Site("a", (1.0, 1.0, 1.0)), Site("a", (2.0, 1.0, 1.0)))),), "repeats a site key"),
    ],
)
def test_a_world_refuses_rows_it_cant_be_built_with(rows, match):
    with pytest.raises((ValueError, Refused), match=match):
        check_rows(rows)
    with pytest.raises((ValueError, Refused), match=match):
        start(rows=rows)


# -- the digest --------------------------------------------------------------------------------------------------------


def test_a_lane_digests_its_sites_in_key_order_as_quanta_ties_to_even():
    row = ProbeRow(sites=(Site("b", (0.0, 0.0, 0.0)), Site("a", (0.0, 0.0, 0.0))), quantum=0.5)
    by_hand = b"".join(
        len(key).to_bytes(8, "little") + key + index.to_bytes(8, "little") + count.to_bytes(8, "little", signed=True)
        for key, index, count in ((b"a", 1, -2), (b"b", 0, 2))  # -1.0 and 1.25 (a tie: 2.5 rounds to 2)
    )
    assert lane_digest(row, (1.25, -1.0)) == hashlib.sha256(by_hand).digest()
    assert lane_digest(row, (1.25, -1.0)) == lane_digest(row, (1.24, -0.9))  # the same quanta
    assert lane_digest(row, (1.25, -1.0)) != lane_digest(row, (1.26, -1.0))  # past the tie: 3


@pytest.mark.parametrize(("values", "match"), [((1.0,), "gave 1 values for 2 sites"), ((1.0, math.nan), "finite")])
def test_a_lane_refuses_values_it_cant_digest(values, match):
    with pytest.raises(ValueError, match=match):
        lane_digest(ProbeRow(), values)


def test_a_lane_is_digested_every_tick_before_physics_quiet_ticks_included():
    """§4.1's step 4 comes before step 6: a physics tick's lane is the tick before's, and the next tick's moves."""
    sim = start(rows=(ProbeRow(),))
    reports = [sim.step(session().get(t, [])) for t in range(1, 7)]
    assert all([name for name, _ in r.lanes] == ["probe"] for r in reports)
    digests = [r.lanes[0][1] for r in reports]
    assert digests[4] == digests[3] != digests[5]  # tick 5 runs the first physics step; tick 6 sees it
    assert start().step([]).lanes == ()


def test_the_format_fixture_pins_two_lanes_over_three_ticks():
    """DR N-new-1: each lane digest, chain, `lanes` and `lane_chains` in hex, from fixed values, one on a tie."""
    rows = (ProbeRow(name="a", quantum=0.5), ProbeRow(name="b", quantum=0.25))
    values = {1: ((1.0, 2.0), (0.125, 3.0)), 2: ((1.25, 2.0), (0.125, 3.0)), 3: ((1.25, 2.5), (0.5, -3.0))}
    chains, ticks = Chains(("a", "b")), []
    for tick, per_row in values.items():
        digests = tuple((row.name, lane_digest(row, v)) for row, v in zip(rows, per_row, strict=True))
        line = chains.advance(tick, digests)
        pairs = None if line.lane_chains is None else {n: c.hex() for n, c in line.lane_chains}
        lanes = line.lanes.hex() if line.lanes else None
        ticks.append({"tick": tick, "digests": {n: d.hex() for n, d in digests}, "lanes": lanes, "lane_chains": pairs})
    assert FIXTURE.read_text() == json.dumps(ticks, indent=1, sort_keys=True) + "\n"


# -- the log -----------------------------------------------------------------------------------------------------------


def test_a_log_lists_its_lanes_and_carries_chains_where_the_rule_puts_them():
    lines = _lines(_recorded((ProbeRow(),)))
    assert lines[0]["sem"]["lanes"] == [
        {"name": "probe", "derivation_version": 0, "producers": [{"law": "heat", "version": 1}]}
    ]
    ticks = [line for line in lines if line.get("kind") == "tick_digest"]
    assert all(t["lanes"] for t in ticks)
    assert [t["tick"] for t in ticks if t["lane_chains"]] == [1, 1 + INTERVAL]
    assert read_log("".join(encode_line(line) for line in lines)).header.lanes == ("probe",)


def test_a_world_with_no_rows_writes_null_lanes():
    lines = _lines(_recorded((), ticks=3))
    assert lines[0]["sem"]["lanes"] is None
    assert all(line["lanes"] is None and line["lane_chains"] is None for line in lines if "lanes" in line)


def _edit(text: str, tick: int, **members) -> str:
    lines = _lines(text)
    at = next(i for i, line in enumerate(lines) if line.get("kind") == "tick_digest" and line["tick"] == tick)
    lines[at] = {**lines[at], **members}
    return "".join(encode_line(line) for line in lines)


@pytest.mark.parametrize(
    ("tick", "members", "match"),
    [
        (2, {"lanes": None}, "carries its lanes"),
        (2, {"lane_chains": [{"name": "probe", "chain": "0" * 64}]}, "lane_chains ride"),
        (1, {"lane_chains": None}, "lane_chains ride"),
        (1, {"lane_chains": [{"name": "other", "chain": "0" * 64}]}, "exactly the header's lanes"),
        (1, {"lane_chains": [{"name": "probe", "chain": "0" * 64}]}, "don't combine"),
        (2, {"lanes": "AB" * 32}, "64 lowercase hex"),
        (2, {"lanes": "ab"}, "64 lowercase hex"),
    ],
)
def test_the_reader_refuses_lane_members_out_of_place_or_form(tick, members, match):
    text = _edit(_recorded((ProbeRow(),), ticks=3), tick, **members)
    with pytest.raises(Refused, match=match) as caught:
        read_log(text)
    assert caught.value.code is RefusalCode.BAD_SHAPE


def test_the_reader_refuses_lanes_on_a_line_whose_header_lists_none_or_that_didnt_publish():
    with pytest.raises(Refused, match="carries none"):
        read_log(_edit(_recorded((), ticks=2), 2, lanes="0" * 64))
    chains = Chains(("probe",))
    with pytest.raises(Refused, match="carries none"):
        chains.placed(3, "unpublished", LaneLine(bytes(32)))
    chains.placed(3, "rolled_back", NO_LANES)  # null off a published line: no refusal


def test_chains_refuse_a_report_whose_lanes_are_not_the_headers():
    with pytest.raises(RuntimeError, match="the header lists"):
        Chains(("probe",)).advance(1, (("other", bytes(32)),))


def test_the_writers_reserve_covers_a_tick_line_with_every_lanes_chain():
    """DE N5, DW D5: the per-line reserve grows with the header's lanes, so a log near its budget can't end past it."""
    names = tuple(f"lane_{i:03}" + "x" * 55 for i in range(40))
    line = LaneLine(bytes(32), tuple((n, bytes(32)) for n in names))
    from simcore.host.intent_log import TICK_MAX, tick_line  # noqa: PLC0415 - the writer's own line

    written = len(encode_line(tick_line(TICK_MAX, "published", bytes(32), lanes=line)).encode())
    assert tick_line_bytes(names) == written > tick_line_bytes(())


# -- replay ------------------------------------------------------------------------------------------------------------


def _replayed(text: str, rows):
    return replay(read_log(text), start(rows=rows), environment=ENVIRONMENT)


def test_a_replay_with_the_same_row_is_exact():
    result = _replayed(_recorded((ProbeRow(),)), (ProbeRow(),))
    assert (result.exact, result.sem, result.lane_difference, result.lanes) == (True, (), None, ())


def test_a_reduction_moved_one_quantum_makes_the_replay_inexact_naming_its_tick_and_lane():
    """N-F5, DR SF-new-3: moved from tick 50, between lane_chains lines; every world digest stays equal, `lanes` names
    tick 50, and the lane is named from tick 101's lane_chains. Plants, each red: compare no lanes; compare lane_chains
    only (it would name tick 101)."""
    result = _replayed(_recorded((ProbeRow(),)), (ProbeRow(nudge_from=50),))
    assert result.first_difference is None
    assert not result.unchecked
    assert (result.exact, result.lane_difference, result.lanes, result.sem) == (False, 50, ("probe",), ())


def test_a_difference_after_the_last_lane_chains_line_names_its_tick_and_no_lane():
    """O191 item 3: past tick 101 no line names a lane, so ``lanes`` stays empty (the agent line counts it bound)."""
    result = _replayed(_recorded((ProbeRow(),)), (ProbeRow(nudge_from=103),))
    assert (result.exact, result.lane_difference, result.lanes) == (False, 103, ())


def test_a_bumped_derivation_version_is_reported_by_lane_and_an_unchanged_row_reports_nothing():
    """DE N4. Plant: compare the SEM slots with empty ones again, and the unchanged row reports `lanes` (red)."""
    text = _recorded((ProbeRow(),), ticks=3)
    assert _replayed(text, (ProbeRow(),)).sem == ()
    bumped = _replayed(text, (ProbeRow(derivation_version=1),))
    assert (bumped.sem, bumped.lane_difference) == (("lanes.probe",), None)  # a changed key's chains aren't compared


def test_an_added_row_is_reported_and_stays_green():
    result = _replayed(_recorded((ProbeRow(),)), (ProbeRow(), ProbeRow(name="extra")))
    assert (result.exact, result.sem, result.lane_difference) == (True, ("lanes.extra",), None)


def test_a_row_dropped_from_the_replay_is_reported():
    result = _replayed(_recorded((ProbeRow(),), ticks=3), ())
    assert (result.sem, result.exact) == (("lanes.probe",), True)
