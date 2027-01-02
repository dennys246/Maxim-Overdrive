"""The validator's verdicts on the spec generator's corpora are the ones `place` gave (step 6b's brief, item 4).

Stage 1b's scorer re-derives its verdicts through ``protocol.place_verdict``, which since step 6b calls
`imagination.validate`: stage 1 and stage 2's one judgement, writing nothing. Every (spec, offset, spacing) the two
stages' committed pipelines judged outside the sealed set (``scripts/spec_corpus.py``) is judged again here, and the
sorted verdicts (class, code, field, agent text and mass, as ``repr``) must hash to what `place` gave at 2109aa1, the
commit before this step. The fixture holds the digest and the counts, not the verdicts: a mismatch reports the counts
that moved, and the full list is recorded again by running the same lines at the recorded commit.

The sealed set's calls were split out of this fixture by ``scripts/score_sealed.py --baseline`` (B95), which also
checked that the two halves together are the corpus 2109aa1 recorded; their own summary is
``fixtures/imagination/sealed_verdicts.json``, and only that script, run by the owner, judges them.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests._records import _load
from tests.conftest import ALL_TIERS

spec_corpus = _load("spec_corpus")

FIXTURE = Path(__file__).parent / "fixtures" / "imagination" / "corpus_verdicts.json"
_line = spec_corpus.verdict_line


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason="slow: about 70 s over the corpus; set MAXIM_OVERDRIVE_ALL_TIERS=1")
def test_the_validator_gives_every_corpus_spec_the_verdict_place_gave():
    recorded = spec_corpus.read_summary(FIXTURE)
    got = spec_corpus.judge(spec_corpus.corpus_calls(), redact=False)
    assert (got.calls, got.counts) == (recorded.calls, recorded.counts)
    assert got.sha256 == recorded.sha256


def test_a_verdict_line_is_the_recorded_form():
    protocol = spec_corpus._spike("protocol")
    accepted = protocol.Verdict(protocol.ACCEPTED, mass_kg=80.99999999999996)
    assert _line("k", accepted) == "k accepted None None None 80.99999999999996\n"
    refused = protocol.Verdict(protocol.REFUSED, "too_small", "primitives", "too_small")
    assert _line("k", refused) == "k refused too_small primitives too_small None\n"
