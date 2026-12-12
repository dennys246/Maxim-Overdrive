"""The validator's verdicts on the spec generator's corpora are the ones `place` gave (step 6b's brief, item 4).

Stage 1b's scorer re-derives its verdicts through ``protocol.place_verdict``, which since step 6b calls
`imagination.validate`: stage 1 and stage 2's one judgement, writing nothing. Every (spec, offset, spacing) the two
stages' committed pipelines judged (``tests/_spec_corpus.py``) is judged again here, and the sorted verdicts (class,
code, field, agent text and mass, as ``repr``) must hash to what `place` gave at 2109aa1, the commit before this
step. The fixture holds the digest and the counts, not the 26,041 verdicts (4.4 MB): a mismatch reports the counts
that moved, and the full list is recorded again by running the same lines at the recorded commit.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from tests import _spec_corpus
from tests.conftest import ALL_TIERS

FIXTURE = Path(__file__).parent / "fixtures" / "imagination" / "corpus_verdicts.json"


def _line(key: str, verdict: Any) -> str:
    """A verdict as the digest's line: its key, class, code, field, agent text and mass, a None as "None", a mass as its
    repr, as the recorder wrote them at 2109aa1."""
    v = verdict
    return f"{key} {v.klass} {v.code} {v.field} {v.agent_text} {v.mass_kg!r}\n"


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason="slow: 26,041 verdicts, about 70 s; set MAXIM_OVERDRIVE_ALL_TIERS=1")
def test_the_validator_gives_every_corpus_spec_the_verdict_place_gave():
    recorded = json.loads(FIXTURE.read_text())
    assert recorded["version"] == 1
    protocol = _spec_corpus._spike("protocol")
    lines, counts = [], Counter[str]()
    for call in _spec_corpus.corpus_calls():
        v = protocol.place_verdict(call.spec, call.offset, call.dx_m)
        lines.append(_line(call.key, v))
        counts[v.code or v.klass] += 1
    assert (len(lines), dict(sorted(counts.items()))) == (recorded["calls"], recorded["counts"])
    assert hashlib.sha256("".join(sorted(lines)).encode()).hexdigest() == recorded["verdicts_sha256"]


def test_a_verdict_line_is_the_recorded_form():
    protocol = _spec_corpus._spike("protocol")
    accepted = protocol.Verdict(protocol.ACCEPTED, mass_kg=80.99999999999996)
    assert _line("k", accepted) == "k accepted None None None 80.99999999999996\n"
    refused = protocol.Verdict(protocol.REFUSED, "too_small", "primitives", "too_small")
    assert _line("k", refused) == "k refused too_small primitives too_small None\n"
