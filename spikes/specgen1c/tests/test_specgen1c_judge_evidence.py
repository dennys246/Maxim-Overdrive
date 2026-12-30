"""Step P's committed evidence (O293): the owner's saved judgements decode against the committed panel runs, under
the blinding they were made with, to the tally O293 records. A change to the draw, the side order or a digest that
would orphan the owner's file goes red here."""

from __future__ import annotations

from pathlib import Path

from specgen1c import closed, judgepage, runsets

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
