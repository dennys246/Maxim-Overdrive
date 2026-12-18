"""Derive the `human` archetype's site points from cited anthropometry, and print `content/bodies/human.yaml`.

`tests/test_human_archetype.py` holds the committed file to this output, so the numbers have one source. Run
`.venv/bin/python scripts/human_archetype.py > content/bodies/human.yaml` after editing a number here.

**Sources.** Lengths are 50th-percentile medians of ANSUR II's public male data (US Army, 2012; n = 4,082;
`ANSUR_II_MALE_Public.csv` from Penn State's OpenLab, read 2026-12-18), in millimetres unless noted. Each region's
share of the skin is Lund and Browder's adult column (1944). The skin's total area is DuBois and DuBois's formula
(1916) at the medians' stature and mass. The layer depths are those of `docs/design/research/sem_stimuli/
3_world_side.md` §1.1 (epidermis 0.1 mm, dermis 2 mm, subcutis 10 mm, Torvi and Dale's layer set), to be verified
against the paper when PR 3 validates tissue. **Derived (D)** and **[engineering]** values are marked where they're
set. The site geometry is a coarse shape model (spheres, cylinders and planes at the measured heights), ANALOG:
the drawn figure differs, and step 8 measures by how much (bodies.md §3.2).
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass

# ANSUR II male medians, mm (interpupillary breadth is in tenths of a mm in the file, mass in tenths of a kg)
STATURE, ACROMIAL, CERVICALE, CROTCH, KNEE = 1755, 1439, 1517, 845, 487
BIACROMIAL, SHOULDER_ELBOW, WRIST, HAND, FOOT, MALLEOLUS = 415, 363, 847, 193, 271, 73
CHEST_DEPTH, WAIST_DEPTH, HIP_BREADTH, HEAD_BREADTH, HEAD_LENGTH, TRAGION_TOP = 253, 234, 344, 154, 200, 131
NECK_C, ARM_C, FOREARM_C, THIGH_C, CALF_C = 395, 357, 310, 624, 392
INTERPUPILLARY_MM, MASS_KG = 64.0, 84.6
ARM_MM = 698.25  # D: the per-subject median of (span - biacromial breadth) / 2, shoulder to fingertip

AREA_M2 = 0.007184 * MASS_KG**0.425 * (STATURE / 10) ** 0.725  # DuBois and DuBois (1916), stature in cm
DEPTHS_M = (0.0001, 0.0021, 0.0121)  # each layer's bottom: 0.1 mm, then 2 mm, then 10 mm more
RADIUS_M, STAND_M, CROUCH_M = 0.25, 1.8, 1.2  # [engineering]: tile_and_client.md §2.1's cylinder; crouch, O173 R2
STAND_SPEED, CROUCH_SPEED = 1.4, 0.7  # m/s: tile §2.1's walk (from memory, to verify); crouched [engineering]
STAND_LEAN, CROUCH_LEAN = 0.2, 0.3  # m beyond the arm [engineering] (O194 R2: reach is arm plus lean)
GAZE_YAW, GAZE_PITCH = (-1.57, 1.57), (-0.87, 0.79)  # rad, head and eyes [engineering], cited with sight's first row
CROUCH_DROP = 0.6  # m: the trunk's fall into the crouch [engineering]; the legs fold beneath it (ANALOG)

# (region, Lund and Browder adult share in %, points): sem_stimuli.md §3.1's 17 regions, 58 points
REGIONS = (
    *(("head", 7.0, 6), ("neck", 2.0, 2), ("trunk_front", 13.0, 4), ("trunk_back", 13.0, 4), ("buttocks", 6.0, 2)),
    *(
        (f"{part}_{side}", share, n)
        for side in ("left", "right")
        for part, share, n in (("upper_arm", 4.0, 4), ("forearm", 3.0, 4), ("hand", 2.5, 2))
    ),
    *(
        (f"{part}_{side}", share, n)
        for side in ("left", "right")
        for part, share, n in (("thigh", 9.5, 4), ("lower_leg", 7.0, 4), ("foot", 3.5, 2))
    ),
)


@dataclass(frozen=True)
class Point:
    id: str
    at: tuple[float, float, float]  # m, standing
    normal: tuple[float, float, float]
    region: str = ""


def _m(mm: float) -> float:
    return mm / 1000


def _unit(*v: float) -> tuple[float, float, float]:
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n, v[2] / n)


def _ring(region: str, centre: tuple[float, float, float], circumference_mm: float) -> list[Point]:
    """Four points around a limb's cylinder (front, outside, back, inside), at its mid-height."""
    r, side = _m(circumference_mm) / (2 * math.pi), 1.0 if region.endswith("left") else -1.0
    dirs = ((1.0, 0.0), (0.0, side), (-1.0, 0.0), (0.0, -side))
    x, y, z = centre
    return [
        Point(f"{region}_{i}", (x + r * dx, y + r * dy, z), (dx, dy, 0.0), region) for i, (dx, dy) in enumerate(dirs)
    ]


