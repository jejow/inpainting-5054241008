"""Jalankan satu contoh baru dari dosen tanpa memerlukan ground truth."""
import argparse
import hashlib
from pathlib import Path

from src.config import LABELS, MAX_SIDE, METHODS, RADIUS, ROOT
from src.images import hide, read_pair, save
from src.methods import LaMa, prepare, restore
from src.visuals import compare


def output_path(args, image, mask):
    # Bedakan mask, ukuran kerja, atau foto lain yang memiliki nama sama.
    tag = hashlib.sha256()
    tag.update(str(image.shape).encode())
    tag.update(image.tobytes())
    tag.update(mask.tobytes())
    return args.out / f"{args.image.stem}_{args.method}_r{args.radius}_{tag.hexdigest()[:10]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--mask", required=True, type=Path, help="Putih = area hilang.")
    parser.add_argument("--invert", action="store_true", help="Balik arti hitam dan putih.")
    parser.add_argument("--method", choices=("all", *METHODS), default="all")
    parser.add_argument("--radius", type=int, default=RADIUS, help="Radius Telea dan NS, 1–100.")
    parser.add_argument("--max-side", type=int, default=MAX_SIDE, help="0 untuk ukuran asli.")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--out", type=Path, default=ROOT / "demo_output")
    args = parser.parse_args()
    if args.max_side < 0 or not 1 <= args.radius <= 100:
        parser.error("Periksa ukuran maksimum dan radius.")
    methods = METHODS if args.method == "all" else (args.method,)
    image, mask = read_pair(args.image, args.mask, args.max_side, args.invert)
    damaged = hide(image, mask)
    folder = output_path(args, image, mask)
    save(folder / "input.png", damaged)
    save(folder / "mask.png", mask)
    items = [("Input", damaged)]
    lama = None
    if "lama" in methods:
        device = prepare(args.device)
        print(f"Memuat LaMa pada {device} ...", flush=True)
        lama = LaMa(device)
    for method in methods:
        result, seconds = restore(damaged, mask, method, args.radius, lama)
        save(folder / f"{method}.png", result)
        label = LABELS[method]
        if method != "lama":
            label += f" (r={args.radius})"
        print(f"{label}  {seconds:.3f} detik", flush=True)
        items.append((label, result))
    compare(folder, items, mask)
    print(f"Buka {folder / 'grid.png'}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        raise SystemExit(f"Demo terhenti. {error}") from error
