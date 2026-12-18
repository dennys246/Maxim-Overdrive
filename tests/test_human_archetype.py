"""The shipped human archetype is exactly what its generator derives from the cited anthropometry, so its numbers have
one source (``scripts/human_archetype.py``; O194 R2)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses resolve their module by name
    spec.loader.exec_module(module)
    return module


human_archetype = _script("human_archetype")


def test_the_committed_human_archetype_is_the_generator_s_output_byte_for_byte():
    # Regenerate with: .venv/bin/python scripts/human_archetype.py > content/bodies/human.yaml
    assert (ROOT / "content" / "bodies" / "human.yaml").read_text() == human_archetype.render()


def test_the_skin_has_seventeen_regions_whose_lund_and_browder_shares_make_the_whole():
    assert len(human_archetype.REGIONS) == 17
    assert sum(share for _, share, _ in human_archetype.REGIONS) == 100.0
    assert sum(n for _, _, n in human_archetype.REGIONS) == len(human_archetype.skin()) == 58


def test_the_crouch_drops_the_trunk_and_folds_the_legs_into_what_is_left():
    hip = human_archetype.CROTCH / 1000
    assert human_archetype.crouched((0.0, 0.0, 1.439)) == (0.0, 0.0, 1.439 - human_archetype.CROUCH_DROP)
    assert human_archetype.crouched((0.0, 0.0, hip / 2))[2] == (hip - human_archetype.CROUCH_DROP) / 2
