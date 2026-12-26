"""Where a data file's value came from (`world_model.md` §1.1, the vocabulary's one owner; O281): the provenance
record every cited value carries, its one closed vocabulary of tags, and ``Citation``, the text that names the source.

``TAGS`` is the vocabulary, in its owner's order. A format admits a subset of it, named where the format is declared
(`admitting`), so a format that has no use for a tag (fire's data has no ``unsourced`` value: a value from memory is
verified before it enters ``data/``) refuses it as an unknown kind, and a new tag is an edit here and to the owner
section, never a second vocabulary. ``agent_data.TAGS`` (verified, to_verify, engineering) says whether a worker's
number has been checked, a different axis, and is not this vocabulary (B92).

A citation is no part of the world: nothing in the simulation or the membrane reads a tag or a source, so a replay
identity digests each document `uncited` (boundaries.md §6.3, O286): a citation edit moves no identity, a value edit
does.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.checks import shown
from simcore.core.converters import Choice
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, ListOf, MapOf, Nested, Schema, Tagged, cited

TAGS = ("primary", "secondhand", "derived", "engineering", "unsourced")


@dataclass(frozen=True)
class Citation:
    """Where a value came from: printable text of 1 to ``max_chars`` characters with no outer spaces. Never shown to
    an agent, so punctuation is fine; a control or bidi character (``str.isprintable``) is still refused."""

    max_chars: int = 512

    def convert(self, value: object, what: str) -> str:
        ok = type(value) is str and 0 < len(value) <= self.max_chars and value.isprintable() and value == value.strip()
        if not ok:
            rule = f"printable text of 1 to {self.max_chars} characters with no outer spaces"
            raise Refused(f"{what} must be {rule}, got {shown(value)}", code=RefusalCode.BAD_TEXT)
        return str(value)

    @property
    def bad(self) -> Bad:
        return tuple((v, RefusalCode.BAD_TEXT) for v in (7, "", " x", "a\u202eb", "x" * (self.max_chars + 1)))


def admitting(*tags: str) -> Schema:
    """The provenance record of a format that admits ``tags``, a non-empty subset of ``TAGS``, in the order its
    ``Choice`` lists them: a tag and its source. A tag outside the vocabulary is a programming error, never input."""
    if not tags or len(set(tags)) != len(tags) or not set(tags) <= set(TAGS):
        raise TypeError(f"a format admits a non-empty subset of {TAGS} once each, not {tags}")
    return Schema((Field("tag", Choice(tags)), Field("source", Citation())))


def uncited(schema: Schema, document: Mapping[str, object]) -> dict[str, object]:
    """``document``, as ``schema`` read it, less every ``provenance`` record the schema made, at any depth: what a
    replay identity digests. A key the schema doesn't name (a ``Tagged`` record's tag) is kept as read."""
    fields = schema.by_name
    return {
        k: v if k not in fields else _uncited(fields[k].convert, v)
        for k, v in document.items()
        if k not in fields or not cited(fields[k])
    }


def _uncited(convert: object, value: object) -> object:
    if value is None:
        return None
    if isinstance(convert, ListOf):
        return [_uncited(convert.item, v) for v in value]  # type: ignore[attr-defined]  # the schema read a tuple
    if isinstance(convert, MapOf):
        return {k: uncited(convert.value.schema, v) for k, v in value.items()}  # type: ignore[attr-defined]
    if isinstance(convert, Nested):
        return uncited(convert.schema, value)  # type: ignore[arg-type]  # the schema read a mapping
    if isinstance(convert, Tagged):
        return uncited(convert.schemas[value[convert.tag]], value)  # type: ignore[index,arg-type]
    return value
