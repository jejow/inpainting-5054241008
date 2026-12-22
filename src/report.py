"""Ringkas data yang telah diukur. Tidak membuat interpretasi atau suara."""
import base64
import csv
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean, median

from .config import DATA, METHODS, PERCENTS, RADII
from .metrics import FIELDS
from .survey import write_csv

TEMPLATES = Path(__file__).parent / "templates"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_html(path, template, data, status):
    raw = (TEMPLATES / template).read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    path.write_text(raw.replace("%%STATUS%%", status).replace("%%DATA%%", payload), encoding="utf-8")


def summarize_groups(rows, photos, factor):
    groups = defaultdict(list)
    for row in rows:
        subset = "uji_awal" if photos[row["id"]]["pilot"] else "baru"
        for group in (subset, "semua"):
            groups[(group, int(row["percent"]), row[factor])].append(row)
    output = []
    for (subset, pct, value), members in sorted(groups.items()):
        item = dict(kelompok=subset, percent=pct, n=len(members))
        item[factor] = value
        for key in (*FIELDS, "seconds"):
            item[key] = mean(float(row[key]) for row in members)
        item["median_seconds"] = median(float(row["seconds"]) for row in members)
        output.append(item)
    return output


def generate(folder, provisional):
    settings = json.loads((folder / "pengaturan.json").read_text(encoding="utf-8"))
    rows = read_csv(folder / "metrik.csv")
    extra = read_csv(folder / "ablation.csv")
    n = len(settings["sources"]) * len(PERCENTS)
    if len(rows) != n * len(METHODS) or len(extra) != n * len(RADII):
        raise ValueError("Jumlah hasil belum lengkap. Tunggu eksperimen selesai.")
    pilots = {r["sha256"] for r in read_csv(DATA / "foto_uji_awal.csv")}
    info_path = DATA / "subjek.csv"
    names = {r["sha256"]: r["subjek"] for r in read_csv(info_path)} if info_path.exists() else {}
    photos = {}
    for name, digest in settings["sources"].items():
        photos[name] = dict(id=name, name=names.get(digest, f"Foto {name}"),
                            boxes={}, scores={}, pilot=digest in pilots)
    for row in rows:
        photo = photos[row["id"]]
        pct = row["percent"]
        photo["w"], photo["h"] = int(row["width"]), int(row["height"])
        photo["boxes"][pct] = [int(row[key]) for key in ("x", "y", "side")]
        photo["scores"].setdefault(pct, {})[row["method"]] = {
            key: float(row[key]) if row[key] != "inf" else "∞" for key in (*FIELDS, "seconds")}
    for item in photos.values():
        for pct in PERCENTS:
            if set(item["scores"].get(str(pct), {})) != set(METHODS):
                raise ValueError("Kombinasi metode tidak lengkap.")
    summary = summarize_groups(rows, photos, "method")
    write_csv(folder / "per_kelompok.csv", summary)
    write_csv(folder / "ablation_per_kelompok.csv", summarize_groups(extra, photos, "radius"))
    status = "Uji sementara" if provisional else "Eksperimen"
    write_html(folder / "index.html", "gallery.html",
               dict(source=list(photos.values()), summary=summary, device=settings["device"]), status)
    survey = folder / "survei"
    cases = read_csv(survey / "kunci_privat.csv")
    if len(cases) != n:
        raise ValueError("Jumlah soal survei tidak sesuai.")
    # Hanya kirim panel huruf A/B/C dan identitas kasus. Jangan sertakan kunci atau foto mentah.
    blind = []
    for entry in cases:
        key = entry["kasus"]
        png = (survey / "soal" / f"{key}.png").read_bytes()
        blind.append([key, base64.b64encode(png).decode("ascii")])
    write_html(survey / "pilih.html", "survey.html", blind, status)
    print("Galeri dan formulir lokal tersedia di", folder)
