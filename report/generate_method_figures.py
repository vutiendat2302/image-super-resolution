"""Regenerate the illustrative interpolation figures using the source environment."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

REPORT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPORT.parent / "source"))

from isr import (
    downsample_bicubic,
    keys_cubic_kernel,
    lanczos_kernel,
    open_rgb_image,
    upsample_bicubic,
    upsample_bilinear,
    upsample_lanczos3,
    upsample_nearest,
)

FIGURES = REPORT / "pictures" / "chap2_traditional"
BLUE = "#1E4F79"
ORANGE = "#A04A22"
BUTTERFLY_PATH = REPORT.parent / "source" / "test" / "Set5" / "butterfly.png"
SCALE = 4
WING_REGION = (112, 108, 240, 236)  # Left, top, right and bottom on the HR grid.
SOURCE_COORDS = np.arange(-2, 4)
TARGET = 0.375  # A fractional source coordinate under half-pixel alignment at ×4.
METHODS = (
    ("Nearest Neighbor", upsample_nearest),
    ("Bilinear", upsample_bilinear),
    ("Bicubic", upsample_bicubic),
    ("Lanczos", upsample_lanczos3),
)


def crop_wing(pixels: np.ndarray, scale: int = 1) -> np.ndarray:
    left, top, right, bottom = (coordinate // scale for coordinate in WING_REGION)
    return pixels[top:bottom, left:right]


def draw_image_panels(panels, rows: int, cols: int, size: tuple[float, float]):
    fig, axes = plt.subplots(rows, cols, figsize=size, layout="constrained", squeeze=False)
    for axis, (title, pixels) in zip(axes.flat, panels, strict=True):
        height, width = pixels.shape[:2]
        axis.imshow(pixels, extent=(0, width, height, 0), interpolation="nearest")
        axis.set_title(title, color=BLUE, fontweight="bold", pad=6)
        axis.set_xticks([])
        axis.set_yticks([])
        for spine in axis.spines.values():
            spine.set_color("#A1ABB4")
            spine.set_linewidth(0.6)
    return fig, axes


def save_image_figure(fig, name: str) -> None:
    fig.savefig(FIGURES / name, dpi=300, metadata={"CreationDate": None})
    plt.close(fig)


def plot_principle(slug: str, source_patch: np.ndarray, offsets, weights: np.ndarray) -> None:
    fig, (grid, bars) = plt.subplots(1, 2, figsize=(6.0, 2.5), layout="constrained")
    grid.imshow(source_patch, extent=(-2.5, 3.5, 3.5, -2.5), interpolation="nearest", alpha=0.36)
    grid.set_xticks(SOURCE_COORDS)
    grid.set_yticks(SOURCE_COORDS)
    grid.set_xticks(np.arange(-2.5, 4), minor=True)
    grid.set_yticks(np.arange(-2.5, 4), minor=True)
    grid.grid(which="minor", color="#8594A3", linewidth=0.45)
    grid.tick_params(which="minor", length=0)
    grid.set(title="(a) Điểm ảnh nguồn", xlabel="Tọa độ x (pixel LR)", ylabel="Tọa độ y (pixel LR)")
    x_sources, y_sources = np.meshgrid(offsets, offsets)
    grid.scatter(x_sources.flat, y_sources.flat, s=19, color=BLUE, edgecolors="white",
                 linewidths=0.45, label="Điểm được dùng", zorder=3)
    grid.scatter(TARGET, TARGET, marker="D", s=32, color=ORANGE, edgecolors="white",
                 linewidths=0.55, label="Điểm cần tính", zorder=4)
    grid.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, fontsize=7.7,
                frameon=False, columnspacing=0.8, handletextpad=0.25)

    bars.axhline(0, color="#687889", linewidth=0.8)
    bars.bar(offsets, weights, width=0.54, color=np.where(weights < 0, ORANGE, BLUE))
    for x, weight in zip(offsets, weights, strict=True):
        label = f"{weight:.3f}".rstrip("0").rstrip(".").replace(".", ",").replace("-", "−")
        dy, alignment = (5, "bottom") if weight >= 0 else (-4, "top")
        bars.annotate(label, (x, weight), xytext=(0, dy), textcoords="offset points",
                      ha="center", va=alignment, fontsize=8)
    bars.set(title="(b) Trọng số theo trục x", xlabel="Tọa độ x của điểm nguồn (pixel LR)",
             ylabel="Trọng số", xlim=(-2.5, 3.5), ylim=(-0.28, 1.16),
             xticks=SOURCE_COORDS, yticks=(-0.2, 0.0, 0.5, 1.0))
    bars.spines[["top", "right"]].set_visible(False)
    for axis in (grid, bars):
        axis.title.set(color=BLUE, fontweight="bold", fontsize=10.5)
        axis.tick_params(labelsize=8)
    save_image_figure(fig, f"interpolation_{slug}_principle.pdf")


def plot_principles(lr_crop: np.ndarray) -> None:
    source_patch = lr_crop[13:19, 13:19]
    bicubic_offsets = np.arange(-1, 3)
    lanczos_weights = lanczos_kernel(TARGET - SOURCE_COORDS)
    definitions = (
        ("nearest", [0], np.array([1.0])),
        ("bilinear", [0, 1], np.array([1 - TARGET, TARGET])),
        ("bicubic", bicubic_offsets, keys_cubic_kernel(TARGET - bicubic_offsets)),
        ("lanczos", SOURCE_COORDS, lanczos_weights),
    )
    for slug, offsets, weights in definitions:
        plot_principle(slug, source_patch, offsets, weights / weights.sum())


def plot_comparison() -> None:
    hr = np.asarray(open_rgb_image(BUTTERFLY_PATH))
    lr = np.rint(255 * downsample_bicubic(hr.astype(np.float32) / 255, SCALE)).astype(np.uint8)
    hr_crop = crop_wing(hr)
    lr_crop = crop_wing(lr, scale=SCALE)

    fig, axes = draw_image_panels(
        (("Ảnh gốc Set5", hr), ("Vùng cánh dùng chung", hr_crop)),
        rows=1, cols=2, size=(4.65, 2.22),
    )
    left, top, right, bottom = WING_REGION
    for color, linewidth, linestyle in (("white", 2.8, "-"), (BLUE, 1.5, "--")):
        axes[0, 0].add_patch(Rectangle(
            (left, top), right - left, bottom - top, fill=False,
            edgecolor=color, linewidth=linewidth, linestyle=linestyle,
        ))
    save_image_figure(fig, "butterfly_reference.pdf")

    inputs = [("(a) Ảnh HR", hr_crop), ("(b) Ảnh LR", lr_crop)]
    panels = inputs.copy()
    for letter, (label, method) in zip("cdef", METHODS, strict=True):
        panels.append((f"({letter}) {label}", crop_wing(method(lr, SCALE))))
    fig, _ = draw_image_panels(panels, rows=2, cols=3, size=(6, 3.95))
    save_image_figure(fig, "interpolation_same_input.pdf")
    plot_principles(lr_crop)


if __name__ == "__main__":
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42}):
        plot_comparison()
