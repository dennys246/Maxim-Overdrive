"""Where each fuel component's mass can go (fire_model §2.3): the feed graph of the chemistry's reactions and melts,
built once per catalogue, read for the liquids each component can become.

A melt's solid and its liquid are one **pool**: a melt runs back when the liquid cools (``chemistry.TRANSITION``), so
either can become the other, and all of the pool's mass can sit in either. A reaction feeds each pool a yield of it
lands in, from its reactant's pool (a species leaves the object). ``simcore.core.fuel_catalogue``'s retention cap reads
it, to size what can become a liquid as that liquid (``Feeds.liquids_reached``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.chemistry import Chemistry

Pools = Mapping[str, str]


@dataclass(frozen=True)
class Feeds:
    """The liquids each component can become (``reach``), found once, when the graph is built."""

    reach: Mapping[str, tuple[str, ...]]

    @classmethod
    def of(cls, chemistry: Chemistry) -> Feeds:
        """The reach of ``chemistry``'s reactions and melts: a liquid in a component's own pool or in a pool its
        reactions feed, at any depth."""
        pool = _pools(chemistry)
        feeds_into: dict[str, set[str]] = {p: set() for p in sorted(set(pool.values()))}
        for _, reaction in sorted(chemistry.reactions.items()):
            feeds_into[pool[reaction.reactant]] |= {pool[product] for product in reaction.yields if product in pool}
        liquids = sorted(t.product for t in chemistry.transitions.values() if t.kind == "melt")
        downstream = _downstream(feeds_into)
        reach = {n: tuple(x for x in liquids if pool[x] in downstream[pool[n]]) for n in sorted(pool)}
        return cls(MappingProxyType(reach))

    def liquids_reached(self, name: str) -> tuple[str, ...]:
        """Every liquid ``name``'s mass can become: one in its own pool or in a pool its reactions feed, at any
        depth, in name order."""
        return self.reach[name]


def _pools(chemistry: Chemistry) -> Pools:
    """Each component's pool: a melt joins its solid and its liquid, transitively, and a pool is named by its first
    member in name order."""
    pool = {n: n for n in sorted(chemistry.components)}

    def root(n: str) -> str:
        while pool[n] != n:
            n = pool[n]
        return n

    for _, t in sorted(chemistry.transitions.items()):
        if t.kind == "melt":
            a, b = sorted((root(t.reactant), root(t.product)))
            pool[b] = a
    return {n: root(n) for n in sorted(pool)}


def _downstream(feeds_into: Mapping[str, set[str]]) -> Mapping[str, frozenset[str]]:
    """Each pool and every pool its mass can reach through the reactions, at any depth (a walk from each pool)."""
    out: dict[str, frozenset[str]] = {}
    for start in sorted(feeds_into):
        seen, todo = {start}, [start]
        while todo:
            for target in sorted(feeds_into[todo.pop()] - seen):
                seen.add(target)
                todo.append(target)
        out[start] = frozenset(seen)
    return out
