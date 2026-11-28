"""The record format's converters (``docs/design/records_layout.md`` §4): the free-text, slug, date and id values
the schema module's own converters would refuse (titles hold code spans and punctuation), each with its refusals.

``records.py`` builds the four formats from these; nothing else reads a record.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass

from simcore.core.checks import shown
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Converter, Whole

UNKNOWN = "unknown"  # what the migration writes where a source lacks a required value (§4)
SLUG_CHARS = 60
LINE_CHARS = 400  # a front-matter line: a title, a who, a gate's test id
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
NUMBERED_ID = re.compile(r"((?:[A-Z]+\d*-)?[A-Z]+)(\d+)([a-z]?)")
_BACKLOG_ID = re.compile(r"B[1-9]\d*")


# -- converters: free text the schema module's name rules would refuse (titles hold code spans and punctuation) ------


# YAML's line breaks (a title "a\x85b" reads back as "a b"), NUL, and the table cell separator: a front-matter line
# is rendered into a Markdown table cell, so a | would split the cell.
NOT_IN_A_LINE = "\n\r\x00\x85\u2028\u2029|"


@dataclass(frozen=True)
class Line:
    """One line of text: a str of 1 to ``max_chars`` characters, no line break, no outer spaces. ``allow_empty``
    is for a legacy cell, which keeps a source's empty cell as it was."""

    max_chars: int = LINE_CHARS
    allow_empty: bool = False

    def convert(self, value: object, what: str) -> str:
        shortest = 0 if self.allow_empty else 1
        ok = type(value) is str and shortest <= len(value) <= self.max_chars and value == value.strip()
        if not ok or any(c in str(value) for c in NOT_IN_A_LINE):
            message = f"{what} must be one line of 1 to {self.max_chars} characters, no |, got {shown(value)}"
            raise Refused(message, code=RefusalCode.BAD_TEXT)
        return str(value)

    @property
    def bad(self) -> Bad:
        long = "x" * (self.max_chars + 1)
        empty = () if self.allow_empty else ("",)
        lines = ("a\nb", "a\x00b", "a\x85b", "a\u2028b", "a\u2029b", "a|b")
        return tuple((v, RefusalCode.BAD_TEXT) for v in (7, *empty, " x", *lines, long, ["x"]))


@dataclass(frozen=True)
class Slug:
    """Lowercase ASCII words joined by hyphens, at most ``SLUG_CHARS`` characters (§3)."""

    def convert(self, value: object, what: str) -> str:
        if type(value) is not str or len(value) > SLUG_CHARS or not _SLUG.fullmatch(value):
            message = (
                f"{what} must be lowercase ASCII words joined by hyphens, at most {SLUG_CHARS}, got {shown(value)}"
            )
            raise Refused(message, code=RefusalCode.BAD_NAME)
        return value

    @property
    def bad(self) -> Bad:
        return tuple((v, RefusalCode.BAD_NAME) for v in (7, "", "A-b", "a--b", "-a", "a_b", "é", "a" * 61))


@dataclass(frozen=True)
class Day:
    """A date written as the quoted string ``"YYYY-MM-DD"``; an unquoted date loads as a date object and is refused."""

    def convert(self, value: object, what: str) -> str:
        if type(value) is not str or not _DAY.fullmatch(value):
            message = f'{what} must be a quoted "YYYY-MM-DD" date, got {shown(value)}'
            raise Refused(message, code=RefusalCode.BAD_SHAPE)
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            raise Refused(f"{what}: {value} is not a calendar date", code=RefusalCode.BAD_SHAPE) from None
        return value

    @property
    def bad(self) -> Bad:
        dates = (7, "2026-11-1", "2026-02-30", datetime.date(2026, 11, 24), "2026-11-24x")
        return tuple((v, RefusalCode.BAD_SHAPE) for v in dates)


@dataclass(frozen=True)
class RecordId:
    """A family's id: a lesson number, a ``B`` number, a numbered decision id (``O7a``, ``PH2-S2``) or a slug."""

    family: str

    def convert(self, value: object, what: str) -> object:
        if self.family == "lessons":
            return Whole(1, 10**6).convert(value, what)
        if type(value) is str and _ID_SHAPES[self.family](value):
            return value
        raise Refused(f"{what} is not a {self.family} id, got {shown(value)}", code=RefusalCode.BAD_NAME)

    @property
    def bad(self) -> Bad:
        if self.family == "lessons":
            return Whole(1, 10**6).bad
        wrong = {"backlog": ("b1", "B0", "B1a"), "decisions": ("A_1", "O-1", "Ab"), "gaps": ("A-gap", "a_gap", "O1")}
        return tuple((v, RefusalCode.BAD_NAME) for v in (7, "", *wrong[self.family]))


@dataclass(frozen=True)
class LogName:
    """A decision log's name, as its file is named under ``docs/design/decisions/`` (``npcs_and_sem``)."""

    def convert(self, value: object, what: str) -> str:
        if type(value) is not str or len(value) > SLUG_CHARS or not _LOG.fullmatch(value):
            raise Refused(f"{what} must be a decision log's name, got {shown(value)}", code=RefusalCode.BAD_NAME)
        return value

    @property
    def bad(self) -> Bad:
        return tuple((v, RefusalCode.BAD_NAME) for v in (7, "", "Npcs", "a/b", "a.md"))


_LOG = re.compile(r"[a-z0-9]+(?:_[a-z0-9]+)*")
_ID_SHAPES = {
    "decisions": lambda v: bool(NUMBERED_ID.fullmatch(v) or (len(v) <= SLUG_CHARS and _SLUG.fullmatch(v))),
    "gaps": lambda v: bool(len(v) <= SLUG_CHARS and _SLUG.fullmatch(v)),
    "backlog": lambda v: bool(_BACKLOG_ID.fullmatch(v)),
}


@dataclass(frozen=True)
class OrUnknown:
    """``inner``'s value, or the word ``unknown`` the migration writes where a source lacks the value (§4)."""

    inner: Converter

    def convert(self, value: object, what: str) -> object:
        return UNKNOWN if value == UNKNOWN and type(value) is str else self.inner.convert(value, what)

    @property
    def bad(self) -> Bad:
        return self.inner.bad


@dataclass(frozen=True)
class Strings:
    """A list of at most ``max_items`` values, each read by ``item``, counted before any is read."""

    item: Converter
    max_items: int = 64

    def convert(self, value: object, what: str) -> tuple[object, ...]:
        if not isinstance(value, list):
            raise Refused(f"{what} must be a list, got {type(value).__name__}", code=RefusalCode.BAD_SHAPE)
        if len(value) > self.max_items:
            raise Refused(f"{what} holds at most {self.max_items} items", code=RefusalCode.OVER_BUDGET)
        return tuple(self.item.convert(v, f"{what}[{i}]") for i, v in enumerate(value))

    @property
    def bad(self) -> Bad:
        return (({}, RefusalCode.BAD_SHAPE), ("x", RefusalCode.BAD_SHAPE), ([7], self.item.bad[0][1]))
