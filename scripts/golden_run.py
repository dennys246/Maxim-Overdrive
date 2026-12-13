"""Render the goldens and the rendered checks, and judge them (client_rendering.md §2, §6; B7, T12). The golden job.

It runs inside the golden image (ci/godot-golden/run.sh), and reuses the gate's own Godot handling so the two can't
drift (S2A-S1): ``godot_check.run_godot`` (per-user directories in the work directory, an outer timeout) and its
scans. Godot's exit status is never trusted alone.

1. A copy of client/, as a fresh checkout has it, is imported headless (``godot_check.import_step``), so a scene may
   use any ``class_name`` and imported asset (S2E-S1).
2. Each scene is drawn under Xvfb with ``DRAW``; any error line, a timeout, a non-zero exit, a missing PNG or a
   driver other than the one asked for fails it. ``client/tests/golden.tscn`` draws ``SHOTS`` from the snapshot
   fixtures; ``cutaway_check.tscn`` draws the cut-away pairs.
3. The judges: each tier's shaded frame against its golden (``golden_compare.judge``, keyed by the build the log
   names, or across renderers for the Windows job), and the measured checks (``golden_measures``): the cut-away,
   never colour alone, and tier agreement. The measured checks hold on any renderer, so the owner's Mac runs them
   too; goldens are recorded only in the golden image.

The frames, logs and ΔE images land in ``--out``, which CI keeps as an artifact, so a new golden comes from CI's own
output. ``--no-xvfb`` draws in the current display instead (the owner's Mac, advisory): the goldens are not judged,
since only the CI image's build is keyed, and the exit status is the measured checks'. The Windows job (O169) adds
``--rendering-driver opengl3_angle``, ANGLE on Direct3D 11, and ``--cross-renderer``, which holds its frames to the
llvmpipe goldens of the same Godot version at the same tolerance.

Run: ``python scripts/golden_run.py --out <dir> [--godot <binary>] [--no-xvfb] [--rendering-driver <driver>]
[--cross-renderer]`` (exit 1 on any finding).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import godot_check as gc
import golden_compare
import golden_fuel
import golden_measures as gm
import golden_stability

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / "client"
GOLDENS = CLIENT / "tests" / "goldens"
# Xvfb is an X server that draws into memory: Godot's Linux build has no surfaceless GL mode, so it needs a display.
XVFB = ("xvfb-run", "-a", "-s", "-screen 0 1280x720x24")
DRAW = (
    "--audio-driver", "Dummy", "--rendering-method", "gl_compatibility", "--fixed-fps", "60",
    "--resolution", "1280x720",
)  # fmt: skip
# Native OpenGL (the golden image's llvmpipe, a Mac, most Windows GPUs), or ANGLE translating to Direct3D 11, which
# Godot falls back to on Windows GPUs with weak OpenGL drivers; the Windows job draws through ANGLE (B40 item 4).
DRIVERS = ("opengl3", "opengl3_angle")


# How the shaded frames are judged: against the goldens keyed by this build (the golden image), against the llvmpipe
# goldens of its Godot version from another renderer (the Windows job, O169), or not at all (a Mac, advisory).
Judging = Literal["build", "cross-renderer", "none"]


@dataclass(frozen=True)
class Display:
    """How Godot draws: under ``wrapper`` (``XVFB``, or nothing for the current display) through ``driver``."""

    wrapper: tuple[str, ...]
    driver: str


GOLDEN_SCENE = "res://tests/golden.tscn"
CUTAWAY_SCENE = "res://tests/cutaway_check.tscn"
STABILITY_SCENE = "res://tests/stability_check.tscn"
# The shaded frames judged against goldens, per tier: goldens/<build key>/<tier>/<scene>.png.
GOLDEN_SCENES = ("fire", "fuel")
TIERS = gm.TIERS
# The fuel shots' scene: the cold alley with golden_fuel's fixture, the one the fuel checks read.
FUEL_SCENE = f"alley_cold+{golden_fuel.FIXTURE_NAME}"
# (frame name, fixture, tier, pass): every tier's shaded fire and fuel frames are goldens; every tier's cold frame and
# masks feed its never-colour-alone check, and the fuel frames feed client_objects.md §7.2's fuel checks.
SHOTS = tuple(
    shot
    for tier in TIERS
    for shot in (
        (f"fire-{tier}.png", "alley_fire", tier, "shaded"),
        (f"cold-{tier}.png", "alley_cold", tier, "shaded"),
        (f"fire-{tier}-crack_mask.png", "alley_fire", tier, "crack_mask"),
        (f"fire-{tier}-glow_mask.png", "alley_fire", tier, "glow_mask"),
        (f"fuel-{tier}.png", FUEL_SCENE, tier, "shaded"),
        (f"fuel-{tier}-noflame.png", FUEL_SCENE, tier, "shaded_noflame"),
        (f"fuel-{tier}-fuel_mask.png", FUEL_SCENE, tier, "fuel_mask"),
        (f"fuel-{tier}-flame_mask.png", FUEL_SCENE, tier, "flame_mask"),
        (f"fuel-{tier}-update.png", FUEL_SCENE, tier, "shaded_update"),
    )
)


def draw(
    godot: str, project: Path, scene: str, user_args: list[str], *, home: Path, timeout_s: float, display: Display
) -> tuple[list[str], str]:
    """Draw one scene with ``user_args`` after ``--``; returns (findings, log). Prints the call's wall time, so a scene
    creeping towards the timeout shows before it crosses it."""
    args = [*DRAW, "--rendering-driver", display.driver, "--path", str(project), scene, "--", *user_args]
    start = time.monotonic()
    run = gc.run_godot(godot, f"draw {scene}", args, home=home, timeout_s=timeout_s, wrapper=display.wrapper)
    print(f"golden_run: {scene} took {time.monotonic() - start:.1f} s of {timeout_s:g} s")
    found = gc.error_findings(run) + gc.exit_findings(run) + driver_findings(run, display.driver)
    return found, "\n".join(run.lines)


def driver_findings(run: gc.Run, driver: str) -> list[str]:
    """Held to the driver Godot's renderer line names, not the one asked for: without OpenGL 3.3, Godot falls back
    from opengl3 to ANGLE with only a warning, which the error scan passes (measured on windows-2025)."""
    api = next((line.strip() for line in run.lines if line.startswith("OpenGL API ")), None)
    if api is None:
        return [f"{run.step}: Godot printed no OpenGL API line, so the driver that drew is unknown"]
    if ("ANGLE" in api) != (driver == "opengl3_angle"):
        return [f"{run.step}: asked for {driver}, but Godot drew through {api}"]
    return []


def golden_findings(log: str, out: Path, *, cross_renderer: bool) -> list[str]:
    """Each tier's shaded frames against ``goldens/<key>/<tier>/{fire,fuel}.png`` (``golden_compare.judge``)."""
    found = []
    for tier in TIERS:
        for scene in GOLDEN_SCENES:
            png, name = out / f"{scene}-{tier}.png", f"{tier}/{scene}.png"
            diff = png.with_suffix(".diff.png")
            found += golden_compare.judge(log, png, GOLDENS, name, diff, cross_renderer=cross_renderer)
    return found


