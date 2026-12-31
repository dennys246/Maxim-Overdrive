"""The machine a run is recorded on (`docs/design/boundaries.md` §6.3): the environment block of the intent log's
header. A replay on another environment is downgraded and says so, never refused, so this block is read-only
reporting: nothing the simulation computes reads it.

Python, numpy and scipy versions, the machine, the OS and its maths libraries' release (macOS's, which ships
Accelerate and libm; glibc's on Linux), the SIMD target each numpy loop runs on, the BLAS numpy was built against,
and the Unicode tables' version (``unicodedata.unidata_version``). The host's ``PYTHONHASHSEED``, which said nothing
about a run, is no longer recorded: the workers' seed derives from the header's run seed (O272). Which of these change
a run's bits is ``log_header.BIT_ENTRIES``. The BLAS
thread count needs ``threadpoolctl``, which the engine doesn't depend on, so it is recorded unknown (None); the
engine's commit and dirty flag are the caller's to give (a host built from a checkout knows them, an installed wheel
doesn't), and unknown otherwise.
"""

from __future__ import annotations

import platform
import unicodedata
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


def _os() -> str:
    """The OS and the release of the maths libraries it brings: macOS's version, or the C library's on Linux."""
    system = platform.system()
    if system == "Darwin":
        return f"macOS-{platform.mac_ver()[0] or 'unknown'}"
    if system == "Linux":
        library, version = platform.libc_ver()
        return f"Linux-{library or 'unknown'}-{version or 'unknown'}"
    return f"{system or 'unknown'}-{platform.release() or 'unknown'}"


def capture(*, engine_sha: str | None = None, dirty: bool | None = None) -> dict[str, object]:
    """This process's environment block (the header's ``ENVIRONMENT`` schema)."""
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "machine": platform.machine() or "unknown",
        "os": _os(),
        "cpu_features": digest(_dispatch()),
        "blas": _blas(),
        "blas_threads": None,
        "unidata_version": unicodedata.unidata_version,  # NFC and identity keys rest on its tables (§6.3)
        "engine_sha": engine_sha,
        "dirty": dirty,
    }
