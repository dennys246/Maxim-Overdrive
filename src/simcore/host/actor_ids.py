"""The host's ``actor_id`` counter (`boundaries.md` §6.2; `bodies.md` §6.2): a join's id is stamped at the door from
here, never read from a payload, and never from the world's ``last_actor_id`` at stamping time.

Two joins stamped before their tick applies must get distinct ids, which the world's ``last_actor_id`` can't give: it
moves only when a join applies. So the host keeps its own counter, seeded from the world's ``last_actor_id`` at
construction and at restore (`Simulation.last_actor_id`), and every id it hands out is above every id the world has
seen. A refused join consumes its id as an applied one does (§6.2), so the counter never reuses one.
"""

from __future__ import annotations

U32 = 2**32  # an actor_id is a u32 on the wire (tile §2.2)


class ActorIds:
    """Hands out ``actor_id`` values in increasing order, from above the world's ``last_actor_id``."""

    def __init__(self, *, last_actor_id: int) -> None:
        if type(last_actor_id) is not int or not 0 <= last_actor_id < U32:
            raise ValueError(f"last_actor_id must be a whole number from 0 to {U32 - 1}, got {last_actor_id!r}")
        self._last = last_actor_id

    @property
    def last(self) -> int:
        """The last id handed out, or the seed if none has been."""
        return self._last

    def stamp(self) -> int:
        """The next id. Past the wire's u32 there is none: a ValueError, never a wrapped id."""
        if self._last + 1 >= U32:
            raise ValueError("no actor_id is left below 2**32")
        self._last += 1
        return self._last
