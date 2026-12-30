"""The refusal codes' ratchet: every code the base branch has keeps its place (``simcore.core.refusals``).

A code's value is its wire spelling, and its place in ``RefusalCode`` is its number in the tick digest's record rows
(``tick_digest.REFUSAL_NUMBER``; sim_core §9, member 5). ``tests/test_refusals.py`` pins the enum against its own
``SHIPPED`` tuple, but a merge resolver edits that tuple along with the enum, so it can't see a published code move.
This check compares with the base instead: the base's codes, in order, must open the tree's. New codes go after them
(review As1 on the merge of #198 into #200).

The enum is read with ``ast``, never imported, so the base's copy runs no code.
"""

from __future__ import annotations

import ast

REFUSALS = "src/simcore/core/refusals.py"


def refusal_codes(text: str) -> list[str] | None:
    """``RefusalCode``'s values in order, or None when the text has no such class or doesn't parse."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "RefusalCode":
            return [
                item.value.value
                for item in node.body
                if isinstance(item, ast.Assign)
                and isinstance(item.value, ast.Constant)
                and isinstance(item.value.value, str)
            ]
    return None


def check_refusal_ratchet(tree_text: str | None, base_text: str | None) -> list[str]:
    """Each base code at its base place in the tree; with no base enum there is nothing to compare."""
    before = refusal_codes(base_text) if base_text is not None else None
    if before is None:
        return []
    now = refusal_codes(tree_text) if tree_text is not None else None
    if now is None:
        return [f"{REFUSALS}: the base has RefusalCode and this tree has none it can read; codes are append-only"]
    return [
        f"{REFUSALS}: refusal code {code!r} is number {n} on the base and "
        f"{f'number {now.index(code) + 1}' if code in now else 'gone'} here; a published code keeps its place, "
        "and new codes are appended after the base's"
        for n, code in enumerate(before, start=1)
        if n > len(now) or now[n - 1] != code
    ]
