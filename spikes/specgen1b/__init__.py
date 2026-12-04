"""Stage 1b of the spec generator spike (docs/design/research/specgen_spike/stage1b_brief.md). Throwaway spike code,
never imported by ``src/``.

Stage 1's modules (``spikes/specgen/``) are frozen and imported read-only, by their bare names (``protocol``,
``generate``, ``geometry``, ``score``), as stage 1's own code imports them; this package puts their directory on the
path once, here, so no stage 1b module edits or copies them.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE1 = HERE.parent / "specgen"
STAGE1_MODULES = ("generate", "geometry", "labelling", "protocol", "score")
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))  # appended, so stage 1's bare names can never shadow an installed module


def check_stage1(names: tuple[str, ...] = STAGE1_MODULES) -> None:
    """Each of stage 1's bare names resolves to stage 1's file, or the import is refused (delta 1, A7): an installed
    module of the same name is never silently used in its place."""
    for name in names:
        spec = importlib.util.find_spec(name)
        if spec is None or spec.origin is None or Path(spec.origin).resolve().parent != STAGE1.resolve():
            raise ImportError(
                f"{name!r} resolves to {None if spec is None else spec.origin}, not stage 1's in {STAGE1}"
            )


check_stage1()
