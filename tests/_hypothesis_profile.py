"""One Hypothesis profile for every test in the tree (CLAUDE.md, "Tests are deterministic and fast"; O193).

A property test draws the same examples on every run and in any selection of tests, so a failure the gate finds
reproduces when the test is run alone, and a test passes or fails for what it checks, never for the examples it
happened to draw. The root ``conftest.py`` calls ``load`` before any test module is imported (a test's ``@settings``
takes the values it doesn't set from the profile loaded when it is decorated) and hands ``refuse_unfixed`` to pytest as
its collection hook.

- ``derandomize``: each test's examples are seeded from its own source, not from a random seed. This implies no example
  database, so no test replays a failure one machine saved and another never saw.
- ``deadline=None`` and ``too_slow`` suppressed: both read the wall clock, so they could fail a run for the machine's
  load. Hypothesis's own ``ci`` profile set both on CI (it also printed a reproduction blob, which fixed examples rerun
  on the same Python minor version don't need). The hook refuses a test that turns either back on, as a test's own
  ``suppress_health_check`` replaces the profile's list rather than adding to it.
- No local constants: Hypothesis also draws, on about one choice in twenty, literals it mines from every imported
  non-test module of this tree. That pool depends on what is imported, so a derandomized test drew different examples
  run from its own file than in the whole suite (4 of 5 fuzz tests measured, O193). ``load`` empties the pool.

What "fixed" doesn't promise: the same examples on another Python version. Between 3.12 and 3.14, 7 of the 32 property
tests drew different examples; all seven draw text, and each version ships its own Unicode tables, the likely cause. So
a failure reproduces on the Python minor version of the run that found it: the mini's gate runs 3.14, CI's
merge-blocking jobs run 3.12 and 3.14 (O188). A test's examples also move when its body or signature changes (for a
``@given`` nested in a test, its decorators too, since Hypothesis can't strip them from indented source), or when a data
file its strategy reads changes. On a failing run, how long Hypothesis shrinks reads the wall clock, so the minimal
example it reports can vary; the failure itself reproduces.

Private Hypothesis names this module relies on (6.170.15; a release that moves one makes ``load`` raise or the guard
tests in ``tests/test_hypothesis_profile.py`` fail, and the weekly drift job, O32, shows it):
``hypothesis.internal.conjecture.providers._get_local_constants`` and ``CONSTANTS_CACHE``,
``hypothesis.internal.constants_ast.Constants``, and the ``_hypothesis_internal_use_seed`` and
``_hypothesis_internal_use_settings`` attributes ``@given`` sets on a test.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any, Protocol

import pytest
from hypothesis import HealthCheck, is_hypothesis_test, settings
from hypothesis.internal.conjecture import providers
from hypothesis.internal.constants_ast import Constants

PROFILE = "overdrive"
_POOL = "_get_local_constants"
_NO_CONSTANTS = Constants()


def _no_local_constants() -> Constants:
    """The local-constants pool, emptied: a draw never depends on which modules are imported."""
    return _NO_CONSTANTS


def load() -> None:
    """Register and load the profile, and empty Hypothesis's local-constants pool; raise if the pool moved."""
    if not callable(getattr(providers, _POOL, None)) or not hasattr(providers, "CONSTANTS_CACHE"):
        raise RuntimeError(
            f"hypothesis.internal.conjecture.providers has no {_POOL} or CONSTANTS_CACHE in this Hypothesis release: "
            "find where it mines local constants now and empty that pool (O193), or a derandomized test's examples "
            "depend on its imports"
        )
    settings.register_profile(PROFILE, derandomize=True, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    settings.load_profile(PROFILE)
    setattr(providers, _POOL, _no_local_constants)
    providers.CONSTANTS_CACHE.cache.clear()  # a draw made before load mustn't keep the constants it cached


class _Item(Protocol):
    nodeid: str


def unfixed(tests: Iterable[tuple[str, object]]) -> list[str]:
    """Each Hypothesis test, of ``(name, function)`` pairs, that would draw examples the profile doesn't fix."""
    found: list[str] = []
    for name, test in tests:
        if not is_hypothesis_test(test):
            continue
        wrapped: Any = test  # @given's wrapper carries its settings and any @seed on these attributes
        if wrapped._hypothesis_internal_use_seed is not None:
            found.append(f"{name}: @seed replaces the profile's fixed examples")
            continue
        chosen = wrapped._hypothesis_internal_use_settings
        if not chosen.derandomize:
            found.append(f"{name}: derandomize=False draws new examples on every run")
        if chosen.deadline is not None:
            found.append(f"{name}: a deadline reads the wall clock; set deadline=None")
        if HealthCheck.too_slow not in chosen.suppress_health_check:
            found.append(f"{name}: suppress_health_check must hold HealthCheck.too_slow, which reads the wall clock")
    return found


def refuse_unfixed(items: Sequence[_Item]) -> None:
    """pytest's collection hook: refuse a run that collected a test drawing unfixed examples."""
    found = unfixed((item.nodeid, getattr(item, "obj", None)) for item in items)
    if found:
        raise pytest.UsageError("Hypothesis tests must draw fixed examples (O193):\n" + "\n".join(found))
