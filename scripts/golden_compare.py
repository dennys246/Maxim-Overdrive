"""Judge a rendered frame against its committed golden (client_rendering.md §6.2, §6.5; B7).

The metric is CIE76 ΔE, the Euclidean distance in CIELAB, where a difference of about 1 is the smallest a viewer
notices. A frame passes when the mean ΔE is at most 1.0, the 99.5th percentile at most 4.0, and no 4-connected blob of
pixels with ΔE above 10 is larger than 64 px. The blob rule catches a small object that moved or vanished, which the
mean and the percentile average away.

**Blind spot (S2C-S3):** a colour or shading change below ΔE 10 confined to an object under about 0.5% of the frame
passes all three rules (measured: the crate's albedo shifted by about ΔE 5 passes). Step 8 adds a per-object mean ΔE
over the ID mask (§6.4's debug pass), so small objects are judged on their own pixels.

Goldens are keyed by the build that drew them, ``compat-llvmpipe-mesa<mesa package>-llvm<llvm>-godot<godot>``, read
from the run's own log rather than from configuration: llvmpipe's pixels come from LLVM's JIT as well as from Mesa,
and an Ubuntu revision can patch either, so a snapshot bump can never be compared with goldens another build drew. A
run on anything but llvmpipe at a 256-bit vector width is refused: that is the pinned CI rasterizer (CR-B3). The
width is set in ci/godot-golden/Dockerfile; ``VECTOR_BITS`` here must agree, and a mismatch fails the job.

scripts/golden_run.py renders the frames and calls ``judge``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy import ndimage

MEAN_MAX = 1.0
P995_MAX = 4.0
BLOB_DE = 10.0
BLOB_PX_MAX = 64
VECTOR_BITS = 256

GODOT_LINE = re.compile(r"^Godot Engine v(\d+\.\d+\.\d+)\.")
RENDERER_LINE = re.compile(
    r"Mesa (\d+\.\d+\.\d+\S*) - Compatibility - Using Device: .*llvmpipe \(LLVM ([^,]+), (\d+) bits\)"
)

# sRGB D65 to linear-light XYZ, and the D65 white point (IEC 61966-2-1; CIE 15).
SRGB_TO_XYZ = np.array(
    [[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]]
)
WHITE_D65 = np.array([0.95047, 1.0, 1.08883])

Rgb = NDArray[np.uint8]
Floats = NDArray[np.float64]


def srgb_to_lab(rgb: Rgb) -> Floats:
    """CIELAB (D65) of an ``(h, w, 3)`` 8-bit sRGB image."""
    c = rgb.astype(np.float64) / 255.0
    linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = linear @ SRGB_TO_XYZ.T / WHITE_D65
    eps, kappa = 216 / 24389, 24389 / 27
    f = np.where(xyz > eps, np.cbrt(xyz), (kappa * xyz + 16) / 116)
    lab: Floats = np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
    return lab


def delta_e76(a: Rgb, b: Rgb) -> Floats:
    de: Floats = np.linalg.norm(srgb_to_lab(a) - srgb_to_lab(b), axis=-1)
    return de


def largest_blob(mask: NDArray[np.bool_]) -> int:
    """Pixels in the largest 4-connected region of ``mask`` (scipy's default 2-D structure is the 4-neighbour cross)."""
    labels, count = ndimage.label(mask)
    return int(np.bincount(labels.ravel())[1:].max()) if count else 0


@dataclass(frozen=True)
class Verdict:
    mean: float
    p995: float
    blob_px: int

    def findings(self) -> list[str]:
        out = []
        if self.mean > MEAN_MAX:
            out.append(f"mean ΔE {self.mean:.3f} > {MEAN_MAX}")
        if self.p995 > P995_MAX:
            out.append(f"99.5th percentile ΔE {self.p995:.3f} > {P995_MAX}")
        if self.blob_px > BLOB_PX_MAX:
            out.append(f"a {self.blob_px} px blob with ΔE > {BLOB_DE} (limit {BLOB_PX_MAX} px)")
        return out


def compare(actual: Rgb, golden: Rgb) -> Verdict:
    if actual.shape != golden.shape:
        raise ValueError(f"the frame is {actual.shape}, the golden {golden.shape}")
    de = delta_e76(actual, golden)
    return Verdict(float(de.mean()), float(np.percentile(de, 99.5)), largest_blob(de > BLOB_DE))


def godot_version(log: str) -> str:
    godot = next((m.group(1) for line in log.splitlines() if (m := GODOT_LINE.match(line))), None)
    if godot is None:
        raise ValueError("the log has no 'Godot Engine v<version>' line")
    return godot


def golden_key(log: str) -> str:
    """``compat-llvmpipe-mesa<v>-llvm<v>-godot<v>`` from the run's log; refuses another rasterizer or vector width."""
    godot = godot_version(log)
    renderer = next((m for line in log.splitlines() if (m := RENDERER_LINE.search(line))), None)
    if renderer is None:
        raise ValueError("the log names no Compatibility renderer on Mesa llvmpipe; goldens are drawn only there")
    mesa, llvm, bits = renderer.groups()
    if int(bits) != VECTOR_BITS:
        raise ValueError(f"llvmpipe ran at {bits} bits, not {VECTOR_BITS} (LP_NATIVE_VECTOR_WIDTH)")
    return f"compat-llvmpipe-mesa{mesa}-llvm{llvm}-godot{godot}"


def cross_renderer_key(log: str, goldens: Path) -> str:
    """O169: a frame from another renderer (the Windows job's ANGLE) is held to the llvmpipe goldens recorded for its
    Godot version, at the same tolerance. Exactly one such set must exist, so the reference is never a guess. A log
    from llvmpipe is refused, whether or not `RENDERER_LINE` can parse its version: its build is keyed exactly, and a
    new build regenerates its goldens (§6.5)."""
    if any("llvmpipe" in line for line in log.splitlines()):
        raise ValueError("an llvmpipe run is judged against its own build's goldens, never across renderers")
    godot = godot_version(log)
    keys = sorted(p.name for p in goldens.glob(f"compat-llvmpipe-*-godot{godot}") if p.is_dir())
    if len(keys) != 1:
        named = ", ".join(keys) or "none"
        raise ValueError(f"a cross-renderer judge needs one llvmpipe golden set for Godot {godot}, found {named}")
    return keys[0]


def load_rgb(path: Path) -> Rgb:
    with Image.open(path) as im:
        rgb: Rgb = np.asarray(im.convert("RGB"), dtype=np.uint8)
    return rgb


def write_diff(path: Path, actual: Rgb, golden: Rgb) -> None:
    """ΔE as grey, saturating at the blob threshold, so the eye finds what moved."""
    grey = np.clip(delta_e76(actual, golden) * (255 / BLOB_DE), 0, 255).astype(np.uint8)
    Image.fromarray(grey).save(path)


def judge(
    log: str, actual: Path, goldens: Path, name: str, diff: Path | None = None, *, cross_renderer: bool = False
) -> list[str]:
    """Findings for the frame at ``actual``, drawn by the build ``log`` names, against ``goldens/<key>/<name>``; with
    ``cross_renderer``, against the one llvmpipe set for its Godot version instead (``cross_renderer_key``)."""
    try:
        golden = goldens / (cross_renderer_key(log, goldens) if cross_renderer else golden_key(log)) / name
    except ValueError as e:
        return [str(e)]
    if not golden.is_file():
        return [f"no golden at {golden}: record one from this run's frame in a commit of its own (§6.5)"]
    got, expected = load_rgb(actual), load_rgb(golden)
    try:
        found = compare(got, expected).findings()
    except ValueError as e:
        return [f"{golden}: {e}"]
    if found and diff is not None:
        write_diff(diff, got, expected)
    return [f"{golden}: {f}" for f in found]
