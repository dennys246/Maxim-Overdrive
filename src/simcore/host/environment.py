"""The machine a run is recorded on (`docs/design/boundaries.md` §6.3): the environment block of the intent log's
header. A replay on another environment is downgraded and says so, never refused, so this block is read-only
reporting: nothing the simulation computes reads it.

Python, numpy and scipy versions, the machine, the SIMD target each numpy loop runs on, the BLAS it was built against,
and the worker's ``PYTHONHASHSEED``. The BLAS thread count needs ``threadpoolctl``, which the engine doesn't depend
on, so it is recorded unknown (None); the engine's commit and dirty flag are the caller's to give (a host built from
a checkout knows them, an installed wheel doesn't), and unknown otherwise.
"""

from __future__ import annotations

import os
import platform
from collections.abc import Mapping

import numpy as np
import scipy
from numpy.lib.introspect import opt_func_info

from simcore.core.digest import digest

__all__ = ["capture"]


def _dispatch() -> dict[str, dict[str, str]]:
    """Which SIMD target each numpy loop runs on this CPU (numpy's public ``opt_func_info``): the CPU features that
    decide how numpy computes, by function and signature."""
    found: Mapping[str, Mapping[str, Mapping[str, str]]] = opt_func_info()
    return {name: {sig: t["current"] for sig, t in sigs.items()} for name, sigs in found.items()}


def _blas() -> str:
    build: Mapping[str, Mapping[str, Mapping[str, object]]] = np.show_config(mode="dicts")  # type: ignore[assignment]
    blas = build["Build Dependencies"]["blas"]
    return f"{blas['name']} {blas['version']}"


def capture(*, engine_sha: str | None = None, dirty: bool | None = None) -> dict[str, object]:
    """This process's environment block (the header's ``ENVIRONMENT`` schema)."""
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "machine": platform.machine(),
        "cpu_features": digest(_dispatch()),
        "blas": _blas(),
        "blas_threads": None,
        "hash_seed": os.environ.get("PYTHONHASHSEED"),
        "engine_sha": engine_sha,
        "dirty": dirty,
    }
