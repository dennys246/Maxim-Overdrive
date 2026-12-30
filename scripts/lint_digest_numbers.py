"""The digest numbers' ratchet (review As1 on the merge of #198 into #200, the owner's ruling (b)).

``docs/generated/digest_numbers.md`` lists each number the tick digest writes for a position-numbered vocabulary
(refusal codes, agent failure reasons; ``scripts/digest_numbers.py`` makes it and a test holds it to the code). Every
row the base branch has keeps its number and value here; a new value takes a new number. The check reads the file,
never the code, so how a vocabulary is spelled can't hide a renumbering. A value that exists only on an unmerged
branch is not yet published and may still move.
"""

from __future__ import annotations

import re

NUMBERS = "docs/generated/digest_numbers.md"
ROW = re.compile(r"^\| `([a-z_]+)` \| ([1-9][0-9]*) \| `([^`]+)` \|$")


def digest_numbers(text: str) -> dict[tuple[str, int], str] | None:
    """The table's rows, ``(vocabulary, number) -> value``; ``None`` if it has none, or a row it can't read or reads
    twice, so a table this check can't read is never taken as one that moved nothing."""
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
    """Every row of the base's table that this tree's doesn't keep; nothing when the base has no table it can read
    (the caller says so aloud)."""
    before = digest_numbers(base_text) if base_text is not None else None
    if before is None:
        return []
    now = digest_numbers(tree_text) if tree_text is not None else None
    if now is None:
        return [f"{NUMBERS}: the base lists the digest's numbers and this tree has no table it can read"]
    placed = {(vocab, value): n for (vocab, n), value in now.items()}
    return [
        f"{NUMBERS}: {vocab} {value!r} is number {n} on the base and {_where(placed.get((vocab, value)))} here; a "
        "published number keeps its value, and a new value takes a number after the base's"
        for (vocab, n), value in before.items()
        if now.get((vocab, n)) != value
    ]


def _where(n: int | None) -> str:
    return "gone" if n is None else f"number {n}"
