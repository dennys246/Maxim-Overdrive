"""Where a data file's value came from (`world_model.md` §1.1, the vocabulary's one owner; O281): the provenance
record every cited value carries, its one closed vocabulary of tags, and ``Citation``, the text that names the source.

``TAGS`` is the vocabulary, in its owner's order. A format admits a subset of it, named where the format is declared
(`admitting`), so a format that has no use for a tag (fire's data has no ``unsourced`` value: a value from memory is
verified before it enters ``data/``) refuses it as an unknown kind, and a new tag is an edit here and to the owner
section, never a second vocabulary. ``agent_data.TAGS`` (verified, to_verify, engineering) says whether a worker's
number has been checked, a different axis, and is not this vocabulary (B92).
"""

from __future__ import annotations

from dataclasses import dataclass

from simcore.core.checks import shown
from simcore.core.converters import Choice
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Schema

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