def _head() -> list[Point]:
    cz, rx, ry = _m(STATURE - TRAGION_TOP), _m(HEAD_LENGTH) / 2, _m(HEAD_BREADTH) / 2
    dirs = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0.7071, 0, -0.7071))
    return [Point(f"head_{i}", (rx * d[0], ry * d[1], cz + rx * d[2]), _unit(*d), "head") for i, d in enumerate(dirs)]


def _trunk() -> list[Point]:
    neck_z, neck_r = _m(CERVICALE + STATURE - TRAGION_TOP) / 2 - 0.06, _m(NECK_C) / (2 * math.pi)
    out = [Point(f"neck_{i}", (s * neck_r, 0.0, neck_z), (s, 0.0, 0.0), "neck") for i, s in enumerate((1.0, -1.0))]
    for region, x, nx in (("trunk_front", _m(CHEST_DEPTH) / 2, 1.0), ("trunk_back", -_m(CHEST_DEPTH) / 2, -1.0)):
        spots = ((y, z) for z in (_m(ACROMIAL) - 0.15, _m(CROTCH) + 0.2) for y in (0.08, -0.08))
        out += [Point(f"{region}_{i}", (x, y, z), (nx, 0.0, 0.0), region) for i, (y, z) in enumerate(spots)]
    seat = ((-_m(WAIST_DEPTH) / 2, y, _m(CROTCH) + 0.05) for y in (0.08, -0.08))
    return out + [Point(f"buttocks_{i}", at, (-1.0, 0.0, 0.0), "buttocks") for i, at in enumerate(seat)]


def _limbs(side: str) -> list[Point]:
    s = 1.0 if side == "left" else -1.0
    shoulder_y, hip_y, elbow_z = s * _m(BIACROMIAL) / 2, s * _m(HIP_BREADTH) / 4, _m(ACROMIAL - SHOULDER_ELBOW)
    out = _ring(f"upper_arm_{side}", (0.0, shoulder_y, (elbow_z + _m(ACROMIAL)) / 2), ARM_C)
    out += _ring(f"forearm_{side}", (0.0, shoulder_y, (elbow_z + _m(WRIST)) / 2), FOREARM_C)
    hand_z = _m(WRIST - HAND / 2)
    out += [
        Point(f"hand_{side}_{i}", (0.0, shoulder_y + d * 0.015, hand_z), (0.0, d, 0.0), f"hand_{side}")
        for i, d in enumerate((s, -s))
    ]
    out += _ring(f"thigh_{side}", (0.0, hip_y, _m(CROTCH + KNEE) / 2), THIGH_C)
    out += _ring(f"lower_leg_{side}", (0.0, hip_y, _m(KNEE + MALLEOLUS) / 2), CALF_C)
    foot = ((_m(FOOT) / 4, hip_y, _m(MALLEOLUS) / 2), (_m(FOOT) / 4, hip_y, 0.0))
    normals = (_unit(0.6, 0.0, 0.8), (0.0, 0.0, -1.0))
    return out + [
        Point(f"foot_{side}_{i}", at, n, f"foot_{side}") for i, (at, n) in enumerate(zip(foot, normals, strict=True))
    ]


def skin() -> list[Point]:
    """The 58 skin points, standing, in region order."""
    found = _head() + _trunk() + _limbs("left") + _limbs("right")
    by_region = {r: [p for p in found if p.region == r] for r, _, _ in REGIONS}
    assert all(len(by_region[r]) == n for r, _, n in REGIONS), "a region has the wrong number of points"
    return [p for r, _, _ in REGIONS for p in by_region[r]]