def measured_findings(out: Path, cut: Path) -> list[str]:
    """The checks that hold on any renderer: cut-away, never colour alone, speckle, tier agreement."""
    found = gm.cutaway_findings(cut)
    for tier in TIERS:
        found += gm.colour_alone_findings(out, tier)
    found += gm.speckle_findings(out)
    found += golden_fuel.fuel_findings(out)
    found += golden_stability.findings(out / "stability")
    rig = golden_compare.load_rgb(out / "fire-rig.png")
    for tier in TIERS:
        if tier != "rig":
            found += gm.agreement_findings(tier, golden_compare.load_rgb(out / f"fire-{tier}.png"), rig)
    return found


def draw_all(
    godot: str, project: Path, out: Path, *, home: Path, timeout_s: float, display: Display
) -> tuple[list[str], str]:
    """The golden, cut-away and stability scenes, each split into calls that stay well inside the timeout (one per
    tier, one per yaw step: a loaded machine took 83 s for all twelve shots in one call); returns (findings, the golden
    scene's logs)."""
    found: list[str] = []
    logs: list[str] = []
    for tier in TIERS:
        shots = [f"--shot={fx}:{t}:{kind}:{out / name}" for name, fx, t, kind in SHOTS if t == tier]
        drawn, log = draw(godot, project, GOLDEN_SCENE, shots, home=home, timeout_s=timeout_s, display=display)
        found += drawn
        logs.append(log)
    log = "\n".join(logs)
    (out / "golden.log").write_text(log + "\n")
    cut = out / "cutaway"
    shutil.rmtree(cut, ignore_errors=True)  # a reused --out must not judge an earlier run's frames
    cut.mkdir()
    for k in range(4):  # one call per yaw step: a quarter of the frames each, well inside the timeout
        cut_found, cut_log = draw(
            godot, project, CUTAWAY_SCENE, [f"--out={cut}", f"--yaw={k}"], home=home, timeout_s=timeout_s,
            display=display,
        )  # fmt: skip
        (out / f"cutaway-k{k}.log").write_text(cut_log + "\n")
        found += cut_found
    stab = out / "stability"
    shutil.rmtree(stab, ignore_errors=True)
    stab.mkdir()
    stab_found, stab_log = draw(
        godot, project, STABILITY_SCENE, [f"--out={stab}"], home=home, timeout_s=timeout_s, display=display
    )
    (out / "stability.log").write_text(stab_log + "\n")
    found += stab_found
    print(log)
    if not found:
        found += [f"draw: no frame at {out / name}" for name, *_ in SHOTS if not (out / name).is_file()]
        footprints = [out / name for name, fx, *_ in SHOTS if "+" in fx]
        unmeasured = [p for p in footprints if not p.with_suffix(".segments.json").is_file()]
        found += [f"draw: no footprints beside {p}" for p in unmeasured]
    return found, log


