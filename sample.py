"""Contoh geometri sintetis untuk latihan teknis, di luar data tugas."""
from PIL import Image, ImageDraw
import numpy as np

from src.config import ROOT
from src.images import save, square_mask


def pattern(width=512, height=384):
    image = Image.new("RGB", (width, height), "#ebdfc6")
    draw = ImageDraw.Draw(image)
    for x in range(-height, width, 44):
        draw.line((x, 0, x + height, height), fill="#186465", width=16)
    for y in range(24, height, 58):
        draw.line((0, y, width, y), fill="#bf532e", width=7)
    return np.array(image)


if __name__ == "__main__":
    folder = ROOT / "demo_output"
    image = pattern()
    save(folder / "ext_latihan.png", image)
    save(folder / "ext_mask.png", square_mask(image.shape, 25))
    print("Contoh teknis dibuat di demo_output. Tidak dihitung sebagai foto pribadi.")
