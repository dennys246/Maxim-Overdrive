"""Where each fuel component's mass can come from and go (fire_solid §4.2, fire_model §2.3): the feed graph of the
chemistry's reactions and melts, built once per catalogue.

A melt's solid and its liquid are one **pool**: a melt runs back when the liquid cools (``chemistry.TRANSITION``), so
either can become the other, and all of the pool's mass can sit in either. A reaction feeds each pool its yields land
in from its reactant's pool, by yield. ``simcore.core.fuel_catalogue`` reads it twice: the truncation bound weighs a
cut reaction by the largest share of an object its reactant can reach (``Feeds.largest``), and the retention cap sizes
what can become a liquid as that liquid (``Feeds.liquids_reached``).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.chemistry import Chemistry

Pools = Mapping[str, str]


@dataclass(frozen=True)
class Feeds:
    """The feed graph: ``pool`` names each component's pool (its first member in name order), ``sources`` each pool's
    feeders as (pool, yield), ``order`` the pools each after every pool that feeds it (a pool on or after a cycle is
    left out), and ``reach`` the liquids each component can become, all found once, when the graph is built."""

    pool: Pools
    sources: Mapping[str, tuple[tuple[str, float], ...]]
    order: tuple[str, ...]
    reach: Mapping[str, tuple[str, ...]]

    @classmethod
    def of(cls, chemistry: Chemistry) -> Feeds:
        """The graph of ``chemistry``'s reactions and melts."""
        pool = _pools(chemistry)
        sources: dict[str, list[tuple[str, float]]] = {p: [] for p in sorted(set(pool.values()))}
        for _, reaction in sorted(chemistry.reactions.items()):
            src = pool[reaction.reactant]
            into: dict[str, float] = {}
            for product, y in sorted(reaction.yields.items()):
                if product in pool and pool[product] != src:  # a species leaves; a pool-mate keeps the pool's mass
                    into[pool[product]] = into.get(pool[product], 0.0) + y
            for target, y in sorted(into.items()):
                sources[target].append((src, y))
        frozen = MappingProxyType({p: tuple(s) for p, s in sources.items()})
        liquids = sorted(t.product for t in chemistry.transitions.values() if t.kind == "melt")
        downstream = _downstream(frozen)
        reach = {n: tuple(x for x in liquids if pool[x] in downstream[pool[n]]) for n in sorted(pool)}
        return cls(MappingProxyType(dict(pool)), frozen, _fed_first(frozen), MappingProxyType(reach))

    def largest(
        self, skeleton: Mapping[str, float], bulk_density_kg_m3: float, loadings: Mapping[str, float]
    ) -> Mapping[str, float]:
        """Each component's largest mass fraction of the object over its life: its pool's share at insertion
        (``skeleton`` fractions of ``bulk_density_kg_m3`` and ``loadings``, kg per m3 of bulk) plus what each feeding
        pool can give it by yield, at most 1. A pool on or after a cycle of reactions may reach anything: 1."""
        total = bulk_density_kg_m3 + math.fsum(loadings[n] for n in sorted(loadings))
        start = dict.fromkeys(self.sources, 0.0)
        for name in sorted(self.pool):
            kg = skeleton.get(name, 0.0) * bulk_density_kg_m3 + loadings.get(name, 0.0)
            start[self.pool[name]] += kg / total
        out: dict[str, float] = {}
        for p in self.order:  # every source is earlier in the order
            out[p] = min(1.0, start[p] + math.fsum(out[src] * y for src, y in self.sources[p]))
        return MappingProxyType({n: out.get(self.pool[n], 1.0) for n in sorted(self.pool)})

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


def _downstream(sources: Mapping[str, tuple[tuple[str, float], ...]]) -> Mapping[str, frozenset[str]]:
    """Each pool and every pool its mass can reach through the reactions, at any depth (a walk from each pool)."""
    feeds_into: dict[str, set[str]] = {p: set() for p in sources}
    for target, srcs in sources.items():
        for src, _ in srcs:
            feeds_into[src].add(target)
    out: dict[str, frozenset[str]] = {}
    for start in sorted(sources):
        seen, todo = {start}, [start]
        while todo:
            for target in sorted(feeds_into[todo.pop()] - seen):
                seen.add(target)
                todo.append(target)
        out[start] = frozenset(seen)
    return out


def _fed_first(sources: Mapping[str, tuple[tuple[str, float], ...]]) -> tuple[str, ...]:
    """The pools in an order where each comes after every pool that feeds it (Kahn's), leaving out any on or after a
    cycle, which ``Feeds.largest`` sets to 1."""
    waiting = {p: {src for src, _ in sources[p]} for p in sorted(sources)}
    order: list[str] = []
    ready = sorted(p for p, srcs in waiting.items() if not srcs)
    while ready:
        name = ready.pop(0)
        order.append(name)
        for other in sorted(waiting):
            if name in waiting[other]:
                waiting[other].discard(name)
                if not waiting[other]:  # its last feeder is placed, and this is the one time it empties
                    ready.append(other)
    return tuple(order)
