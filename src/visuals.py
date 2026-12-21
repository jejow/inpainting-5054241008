"""Panel perbandingan, potongan batas mask, dan grafik ablation."""
from math import ceil

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

from .images import bounds


def panel(path, items, cols, width=380, height=300):
    """items berisi pasangan label dan array RGB. Gambar selalu proporsional."""
    gap, header = 12, 42
    rows = ceil(len(items) / cols)
    canvas = Image.new("RGB", (cols * (width + gap) + gap,
                               rows * (height + header + gap) + gap), "#eef2f6")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=20)
    for i, (label, rgb) in enumerate(items):
        x = gap + i % cols * (width + gap)
        y = gap + i // cols * (height + header + gap)
        draw.rectangle((x, y, x + width, y + header + height), fill="white")
        draw.text((x + 12, y + 9), label, font=font, fill="#103250")
        image = ImageOps.contain(Image.fromarray(rgb), (width, height), Image.Resampling.LANCZOS)
        canvas.paste(image, (x + (width - image.width) // 2,
                             y + header + (height - image.height) // 2))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def compare(folder, items, mask):
    panel(folder / "grid.png", items, len(items))
    # Fokus pada batas kiri atas dari wilayah yang dihapus.
    h, w = mask.shape
    left, top, right, bottom = bounds(mask)
    side = min(h, w, max(64, round(min(right - left, bottom - top) * 0.55)))
    x = max(0, min(w - side, left - side // 4))
    y = max(0, min(h - side, top - side // 4))
    zoom = [(name, image[y:y + side, x:x + side]) for name, image in items]
    panel(folder / "zoom.png", zoom, len(items), height=380)
    return x, y, side


def ablation_chart(path, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), layout="constrained")
    for ax, metric, label in zip(axes, ("psnr_mask", "ssim_mask", "lpips_mask"),
                                 ("PSNR (dB)", "SSIM", "LPIPS")):
        for pct, color in zip((10, 25, 40), ("#175593", "#07836e", "#bd4c1c")):
            group = sorted((r for r in rows if r["percent"] == pct), key=lambda r: r["radius"])
            x = [r["radius"] for r in group]
            y = [r[metric] if np.isfinite(r[metric]) else np.nan for r in group]
            ax.plot(x, y, "o-", color=color, label=f"Mask {pct}%")
            ax.set_xticks(x)
        ax.set(xlabel="Radius (piksel)", ylabel=label)
        ax.grid(alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1].legend()
    fig.suptitle("Telea | Rata-rata metrik di area mask", weight="bold")
    fig.savefig(path, dpi=165)
    plt.close(fig)
