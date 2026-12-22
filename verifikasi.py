"""Audit hasil yang sudah tersimpan tanpa mengulang inferensi atau menghitung ulang LPIPS."""
import argparse
from itertools import product
import json
import math

import numpy as np
from PIL import Image

from src.config import DATA, METHODS, PERCENTS, RADII, RESULTS, RADIUS
from src.dataset import collect, positions
from src.images import hide, read_rgb, square_mask
from src.metrics import FIELDS
from src.report import read_csv
from src.weights import digest


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verify(folder):
    settings = json.loads((folder / "pengaturan.json").read_text(encoding="utf-8"))
    inputs = collect(DATA / "raw" / "foto")
    coords = positions(DATA / "posisi.csv")
    require(inputs.keys() == settings["sources"].keys(), "Daftar sumber sudah berubah.")
    primary = read_csv(folder / "metrik.csv")
    radius = read_csv(folder / "ablation.csv")
    lookup = {(r["id"], int(r["percent"]), r["method"]): r for r in primary}
    by_radius = {(r["id"], int(r["percent"]), int(r["radius"])): r for r in radius}
    require(len(lookup) == len(primary) and set(lookup) == set(product(inputs, PERCENTS, METHODS)),
            "Jumlah hasil utama salah atau ada duplikat.")
    require(len(by_radius) == len(radius) and set(by_radius) == set(product(inputs, PERCENTS, RADII)),
            "Kombinasi ablation tidak lengkap.")
    for name, path in inputs.items():
        require(digest(path) == settings["sources"][name], f"Sumber {name} berubah.")
        gt = read_rgb(path)
        base = folder / "gambar" / name
        require(np.array_equal(read_rgb(base / "acuan.png", 0), gt), f"Acuan {name} keliru.")
        for pct in PERCENTS:
            case = base / f"mask_{pct}"
            mask = square_mask(gt.shape, pct, coords.get(name, (0.5, 0.5)))
            with Image.open(case / "mask.png") as image:
                require(np.array_equal(np.asarray(image), mask * 255), f"Mask keliru di {case}.")
            require(np.array_equal(hide(gt, mask), read_rgb(case / "input.png", 0)), f"Input keliru di {case}.")
            for file in ("grid.png", "zoom.png"):
                with Image.open(case / file) as image:
                    image.verify()
            jobs = [(m, lookup[name, pct, m]) for m in METHODS]
            for r in RADII:
                entry = by_radius[name, pct, r]
                if r == RADIUS:
                    ref = lookup[name, pct, "telea"]
                    require(all(entry[k] == ref[k] for k in (*FIELDS, "seconds")),
                            f"Radius acuan tidak sesuai di {case}.")
                else:
                    jobs.append((f"telea_r{r}", entry))
            for label, row in jobs:
                result = read_rgb(case / (label + ".png"), 0)
                tag = f"{name}/{pct}/{label}"
                require(np.array_equal(result[~mask], gt[~mask]), f"{tag} mengubah piksel di luar mask.")
                require(np.any(result[mask] != 0), f"{tag} tidak mengisi mask.")
                require(float(row["seconds"]) > 0, f"Waktu {tag} tidak valid.")
                error = np.square(gt.astype(np.float64) - result)
                for region, delta in (("full", error), ("mask", error[mask])):
                    mse = float(delta.mean())
                    psnr = 10 * math.log10(255**2 / mse) if mse else math.inf
                    require(math.isclose(psnr, float(row[f"psnr_{region}"]), abs_tol=1e-6),
                            f"PSNR {tag} tidak cocok.")
                    require(-1 <= float(row[f"ssim_{region}"]) <= 1 and
                            math.isfinite(float(row[f"lpips_{region}"])), f"Metrik {tag} tidak valid.")
    keys = read_csv(folder / "survei" / "kunci_privat.csv")
    require(len(set(r["kasus"] for r in keys)) == len(keys) == len(inputs)*len(PERCENTS),
            "Jumlah soal tidak lengkap.")
    for row in keys:
        require(set(row[k] for k in "ABC") == set(METHODS), "Kunci survei salah.")
        with Image.open(folder / "survei" / "soal" / (row["kasus"] + ".png")) as image:
            image.verify()
    print(f"Lolos pemeriksaan teknis. {len(inputs)} sumber, {len(primary)} hasil utama, "
          f"{len(radius)} baris ablation dan {len(keys)} soal. Bukti foto diperiksa terpisah.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sementara", action="store_true")
    args = parser.parse_args()
    verify(RESULTS / "sementara" if args.sementara else RESULTS)
