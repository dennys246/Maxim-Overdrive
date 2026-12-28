"""The one provenance vocabulary (`world_model.md` §1.1, its owner; O281): the code's tags are the owner's, each
format admits its subset, and nothing else is a tag."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

import pytest

from simcore.core.body.spec import BODY_PROVENANCE
from simcore.core.fuel_fields import PROVENANCE as FUEL
from simcore.core.provenance import TAGS, Citation, admitting, uncited
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, MapOf, Nested, Real, Schema, Tagged, Text, cited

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


_CITED = admitting("primary")
_LEAF = Schema((Field("value", Real(0.0, 10.0), provenance=_CITED),))
_DOC = Format("uncited probe", 1, Schema((
    Field("top", Real(0.0, 10.0), provenance=_CITED),
    Field("one", Nested(_LEAF)),
    Field("many", ListOf(Nested(_LEAF), 4)),
    Field("named", MapOf(Text(), Nested(_LEAF), 4)),
    Field("kind", Tagged("kind", "leaf", {"leaf": _LEAF})),
    Field("absent", Nested(_LEAF), required=False, nullable=True),
)))  # fmt: skip


def _cite(value: float, source: str) -> dict[str, object]:
    return {"value": value, "provenance": {"value": {"tag": "primary", "source": source}}}


def _probe(source: str, value: float = 1.0) -> dict[str, object]:
    return {
        "version": 1, "top": value, "provenance": {"top": {"tag": "primary", "source": source}},
        "one": _cite(value, source), "many": [_cite(value, source)], "named": {"a": _cite(value, source)},
        "kind": {"kind": "leaf", **_cite(value, source)},
    }  # fmt: skip


def test_uncited_drops_every_provenance_record_at_any_depth_and_keeps_every_value():
    """O286: `uncited`, what a replay identity digests, has no citation at the top, in a nested record, a list, a map
    or a tagged record, and keeps the tag and every value."""
    assert [f.name for f in _DOC.schema.fields if cited(f)] == ["provenance"]  # the one record the schema made
    view = uncited(_DOC.schema, _DOC.read(_probe("one source"), "probe"))
    assert view == uncited(_DOC.schema, _DOC.read(_probe("another source"), "probe"))
    assert view != uncited(_DOC.schema, _DOC.read(_probe("one source", value=2.0), "probe"))
    leaf = {"value": 1.0}
    expected = {"top": 1.0, "one": leaf, "many": [leaf], "named": {"a": leaf}, "kind": {**leaf, "kind": "leaf"}}
    assert view == {**expected, "absent": None}


# The modules that may read a citation by its key: the vocabulary's owner, the schema that makes the record, and the
# agent data's B92 verification tags (read only to report what a shipped file leaves unverified). O286 rests on no
# simulation or membrane code reading one, so a new reader is refused here, not found by a later search.
_ITEM = Schema((Field("id", Text()), Field("depth_m", Real(0.0, 1.0))))
_BY_PATH = admitting("unsourced")


def test_a_list_cites_one_item_field_once_by_its_path_and_the_record_is_required():
    """O287: one record, keyed ``list[*].field``, covers that field in every item; the items keep their shape."""
    schema = Schema((Field("points", ListOf(Nested(_ITEM), 4), provenance=_BY_PATH, cites="depth_m"),))
    record = {"tag": "unsourced", "source": "from memory"}
    items = [{"id": "a", "depth_m": 0.1}, {"id": "b", "depth_m": 0.2}]
    read: Any = schema.read({"points": items, "provenance": {"points[*].depth_m": record}}, "probe")
    assert [dict(i) for i in read["points"]] == items
    assert set(read["provenance"]) == {"points[*].depth_m"}
    assert uncited(schema, read) == {"points": [dict(i) for i in read["points"]]}
    for doc, code in (
        ({"points": items, "provenance": {"points": record}}, RefusalCode.UNKNOWN_FIELD),  # keyed by the list
        ({"points": items}, RefusalCode.MISSING_FIELD),
    ):
        with pytest.raises(Refused) as caught:
            schema.read(doc, "probe")
        assert caught.value.code is code


@pytest.mark.parametrize(
    "convert",
    [Real(0.0, 1.0), ListOf(Tagged("kind", "a", {"a": _ITEM}), 4), ListOf(Nested(_ITEM), 4)],
    ids=["not-a-list", "a-list-of-tagged-records", "no-such-item-field"],
)
def test_a_path_citation_names_a_field_of_its_lists_records_or_the_schema_is_refused(convert):
    """A ``cites`` with no item field to cover is a programming error, raised where the schema is made. Plants:
    drop either half of ``_cited_key``'s guard (each red)."""
    cites = "width_m" if isinstance(convert, ListOf) and isinstance(convert.item, Nested) else "depth_m"
    with pytest.raises(TypeError, match="no field of its list's records"):
        Schema((Field("points", convert, provenance=_BY_PATH, cites=cites),))


_CITATION_READERS = frozenset({"src/simcore/core/provenance.py", "src/simcore/core/schema.py",
                               "src/simcore/core/agent_data.py"})  # fmt: skip


def _a_citation_key(node: ast.AST) -> bool:
    """``"provenance"``, or a record's path key, ``<list>[*].<field>`` (O287)."""
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and (node.value == "provenance" or "[*]." in node.value)
    )


def _reads_a_citation(node: ast.AST) -> bool:
    """``x[key]``, ``x.get(key)`` (or ``pop``) or a comparison with ``key``, for a citation's key."""
    if isinstance(node, ast.Subscript):
        return _a_citation_key(node.slice)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("get", "pop"):
        return bool(node.args) and _a_citation_key(node.args[0])
    if isinstance(node, ast.Compare):
        return any(_a_citation_key(c) for c in (node.left, *node.comparators))
    return False


def test_only_the_provenance_modules_read_a_citation():
    """O286's condition, held by a scan, not a one-time search: no module under ``src`` outside
    ``_CITATION_READERS`` reads a ``provenance`` record by its key, so what a replay identity leaves out nothing in the
    simulation or the membrane can depend on. Iterating a read document's items is outside the scan; the formats
    hand a law converted values, never the record. Plants: read ``params["provenance"]`` in `need_files._values`,
    and ``doc["skin[*].depths_m"]`` in `spec._skin_point` (each red)."""
    root = Path(__file__).resolve().parents[1]
    readers = sorted(
        f"{path.relative_to(root)}:{node.lineno}"
        for path in (root / "src").rglob("*.py")
        if str(path.relative_to(root)) not in _CITATION_READERS
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, ast.expr) and _reads_a_citation(node)
    )
    assert readers == []
