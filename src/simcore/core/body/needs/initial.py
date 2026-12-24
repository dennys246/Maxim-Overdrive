"""A joining body's ``body_points`` values (`bodies.md` §8.2; `boundaries.md` §6.2): what a join's stage 2 sets.

Each store starts at its archetype's initial value, or the body instance's override (its cradle's past); each effector
at its archetype's initial (O214 R2); each running sum and the period's ticks at zero; each plant input at 1. A store
over a site set holds one value per point of the archetype's set, a whole-body one a single value. Refused, before the
join writes anything: an archetype with no initial value for a registered store or effector (Bio-faithful SF-B, Executor
X2), an override naming no registered store, or one outside its store's bounds (Trust S6).
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from simcore.core.acts import ActionRefused
from simcore.core.body.need_files import WHOLE_BODY
from simcore.core.body.needs.registry import PERIOD, SUM, Array, NeedRegistry, field_name
from simcore.core.body.spec import Archetype
from simcore.core.refusals import RefusalCode


def initial_values(
    registry: NeedRegistry, archetype: Archetype, overrides: Mapping[tuple[str, str], float]
) -> dict[str, Array]:
    """Every registered field's starting row for a body of ``archetype``, or ``ActionRefused``."""
    stores = {(n.name, s) for n in registry.needs for s in n.file.stores}
    if unknown := sorted(set(overrides) - stores):
        message = f"the body instance sets {[f'{n}.{s}' for n, s in unknown]}, which no registered need stores"
        raise ActionRefused(message, code=RefusalCode.DANGLING_REFERENCE, field="initial_stores")
    values: dict[str, Array] = {}
    for need in registry.needs:
        n, f = need.name, need.file
        for s, store in f.stores.items():
            value = overrides.get((n, s), _initial(store.initial, archetype.name, f"{n}.{s}"))
            if not store.bounds.lo <= value <= store.bounds.hi:
                message = f"{n}.{s} starts at {value:g}, outside [{store.bounds.lo:g}, {store.bounds.hi:g}]"
                raise ActionRefused(message, code=RefusalCode.OUT_OF_RANGE, field="initial_stores")
            values[field_name(n, s)] = np.full(_points(archetype, store.site_set), value)
        for e, effector in f.effectors.items():
            values[field_name(n, e)] = np.full(1, _initial(effector.initial, archetype.name, f"{n}.{e}"))
            values[field_name(n, e, SUM)] = np.zeros(1)
        values[field_name(n, *PERIOD)] = np.zeros(1)  # a joiner has lived none of the period yet
        for p in f.plant_inputs:
            values[field_name(n, p)] = np.ones(1)
    return values


def _initial(initial: Mapping[str, float], archetype: str, what: str) -> float:
    if archetype not in initial:
        message = f"{what} gives archetype {archetype} no initial value, so it can't join"
        raise ActionRefused(message, code=RefusalCode.MISSING_FIELD, field="initial")
    return initial[archetype]


def _points(archetype: Archetype, site_set: str) -> int:
    return 1 if site_set == WHOLE_BODY else len(archetype.points[site_set])
