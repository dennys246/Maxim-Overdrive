"""The digest numbers' ratchet: O296 holds the refusal and failure-reason numbers digest member 5 writes to the table
``scripts/digest_numbers.py`` makes.

Every row of ``docs/generated/digest_numbers.md`` at the base keeps its number and value here; the check reads the
file, never the code. A base with no table has nothing to compare; a base table this reader can't read, or of a version
it doesn't know, is a finding, never a pass. When the digest's ``SCHEME`` next changes, the table learns the scheme, so
a deliberate renumbering under a new scheme can be told from a moved number (O296).
"""

from __future__ import annotations

import re

NUMBERS = "docs/generated/digest_numbers.md"
VERSION = "v1"  # the table's format; a reader refuses a version it doesn't know (O296)
MARKER = re.compile(r"^<!-- digest-numbers: (\S+) -->$")
ROW = re.compile(r"^\| `([a-z_]+)` \| ([1-9][0-9]*) \| `([^`]+)` \|$")


def marker(version: str = VERSION) -> str:
    return f"<!-- digest-numbers: {version} -->"


def table_version(text: str) -> str | None:
    """The table's one version marker; ``None`` if it has none or more than one."""
    found = [m[1] for line in text.splitlines() if (m := MARKER.match(line))]
    return found[0] if len(found) == 1 else None


def digest_numbers(text: str) -> dict[tuple[str, int], str] | None:
    """The table's rows, ``(vocabulary, number) -> value``; ``None`` if it is not of this reader's version, has no
    row, or has one it can't read or reads twice, so a table this check can't read is never taken as one that moved
    nothing."""
    if table_version(text) != VERSION:
        return None
    rows: dict[tuple[str, int], str] = {}
    for line in text.splitlines():
        if not line.startswith("| `"):
            continue
        match = ROW.match(line)
        if match is None or (match[1], int(match[2])) in rows:
            return None
        rows[(match[1], int(match[2]))] = match[3]
    return rows or None


def check_number_ratchet(tree_text: str | None, base_text: str | None) -> list[str]:
    """Every row of the base's table that this tree's doesn't keep; nothing when the base has no table (the caller
    says so aloud), and a finding when it has one this reader can't read."""
    if base_text is None:
        return []
    before = digest_numbers(base_text)
    if before is None:
        return [f"{NUMBERS}: the base's table can't be read here ({_version(base_text)}), so nothing holds its numbers"]
    now = digest_numbers(tree_text) if tree_text is not None else None
    if now is None:
        found = _version(tree_text)
        return [f"{NUMBERS}: the base lists the digest's numbers and this tree's table can't be read ({found})"]
    placed = {(vocab, value): n for (vocab, n), value in now.items()}
    return [
        f"{NUMBERS}: {vocab} {value!r} is number {n} on the base and {_where(placed.get((vocab, value)))} here; a "
        "published number keeps its value, and a new value takes a number after the base's"
        for (vocab, n), value in before.items()
        if now.get((vocab, n)) != value
    ]


def _version(text: str | None) -> str:
    version = None if text is None else table_version(text)
    if version is None:
        return f"no one version marker, {VERSION} expected"
    return "a row it can't read, or none" if version == VERSION else f"version {version}, this reader's is {VERSION}"


def _where(n: int | None) -> str:
    return "gone" if n is None else f"number {n}"
