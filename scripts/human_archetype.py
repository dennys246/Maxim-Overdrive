"""Derive the `human` archetype's site points from cited anthropometry, and print `content/bodies/human.yaml`.

`tests/test_human_archetype.py` holds the committed file to this output, so the numbers have one source. Run
`.venv/bin/python scripts/human_archetype.py > content/bodies/human.yaml` after editing a number here.

**Sources.** Lengths are 50th-percentile medians of ANSUR II's public male data (US Army, 2012; n = 4,082;
`ANSUR_II_MALE_Public.csv` from Penn State's OpenLab, read 2026-12-18), in millimetres unless noted. Each region's
share of the skin is Lund and Browder's adult column (1944). The skin's total area is DuBois and DuBois's formula
(1916) at the medians' stature and mass. The layer thicknesses are those of `docs/design/research/sem_stimuli/
3_world_side.md` §1.1 (epidermis 0.1 mm, dermis 2 mm, subcutis 10 mm: Torvi and Dale 1994 as Jasiński 2003
tabulates them, checked against Jasiński only, `physics_spike/body.md` §3; an unnamed secondary source gave their
subcutis as 18 mm, and Torvi's epidermis is recorded elsewhere as 80 µm), unsourced until read at Torvi and Dale. Reach
(O194 R2, O214 R1) is the arm, ANSUR II's derived dimension D34
(Vertical Grip Reach Down: acromion to the centre of a gripped dowel, standing, arm hanging; acromial height less
wrist height plus 69.7 mm, NATICK/TR-15/007), plus a lean: standing, Duncan et al. (1990)'s Functional Reach for men
aged 20 to 40, read through a secondary source; crouched, `[engineering]`. The Known gap
`docs/known_gaps/the-human-archetypes-lean-and-crouch-are-not-from-cited-data.md` names each uncited number.
**Derived (D)** and **[engineering]** values are marked where they're set. The site geometry is a coarse shape model
(spheres, cylinders and planes at the measured heights), ANALOG: the drawn figure differs, and step 8 measures by how
much (bodies.md §3.2).
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass

# ANSUR II male medians, mm (interpupillary breadth is in tenths of a mm in the file, mass in tenths of a kg)
STATURE, ACROMIAL, CERVICALE, CROTCH, KNEE = 1755, 1439, 1517, 845, 487
BIACROMIAL, SHOULDER_ELBOW, WRIST, HAND, FOOT, MALLEOLUS = 415, 363, 847, 193, 271, 73
CHEST_DEPTH, BUTTOCK_DEPTH, HIP_BREADTH, HEAD_BREADTH, HEAD_LENGTH, TRAGION_TOP = 253, 246, 344, 154, 200, 131
# ANSUR's arm girths are flexed (biceps and forearm, flexed), its only ones: they overstate a relaxed limb's radius
NECK_C, ARM_FLEXED_C, FOREARM_FLEXED_C, LOWER_THIGH_C, CALF_C = 395, 357, 310, 408, 392
INTERPUPILLARY_MM, MASS_KG = 64.0, 84.6
GRIP_MM = 662.7  # D34, Vertical Grip Reach Down: the per-subject median of acromial - wrist height + 69.7 mm

AREA_M2 = 0.007184 * MASS_KG**0.425 * (STATURE / 10) ** 0.725  # DuBois and DuBois (1916), stature in cm
DEPTHS_M = (0.0001, 0.0021, 0.0121)  # each layer's bottom: 0.1 mm, then 2 mm, then 10 mm more
# The heat store (bodies.md §3.1, O277 C1). Specific heat: Xu, Rioux and Castellani (2023), Temperature 10(2):235,
# abstract: about 2.98 kJ/(kg K) calculated (2.44-3.39), the common 3.47 never measured. Emissivity: Steketee (1973),
# read through two reviews. Each layer's rho c: Gowrishankar et al. (2004), BioMed Eng OnLine 3:42, Table 1, citing
# Torvi and Dale (1994), secondary: epidermis 1200 x 3590, dermis 1200 x 3300, subcutis 1000 x 2675 J/(m3 K); the one
# skin node's (O201) is their mean weighted by this archetype's layer thicknesses (D).
SPECIFIC_HEAT_J_KG_K, SKIN_EMISSIVITY = 2980.0, 0.98
RADIATING_FRACTION = 0.73  # Ar/AD standing: Fanger 1970, as de Dear et al. 1997 quote it (O279 amendment 9)
BASAL_W = 80.0  # basal metabolism: no primary source found (known_gaps/warmth-s-unsourced-body-values.md)
LAYER_RHO_C = (1200 * 3590, 1200 * 3300, 1000 * 2675)
_THICKNESS_M = (DEPTHS_M[0], DEPTHS_M[1] - DEPTHS_M[0], DEPTHS_M[2] - DEPTHS_M[1])
SKIN_RHO_C = sum(t * rc for t, rc in zip(_THICKNESS_M, LAYER_RHO_C, strict=True)) / DEPTHS_M[-1]
PROVENANCE = {  # each thermal value's record (the owner, 2026-12-23: cited, or marked unsourced)
    "mass_kg": ("primary", "ANSUR II male public data (US Army, 2012), median"),
    "specific_heat_j_kg_k": ("primary", "Xu, Rioux and Castellani 2023, Temperature 10(2):235 (abstract)"),
    "skin_emissivity": ("secondhand", "Steketee 1973, read through two reviews"),
    "radiating_fraction": (
        "secondhand",
        "Ar/AD 0.73 standing, Fanger 1970, as de Dear et al. 1997 (Int J Biometeorol 40) quote it",
    ),
    "skin_rho_c_j_m3_k": (  # unsourced as its depths are (O287)
        "unsourced",
        "the layers' rho c, Gowrishankar 2004 Table 1 citing Torvi and Dale 1994 (secondhand), weighted by the layer"
        " thicknesses 0.1, 2 and 10 mm (unsourced, known gap)",
    ),
    "basal_metabolic_w": ("unsourced", "about 80 W, from memory; no primary source found (known gap)"),
}
# every skin point's depths, one record (O287): the primary not read (known_gaps/warmth-s-unsourced-body-values.md)
DEPTHS_PROVENANCE = (
    "unsourced",
    "layer thicknesses 0.1, 2 and 10 mm: Torvi and Dale 1994 as Jasinski 2003 tabulates them, checked against"
    " Jasinski only (docs/design/research/physics_spike/body.md §3), Torvi and Dale not read; an unnamed secondary"
    " source gave their subcutis as 18 mm, and Torvi's epidermis is recorded elsewhere as 80 um"
    " (docs/plans/checklists.md, Physics N7)",
)
RADIUS_M, STAND_M, CROUCH_M = 0.25, 1.8, 1.2  # [engineering]: tile_and_client.md §2.1's cylinder; crouch, O173 R2
STAND_SPEED, CROUCH_SPEED = 1.4, 0.7  # m/s: tile §2.1's walk (from memory, to verify); crouched [engineering]
# m beyond the arm: standing, Duncan et al. (1990), J Gerontol 45(6) M192, men 20-40, mean 16.73 in, through a
# secondary source and unverified against the paper (the Known gap); crouched, [engineering] (no cited source found)
STAND_LEAN, CROUCH_LEAN = 0.425, 0.3
GAZE_YAW, GAZE_PITCH = (-1.57, 1.57), (-0.87, 0.79)  # rad, head and eyes [engineering], cited with sight's first row
CROUCH_DROP = 0.6  # m: the trunk's fall into the crouch [engineering], no cited source (the Known gap); ANALOG
# [engineering] offsets of the coarse shape model, uncited: each is a guess at where a site sits on the measured body
NECK_BELOW, TRUNK_BELOW_SHOULDER, TRUNK_ABOVE_CROTCH, TRUNK_Y = 0.06, 0.15, 0.2, 0.08
SEAT_ABOVE_CROTCH, BODY_ABOVE_CROTCH, HAND_HALF = 0.05, 0.15, 0.015
EYE_ABOVE_TRAGION, NOSTRILS_BELOW_EYES, MOUTH_BELOW_EYES, MOUTH_BEHIND_FACE = 0.01, 0.05, 0.075, 0.005
LEG_Y_OF_HIP, FOOT_X_OF_FOOT = 0.25, 0.25  # each leg's axis, and the foot's points, as shares of the breadth or length
CHIN = (0.7071, 0.0, -0.7071)  # head_5's direction on the ellipsoid: under the jaw, forward and down
INSTEP, NOSTRILS_FACING = (0.6, 0.0, 0.8), (0.5, 0.0, -0.87)  # normals: the instep's, and the nostrils' (forward, down)

# (region, Lund and Browder adult share in %, points): sem_stimuli.md §3.1's 17 regions, 58 points. "buttocks" is
# Lund and Browder's two buttocks (2.5 each) with the genitalia (1) folded in, as the research table does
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
    """An ellipsoid centred at the tragion's height: its semi-axes are half the head's length and breadth, and the
    tragion-to-top height, so its top is the stature."""
    cz, rx, ry, rz = _m(STATURE - TRAGION_TOP), _m(HEAD_LENGTH) / 2, _m(HEAD_BREADTH) / 2, _m(TRAGION_TOP)
    dirs = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), CHIN)
    return [Point(f"head_{i}", (rx * d[0], ry * d[1], cz + rz * d[2]), _unit(*d), "head") for i, d in enumerate(dirs)]


def _trunk() -> list[Point]:
    neck_z, neck_r = _m(CERVICALE + STATURE - TRAGION_TOP) / 2 - NECK_BELOW, _m(NECK_C) / (2 * math.pi)
    out = [Point(f"neck_{i}", (s * neck_r, 0.0, neck_z), (s, 0.0, 0.0), "neck") for i, s in enumerate((1.0, -1.0))]
    for region, x, nx in (("trunk_front", _m(CHEST_DEPTH) / 2, 1.0), ("trunk_back", -_m(CHEST_DEPTH) / 2, -1.0)):
        rows = (_m(ACROMIAL) - TRUNK_BELOW_SHOULDER, _m(CROTCH) + TRUNK_ABOVE_CROTCH)
        spots = ((y, z) for z in rows for y in (TRUNK_Y, -TRUNK_Y))
        out += [Point(f"{region}_{i}", (x, y, z), (nx, 0.0, 0.0), region) for i, (y, z) in enumerate(spots)]
    seat = ((-_m(BUTTOCK_DEPTH) / 2, y, _m(CROTCH) + SEAT_ABOVE_CROTCH) for y in (TRUNK_Y, -TRUNK_Y))
    return out + [Point(f"buttocks_{i}", at, (-1.0, 0.0, 0.0), "buttocks") for i, at in enumerate(seat)]


def _limbs(side: str) -> list[Point]:
    """Each arm segment's outer face is on the 0.25 m cylinder ([engineering], O214 R9): ANSUR's chest or waist
    half-breadth plus the segment's diameter is wider than the cylinder, so the inner points overlap the trunk by
    8 mm (upper arm) and 11 mm (forearm), which the Known gap records."""
    s = 1.0 if side == "left" else -1.0
    hip_y, elbow_z = s * _m(HIP_BREADTH) * LEG_Y_OF_HIP, _m(ACROMIAL - SHOULDER_ELBOW)
    arm_y = s * (RADIUS_M - _m(ARM_FLEXED_C) / (2 * math.pi))
    forearm_y = s * (RADIUS_M - _m(FOREARM_FLEXED_C) / (2 * math.pi))
    out = _ring(f"upper_arm_{side}", (0.0, arm_y, (elbow_z + _m(ACROMIAL)) / 2), ARM_FLEXED_C)
    out += _ring(f"forearm_{side}", (0.0, forearm_y, (elbow_z + _m(WRIST)) / 2), FOREARM_FLEXED_C)
    hand_z = _m(WRIST - HAND / 2)
    out += [
        Point(f"hand_{side}_{i}", (0.0, forearm_y + d * HAND_HALF, hand_z), (0.0, d, 0.0), f"hand_{side}")
        for i, d in enumerate((s, -s))
    ]
    # at mid-thigh, the lower thigh's girth (measured above the knee), [engineering]: it keeps the two rings apart
    # (Physics N5) but understates mid-thigh's radius, by about 17 mm against the furrow's and its mean (INFERRED)
    out += _ring(f"thigh_{side}", (0.0, hip_y, _m(CROTCH + KNEE) / 2), LOWER_THIGH_C)
    out += _ring(f"lower_leg_{side}", (0.0, hip_y, _m(KNEE + MALLEOLUS) / 2), CALF_C)
    foot_x = _m(FOOT) * FOOT_X_OF_FOOT
    foot = ((foot_x, hip_y, _m(MALLEOLUS) / 2), (foot_x, hip_y, 0.0))
    normals = (_unit(*INSTEP), (0.0, 0.0, -1.0))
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
    tragion_z = _m(STATURE - TRAGION_TOP)
    face_x, eye_z, half_eyes = _m(HEAD_LENGTH) / 2, tragion_z + EYE_ABOVE_TRAGION, INTERPUPILLARY_MM / 2000
    shoulder = _m(BIACROMIAL) / 2
    return {
        "eyes": [
            Point(f"eye_{s}", (face_x, y, eye_z), (1.0, 0.0, 0.0))
            for s, y in (("left", half_eyes), ("right", -half_eyes))
        ],
        "ears": [
            Point(f"ear_{s}", (0.0, y, tragion_z), (0.0, n, 0.0))
            for s, y, n in (("left", _m(HEAD_BREADTH) / 2, 1.0), ("right", -_m(HEAD_BREADTH) / 2, -1.0))
        ],
        "nostrils": [Point("nostrils", (face_x, 0.0, eye_z - NOSTRILS_BELOW_EYES), _unit(*NOSTRILS_FACING))],
        "mouth": [Point("mouth", (face_x - MOUTH_BEHIND_FACE, 0.0, eye_z - MOUTH_BELOW_EYES), (1.0, 0.0, 0.0))],
        "head": [Point("head", (0.0, 0.0, tragion_z), (0.0, 0.0, 1.0))],
        "joints": [
            Point(f"shoulder_{s}", (0.0, y, _m(ACROMIAL)), (0.0, n, 0.0))
            for s, y, n in (("left", shoulder, 1.0), ("right", -shoulder, -1.0))
        ],
        "body": [Point("body", (0.0, 0.0, _m(CROTCH) + BODY_ABOVE_CROTCH), (0.0, 0.0, 1.0))],
    }


def crouched(at: tuple[float, float, float]) -> tuple[float, float, float]:
    """A standing point in the crouch: above the hips it falls by CROUCH_DROP; below, it is squashed into what's left
    (a vertical squash by standing height, not by segment: ANALOG, so normals are kept, and the hands, which hang
    below the hips, are squashed with the legs while the forearms drop rigidly)."""
    hip = _m(CROTCH)
    z = at[2] - CROUCH_DROP if at[2] >= hip else at[2] * (hip - CROUCH_DROP) / hip
    return (at[0], at[1], z)


def _v(v: tuple[float, ...]) -> str:
    return "[" + ", ".join(f"{x:.4f}" for x in v) + "]"


def _poses(sets: dict[str, list[Point]], posture: str) -> list[str]:
    out = ["    poses:"]  # under a list item: six spaces in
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
        "version: 3",
        f"radius_m: {RADIUS_M}",
        f"mass_kg: {MASS_KG}",
        f"specific_heat_j_kg_k: {SPECIFIC_HEAT_J_KG_K}",
        f"skin_emissivity: {SKIN_EMISSIVITY}",
        f"radiating_fraction: {RADIATING_FRACTION}",
        f"skin_rho_c_j_m3_k: {round(SKIN_RHO_C)}",
        f"basal_metabolic_w: {BASAL_W}",
        "provenance:",
        *(f'  {k}: {{tag: {tag}, source: "{source}"}}' for k, (tag, source) in PROVENANCE.items()),
        f"gaze: {{yaw_rad: {list(GAZE_YAW)}, pitch_rad: {list(GAZE_PITCH)}}}",
        "sites:",
        "  skin:",
        *(
            f"    - {{id: {p.id}, region: {p.region}, area_m2: {area[p.region]:.5f}, depths_m: {list(DEPTHS_M)}}}"
            for p in points
        ),
        f'  provenance: {{"skin[*].depths_m": {{tag: {DEPTHS_PROVENANCE[0]}, source: "{DEPTHS_PROVENANCE[1]}"}}}}',
        *(f"  {name}: [{', '.join(f'{{id: {p.id}}}' for p in pts)}]" for name, pts in sets.items() if name != "skin"),
        "postures:",
    ]
    for posture, height, speed, lean in (
        ("stand", STAND_M, STAND_SPEED, STAND_LEAN),
        ("crouch", CROUCH_M, CROUCH_SPEED, CROUCH_LEAN),
    ):
        lines += [
            f"  - name: {posture}",
            f"    height_m: {height}",
            f"    speed_m_s: {speed}",
            f"    reach_m: {round(GRIP_MM / 1000 + lean, 6)}",
        ]
        lines += _poses(sets, posture)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.write(render())
