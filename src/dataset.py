"""Validasi pasangan foto, integritas dasar EXIF, dan posisi mask."""
import csv
from dataclasses import dataclass
from pathlib import Path
import re

import numpy as np
from PIL import Image, ImageDraw

from .config import PERCENTS
from .images import bounds, read_rgb, square_mask
from .visuals import panel
from .weights import digest

EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".tif", ".tiff", ".webp"}


@dataclass
class Photo:
    name: str
    source: Path
    proof: Path | None
    center: tuple[float, float]
    checksum: str


def positions(path):
    result = {}
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as file:
            rows = csv.DictReader(file)
            if rows.fieldnames != ["id", "x", "y"]:
                raise ValueError("Header posisi.csv harus id,x,y.")
            for row in rows:
                name = row["id"]
                coords = float(row["x"]), float(row["y"])
                if name in result or not all(0 <= c <= 1 for c in coords):
                    raise ValueError(f"Posisi ganda atau di luar rentang 0–1 untuk {name}.")
                result[name] = coords
    return result


def collect(folder):
    files = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in EXTENSIONS or path.stem.lower().startswith("ext_"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", path.stem):
            raise ValueError(f"Gunakan nama sederhana seperti 01.jpg untuk {path.name}.")
        if path.stem in files:
            raise ValueError(f"ID foto ganda di {folder} — {path.stem}")
        files[path.stem] = path
    return files


def inspect(data, *, provisional=False):
    photos = collect(data / "raw" / "foto")
    proofs = collect(data / "raw" / "bukti")
    coords = positions(data / "posisi.csv")
    issues, pairs = [], []
    if len(photos) < 10:
        issues.append(f"Ada {len(photos)} foto utama. Dibutuhkan minimal 10 pasangan di data/raw/foto dan data/raw/bukti.")
    if not provisional:
        for name in sorted(photos.keys() - proofs.keys()):
            issues.append(f"{name} belum punya bukti NRP.")
    for name in sorted(proofs.keys() - photos.keys()):
        issues.append(f"{name} punya bukti tetapi foto utama belum ada.")
    for name in sorted(coords.keys() - photos.keys()):
        issues.append(f"ID {name} di posisi.csv tidak ditemukan.")
    seen = {}
    names = photos.keys() if provisional else photos.keys() & proofs.keys()
    for name in sorted(names):
        source, proof = photos[name], proofs.get(name)
        try:
            for path in (source, proof):
                if path is None:
                    continue
                checksum = digest(path)
                if checksum in seen:
                    issues.append(f"File identik — {path} dan {seen[checksum]}.")
                seen[checksum] = path
                with Image.open(path) as file:
                    exif = file.getexif()
                    # EXIF 271/272 = merek/model kamera, 306/36867 = tanggal.
                    if not (any(exif.get(tag) for tag in (271, 272, 306, 36867))
                            or exif.get_ifd(34665).get(36867)):
                        issues.append(f"EXIF kamera/tanggal tidak terbaca di {path.name} ({path.parent.name}). Periksa file asli.")
            image = read_rgb(source)
            center = coords.get(name, (0.5, 0.5))
            for pct in PERCENTS:
                mask = square_mask(image.shape, pct, center)
                if mask.sum() < 32 ** 2:
                    raise ValueError("Ukuran mask terlalu kecil untuk LPIPS.")
            pairs.append(Photo(name, source, proof, center, digest(source)))
        except (OSError, ValueError, SyntaxError) as error:
            issues.append(f"Foto {name} bermasalah — {error}")
    return pairs, issues


def preview(pairs, folder):
    collage = []
    for pair in pairs:
        photo = read_rgb(pair.source)
        collage.append((pair.name, read_rgb(pair.source, 240)))
        if pair.proof is not None:
            collage.append((f"{pair.name} / NRP", read_rgb(pair.proof, 240)))
        items = []
        for percent in PERCENTS:
            mask = square_mask(photo.shape, percent, pair.center)
            left, top, right, bottom = bounds(mask)
            outline = Image.fromarray(photo)
            draw = ImageDraw.Draw(outline)
            draw.rectangle((left, top, right - 1, bottom - 1), outline="#ff245d", width=3)
            items.append((f"{percent}% | aktual {100 * mask.mean():.2f}%", np.array(outline)))
        panel(folder / "posisi" / f"{pair.name}.png", items, 3)
    if collage:
        complete = all(pair.proof is not None for pair in pairs)
        panel(folder / ("kolase.png" if complete else "kandidat.png"),
              collage, 4 if complete else 5, width=240, height=290)