def golden_job(godot: str, *, work: Path, out: Path, timeout_s: float, display: Display, judging: Judging) -> list[str]:
    """Import, draw, judge: the goldens as ``judging`` says (``Judging``); with ``none``, the exit status reflects the
    measured checks alone."""
    home, project = work / "home", gc.copy_project(CLIENT, work / "client")
    found = gc.import_step(godot, CLIENT, project, home=home, timeout_s=timeout_s)
    if found:
        return found
    found, log = draw_all(godot, project, out, home=home, timeout_s=timeout_s, display=display)
    if found:
        return found
    if judging == "none":
        print("golden_run: goldens not judged: --no-xvfb draws off the golden image; only the measured checks count")
        return measured_findings(out, out / "cutaway")
    judged = golden_findings(log, out, cross_renderer=judging == "cross-renderer")
    return judged + measured_findings(out, out / "cutaway")


def main(argv: list[str] | None = None, *, work_parent: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="where frames, logs and ΔE images go")
    parser.add_argument("--godot", default=None, help="the Godot binary (default: as scripts/godot_check.py finds it)")
    parser.add_argument("--no-xvfb", action="store_true", help="draw in the current display, not under xvfb-run")
    parser.add_argument(
        "--rendering-driver", choices=DRIVERS, default=DRIVERS[0], help="Godot's GL driver (default: %(default)s)"
    )
    parser.add_argument(
        "--cross-renderer", action="store_true", help="judge the goldens from another renderer (the Windows job, O169)"
    )
    parser.add_argument("--timeout", type=float, default=gc.TIMEOUT_S, help="seconds per Godot call")
    args = parser.parse_args(argv)
    godot = args.godot or gc.find_godot(os.environ, sys.platform)
    if godot is None:
        print("golden_run: FAIL: no Godot; pass --godot or set GODOT", file=sys.stderr)
        return 1
    args.out = args.out.resolve()  # Godot reads a relative path against the project, not this directory
    args.out.mkdir(parents=True, exist_ok=True)
    display = Display(wrapper=() if args.no_xvfb else XVFB, driver=args.rendering_driver)
    judging: Judging = "cross-renderer" if args.cross_renderer else "none" if args.no_xvfb else "build"
    with tempfile.TemporaryDirectory(prefix="golden-", dir=work_parent or args.out) as work:
        found = golden_job(
            godot, work=Path(work), out=args.out, timeout_s=args.timeout, display=display, judging=judging
        )
    for f in found:
        print(f"golden_run: {f}", file=sys.stderr)
    goldens = f"{len(TIERS) * len(GOLDEN_SCENES)} goldens"
    judged = {"build": goldens, "cross-renderer": f"{goldens} across renderers", "none": "goldens not judged"}[judging]
    print(f"golden_run: {'FAIL' if found else 'PASS'} ({len(SHOTS)} shots, {judged}, cut-away, stick stability)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
