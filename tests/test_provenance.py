"""The one provenance vocabulary (`world_model.md` §1.1, its owner; O281): the code's tags are the owner's, each
format admits its subset, and nothing else is a tag."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from simcore.core.body.spec import BODY_PROVENANCE
from simcore.core.fuel_fields import PROVENANCE as FUEL
from simcore.core.provenance import TAGS, Citation, admitting
from simcore.core.refusals import RefusalCode, Refused

OWNER = Path(__file__).resolve().parents[1] / "docs" / "design" / "world_model.md"


def test_the_code_s_tags_are_the_owner_section_s_in_its_order():
    """Plant: add a tag to ``TAGS`` alone, or to the marker alone, and this goes red."""
    (marker,) = re.findall(r"<!-- contract: provenance\.tags: ([^|>]*?)(?: \|[^>]*)? -->", OWNER.read_text())
    assert tuple(marker.split()) == TAGS


def _tag(schema: object, tag: str) -> object:
    return schema.read({"tag": tag, "source": "a cited page"}, "provenance")  # type: ignore[attr-defined]


def test_fire_admits_four_tags_and_refuses_unsourced_as_before_the_shared_vocabulary():
    for tag in ("primary", "secondhand", "derived", "engineering"):
        assert _tag(FUEL, tag) == {"tag": tag, "source": "a cited page"}
    with pytest.raises(Refused) as refused:
        _tag(FUEL, "unsourced")
    assert refused.value.code is RefusalCode.UNKNOWN_KIND


def test_a_body_admits_every_tag_unsourced_included():
    assert [_tag(BODY_PROVENANCE, tag)["tag"] for tag in TAGS] == list(TAGS)  # type: ignore[index]


@pytest.mark.parametrize("tags", [(), ("memory",), ("primary", "primary")], ids=["none", "unknown", "twice"])
def test_a_format_admits_only_a_non_empty_subset_of_the_vocabulary_once_each(tags):
    with pytest.raises(TypeError, match="non-empty subset"):
        admitting(*tags)


@pytest.mark.parametrize(("value", "code"), Citation().bad)
def test_a_citation_is_printable_text_with_no_outer_spaces(value, code):
    with pytest.raises(Refused) as refused:
        Citation().convert(value, "source")
    assert refused.value.code is code
    assert Citation().convert("de Dear et al. 1997", "source") == "de Dear et al. 1997"
