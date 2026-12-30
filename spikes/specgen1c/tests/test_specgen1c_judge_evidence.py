"""Step P's committed evidence (O293): the owner's saved judgements decode against the committed panel runs, under
the blinding they were made with, to the tally O293 records, and the runs' retry chains count as O293 says. A change
to the draw, the side order or a digest that would orphan the owner's file, or to how a chain is counted, goes red
here."""

from __future__ import annotations

from pathlib import Path

from specgen1c import chains, closed, judgepage, runsets

PANEL = Path(judgepage.__file__).parent / "runs" / "panel"
RUNS = [PANEL / "panel-p4-b3.jsonl", PANEL / "panel-p5-b3.jsonl"]
BLINDING = "sha256:6448c77a952a4e1952c0a0c13626ac25d8c6fa811bf17d3a610a3f354ffcf714"  # judgements.jsonl's header


def test_the_owners_judgements_decode_to_the_tally_o293_records() -> None:
    rs = runsets.load(RUNS, runsets.dev_meta(), now=runsets.current_tree(), rescore_on_this_tree=False)
    _, b = judgepage.build(rs, closed.read_closed(closed.HERE / closed.CLOSED_IN_TREE))
    assert b.digest == BLINDING
    _, tally = judgepage.decode(judgepage.read_verdicts(PANEL / "judgements.jsonl", b), b)
    assert dict(tally) == {
        # the 23 rows where both made an object: 7, 7, 5 and 4
        "p5-b3 better": 7,
        "p4-b3 better": 7,
        "same": 5,
        "both bad": 4,
        # the 7 rows where one side made none, each picked for the side that made one
        "p5-b3 better, the other made no object": 5,
        "p4-b3 better, the other made no object": 2,
    }  # every one of the 30 rows judged


def test_the_panel_runs_chains_count_the_overlap_as_o293_records() -> None:
    # Delta 1, Exec S1: the unit tests build attempts by hand, so only the real runs hold where an attempt stopped.
    got, said = {}, {}
    for path in RUNS:
        name, t = chains.tally(path)
        got[name] = (t.faults["parts_overlap"], t.seen_before_retry["parts_overlap"], t.cleared["parts_overlap"])
        got[name] += (t.unchecked["parts_overlap"], t.attempts_with["parts_overlap"], t.attempts)
        said[name] = "\n".join(chains.report(name, t))
    # faults; next attempts that reached the overlap check, cleared there; retries stopped before it; the attempts
    # with an overlap, of all attempts
    assert got == {"p4-b3": (174, 15, 2, 9, 31, 88), "p5-b3": (239, 26, 8, 9, 41, 94)}
    # Delta 2, Exec NIT 1 and Wire D2-1 (each run by name, delta 3): the lines O293 cites count attempts, not faults
    assert "- faults, of 88 attempts: parts_overlap 174 (in 31 attempts)" in said["p4-b3"]
    assert "- faults, of 94 attempts: parts_overlap 239 (in 41 attempts)" in said["p5-b3"]
