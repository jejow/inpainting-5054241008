"""Jalankan seluruh kombinasi. Ground truth hanya dipakai untuk evaluasi."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import platform
from statistics import mean

import torch

from .config import LABELS, MAX_SIDE, METHODS, NRP, PERCENTS, RADII, RADIUS, SEED
from .images import bounds, hide, read_rgb, save, square_mask
from .methods import LaMa, prepare, restore
from .metrics import FIELDS, Metrics
from .survey import forms, question, write_csv
from .visuals import ablation_chart, compare


def summarize(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    summary = []
    for values, group in sorted(groups.items()):
        record = dict(zip(keys, values))
        record["n"] = len(group)
        for field in (*FIELDS, "seconds"):
            record[field] = mean(row[field] for row in group)
        summary.append(record)
    return summary


def run_case(pair, photo, pct, folder, device, lama, metrics):
    mask = square_mask(photo.shape, pct, pair.center)
    damaged = hide(photo, mask)
    case = folder / "gambar" / pair.name / f"mask_{pct}"
    save(case / "input.png", damaged)
    save(case / "mask.png", mask)
    left, top, right, bottom = bounds(mask)
    info = dict(id=pair.name, percent=pct, actual_percent=100 * mask.mean(),
                width=mask.shape[1], height=mask.shape[0], x=left, y=top,
                side=right - left, device=device)
    main, ablation, outputs = [], [], {}

    # Radius standar Telea dihitung sekali dan dipakai juga pada ablation.
    jobs = [(m, RADIUS) for m in METHODS] + [("telea", r) for r in RADII if r != RADIUS]
    for method, radius in jobs:
        result, seconds = restore(damaged, mask, method, radius, lama)
        row = dict(**info, method=method, radius="" if method == "lama" else radius,
                   seconds=seconds, **metrics.compare(photo, result, mask))
        if radius == RADIUS:
            main.append(row)
            outputs[method] = result
            save(case / f"{method}.png", result)
        else:
            save(case / f"telea_r{radius}.png", result)
        if method == "telea":
            ablation.append(row)

    items = [("Input", damaged)] + [(LABELS[m], outputs[m]) for m in METHODS] + [("Acuan", photo)]
    zoom_x, zoom_y, zoom_side = compare(case, items, mask)
    for row in main:
        row.update(zoom_x=zoom_x, zoom_y=zoom_y, zoom_side=zoom_side)
    # ID berubah saat sumber atau mask berubah, sehingga suara lama bisa dideteksi.
    signature = hashlib.sha256(pair.checksum.encode() + mask.tobytes()).hexdigest()[:8]
    key = question(folder / "survei", f"{pair.name}_{pct}_{signature}", outputs)
    return main, ablation, key


def experiment(pairs, folder: Path, preferred_device):
    device = prepare(preferred_device)
    hardware = torch.cuda.get_device_name() if device == "cuda" else platform.processor()
    print(f"Perangkat {device} | {hardware}. Memuat model ...", flush=True)
    lama = LaMa(device)
    metrics = Metrics(device)
    folder.mkdir(parents=True, exist_ok=True)
    settings = dict(nrp=NRP, seed=SEED, max_side=MAX_SIDE, device=device, hardware=hardware,
                    platform=platform.platform(), python=platform.python_version(), torch=torch.__version__,
                    threads=torch.get_num_threads(), radius=RADIUS, ablation=RADII, percent=PERCENTS,
                    lpips="squeeze v0.1", methods=METHODS, photo_count=len(pairs),
                    sources={p.name: p.checksum for p in pairs})
    (folder / "pengaturan.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")

    rows, extra, keys = [], [], []
    for index, pair in enumerate(pairs, 1):
        photo = read_rgb(pair.source)
        save(folder / "gambar" / pair.name / "acuan.png", photo)
        if index == 1:
            # Pemanasan satu kali di luar pencatatan waktu.
            mask = square_mask(photo.shape, PERCENTS[0], pair.center)
            damaged = hide(photo, mask)
            for method in METHODS:
                restore(damaged, mask, method, RADIUS, lama)
        for pct in PERCENTS:
            print(f"[{index}/{len(pairs)}] {pair.name} | mask {pct}%", flush=True)
            main, ablation, key = run_case(pair, photo, pct, folder, device, lama, metrics)
            rows.extend(main)
            extra.extend(ablation)
            keys.append(key)
        write_csv(folder / "metrik.csv", rows)
        write_csv(folder / "ablation.csv", extra)

    summary = summarize(rows, ("percent", "method"))
    by_radius = summarize(extra, ("percent", "radius"))
    write_csv(folder / "ringkasan.csv", summary)
    write_csv(folder / "ringkasan_ablation.csv", by_radius)
    ablation_chart(folder / "ablation.png", by_radius)
    forms(folder / "survei", keys)
    print(f"Selesai. {len(rows)} hasil utama, {len(extra)} baris ablation. Buka {folder}")
