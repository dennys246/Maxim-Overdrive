"""Real Maxim stays off the test process (checklists "Real Maxim stays off the test process", TB-S4; agents part 2):
a real-Maxim agent is built only inside a spawned worker, with the allowlist and the offline latch, so no test may
leave Maxim's agent or runtime packages imported in pytest's own process. ``tests/conftest.py`` checks after every
test; the SEM mirror's ``maxim.embodiment`` is the membrane's, and allowed."""

from __future__ import annotations

from collections.abc import Iterable

AGENT_PACKAGES = ("maxim.runtime", "maxim.agents")


def leaked(modules: Iterable[str]) -> list[str]:
    """The modules of ``modules`` (``sys.modules``' names) that belong to Maxim's agent or runtime packages."""
    return sorted(m for m in modules if any(m == p or m.startswith(p + ".") for p in AGENT_PACKAGES))