def other_sets() -> dict[str, list[Point]]:
    """Every site set but skin, standing."""
    face_x, eye_z, half_eyes = _m(HEAD_LENGTH) / 2, _m(STATURE - TRAGION_TOP) + 0.01, INTERPUPILLARY_MM / 2000
    shoulder = _m(BIACROMIAL) / 2
    return {
        "eyes": [
            Point(f"eye_{s}", (face_x, y, eye_z), (1.0, 0.0, 0.0))
            for s, y in (("left", half_eyes), ("right", -half_eyes))
        ],
        "ears": [
            Point(f"ear_{s}", (0.0, y, eye_z - 0.02), (0.0, n, 0.0))
            for s, y, n in (("left", _m(HEAD_BREADTH) / 2, 1.0), ("right", -_m(HEAD_BREADTH) / 2, -1.0))
        ],
        "nostrils": [Point("nostrils", (face_x, 0.0, eye_z - 0.05), _unit(0.5, 0.0, -0.87))],
        "mouth": [Point("mouth", (face_x - 0.005, 0.0, eye_z - 0.075), (1.0, 0.0, 0.0))],
        "head": [Point("head", (0.0, 0.0, _m(STATURE - TRAGION_TOP)), (0.0, 0.0, 1.0))],
        "joints": [
            Point(f"shoulder_{s}", (0.0, y, _m(ACROMIAL)), (0.0, n, 0.0))
            for s, y, n in (("left", shoulder, 1.0), ("right", -shoulder, -1.0))
        ],
        "body": [Point("body", (0.0, 0.0, _m(CROTCH) + 0.15), (0.0, 0.0, 1.0))],
    }


def crouched(at: tuple[float, float, float]) -> tuple[float, float, float]:
    """A standing point in the crouch: above the hips it falls by CROUCH_DROP; below, the legs fold into what's left
    (a vertical squash, ANALOG, so normals are kept)."""
    hip = _m(CROTCH)
    z = at[2] - CROUCH_DROP if at[2] >= hip else at[2] * (hip - CROUCH_DROP) / hip
    return (at[0], at[1], z)


def _v(v: tuple[float, ...]) -> str:
    return "[" + ", ".join(f"{x:.4f}" for x in v) + "]"


def _poses(sets: dict[str, list[Point]], posture: str) -> list[str]:
    out = ["    poses:"]
    for name, points in sets.items():
        out.append(f"      {name}:")
        for p in points:
            at = crouched(p.at) if posture == "crouch" else p.at
            out.append(f"        {p.id}: {{at_m: {_v(at)}, normal: {_v(p.normal)}}}")
    return out


def render() -> str:
    """content/bodies/human.yaml."""
    points = skin()
    sets = {"skin": points, **other_sets()}
    area = {r: AREA_M2 * share / 100 / n for r, share, n in REGIONS}
    lines = [
        "# The human archetype (bodies.md §3; sem_stimuli.md §3.1). Generated by scripts/human_archetype.py, whose",
        "# docstring cites every number; edit that, never this file. Shoulders and reach: O194.",
        "version: 1",
        f"radius_m: {RADIUS_M}",
        f"gaze: {{yaw_rad: {list(GAZE_YAW)}, pitch_rad: {list(GAZE_PITCH)}}}",
        "sites:",
        "  skin:",
        *(
            f"    - {{id: {p.id}, region: {p.region}, area_m2: {area[p.region]:.5f}, depths_m: {list(DEPTHS_M)}}}"
            for p in points
        ),
        *(f"  {name}: [{', '.join(f'{{id: {p.id}}}' for p in pts)}]" for name, pts in sets.items() if name != "skin"),
        "postures:",
    ]
    for posture, height, speed, lean in (
        ("stand", STAND_M, STAND_SPEED, STAND_LEAN),
        ("crouch", CROUCH_M, CROUCH_SPEED, CROUCH_LEAN),
    ):
        lines += [
            f"  {posture}:",
            f"    height_m: {height}",
            f"    speed_m_s: {speed}",
            f"    reach_m: {round(ARM_MM / 1000 + lean, 6)}",
        ]
        lines += _poses(sets, posture)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(render())
