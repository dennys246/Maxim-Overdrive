"""The held-thing rows (`sem_stimuli.md` §2.2, O174): what a body's hand feels of what it holds, as step 1 left it.

``held_type`` is the held item's permanent type number (`bodies.md` §5.1), 0 for an empty hand. ``held_charged`` is
one flag per act slot, in the item's authored act order (at most three, §5.1): 1 when the item's consumable can pay
that act, 0 for an empty slot or hand. Charge reaches a perceiver only as that flag, never as a level (the leak rule:
a hand feels a trigger give, not grams left), and `pays` is the one rule both the flag and ``item_spent`` read, so
the flag is 0 exactly when the act would be refused as spent. World-side state only (O175 R4): the stimulus model
that delivers them lands with the self-state receipts (`phase1/agents`).
"""

from __future__ import annotations

from simcore.core.body.world import BodyContent
from simcore.core.item_types import MAX_ACTS, ItemType
from simcore.core.items import Item

EMPTY = 0  # an empty hand's held_type, and an empty slot's flag


def pays(kind: ItemType, charge: int) -> bool:
    """Whether an item of ``kind`` holding ``charge`` can pay one act: always, with no consumable."""
    return kind.consumable is None or charge >= kind.consumable.per_act


def held_rows(content: BodyContent, held: Item | None) -> tuple[int, tuple[int, ...]]:
    """``held_type`` and ``held_charged`` for a hand holding ``held`` (None: empty)."""
    if held is None:
        return EMPTY, (EMPTY,) * MAX_ACTS
    kind = content.item_types.types[held.type_number]
    flag = int(pays(kind, held.charge))
    slots = tuple(flag for _ in kind.acts)
    return held.type_number, slots + (EMPTY,) * (MAX_ACTS - len(slots))
