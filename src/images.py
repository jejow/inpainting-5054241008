"""Foto dan mask. Representasi internal RGB uint8 dan mask boolean."""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from .config import MAX_SIDE

register_heif_opener()


def read_rgb(path, max_side=MAX_SIDE):
    with Image.open(path) as file:
        image = ImageOps.exif_transpose(file).convert("RGB")
    if max_side:
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    return np.array(image)


def save(path, array):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if array.dtype == bool:
        array = array.astype(np.uint8) * 255
    Image.fromarray(array).save(path)


def read_pair(image_path, mask_path, max_side=MAX_SIDE, invert=False):
    """Untuk demo. Cek dimensi sebelum resize agar mask tidak bergeser."""
    image = read_rgb(image_path, max_side=0)
    with Image.open(mask_path) as file:
        mask = ImageOps.exif_transpose(file).convert("L")
    if mask.size != image.shape[1::-1]:
        raise ValueError(f"Dimensi setelah orientasi EXIF berbeda. Foto {image.shape[1::-1]}, mask {mask.size}.")
    if max_side and max(image.shape[:2]) > max_side:
        small = Image.fromarray(image)
        small.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        image = np.array(small)
        mask = mask.resize(small.size, Image.Resampling.NEAREST)
    values = np.asarray(mask)
    selected = values > (0 if values.max() <= 1 else 127)
    if invert:
        selected = ~selected
    if selected.all() or not selected.any():
        raise ValueError("Mask harus punya bagian yang hilang dan bagian yang tetap terlihat.")
    return image, selected


def square_mask(shape, percent, center=(0.5, 0.5)):
    """Sisi kuadrat mendekati luas foto dikali persentase."""
    h, w = shape[:2]
    side = round(math.sqrt(h * w * percent / 100))
    if not 0 < side <= min(h, w) or side * side >= h * w:
        raise ValueError(f"Mask {percent}% tidak muat pada {w}x{h}. Pilih foto yang kurang memanjang.")
    cx, cy = center
    left = max(0, min(w - side, round(cx * w - side / 2)))
    top = max(0, min(h - side, round(cy * h - side / 2)))
    mask = np.zeros((h, w), dtype=bool)
    mask[top:top + side, left:left + side] = True
    return mask


def bounds(mask):
    y, x = np.where(mask)
    return int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1


def hide(image, mask):
    """Hilangkan piksel masukan sebelum metode mana pun menerima gambar."""
    damaged = image.copy()
    damaged[mask] = 0
    return damaged
