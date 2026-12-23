"""Siapkan panel penilaian dan kode Google Form terikat dari hasil eksperimen."""
import argparse
import base64
import csv
import html
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from src.config import METHODS, PERCENTS, RESULTS, SEED
from src.survey import write_csv


def urutkan(rows):
    # Setiap sepuluh soal meliputi sepuluh foto berbeda.
    rng = random.Random(f"forms-{SEED}")
    groups = {}
    for row in rows:
        photo, size, _ = row["kasus"].split("_")
        assert set(row[x] for x in "ABC") == set(METHODS)
        groups.setdefault(photo, {})[int(size)] = row
    if len(rows) != 30 or len(groups) != 10 or any(set(g) != set(PERCENTS) for g in groups.values()):
        raise ValueError("Perlu 10 foto, masing-masing dengan 3 ukuran mask.")
    rounds = [[], [], []]
    for g in groups.values():
        for current, pct in zip(rounds, rng.sample(PERCENTS, 3)):
            current.append(g[pct])
    order = []
    for batch in rounds:
        rng.shuffle(batch)
        if order and batch[0]["kasus"][:2] == order[-1]["kasus"][:2]:
            batch[0], batch[-1] = batch[-1], batch[0]
        order.extend(batch)
    return order


def panel(root, row, path):
    photo, pct, _ = row["kasus"].split("_")
    folder = root / "gambar" / photo / f"mask_{pct}"
    with Image.open(folder / "mask.png") as mask:
        w, h = mask.size
        x0, y0, x1, y1 = mask.getbbox()
    size = min(w, h, round((x1 - x0) * 1.22))
    x = max(0, min((x0 + x1 - size) // 2, w - size))
    y = max(0, min((y0 + y1 - size) // 2, h - size))
    crop = (x, y, x + size, y + size)
    cell, gap, label = 248, 8, 60
    height = round(cell * h / w)
    width = cell * 3 + gap * 2
    sheet = Image.new("RGB", (width, label + height + gap + cell), "white")
    font_path = Path("C:/Windows/Fonts/segoeuib.ttf")
    font = ImageFont.truetype(str(font_path), 45) if font_path.exists() else ImageFont.load_default(size=45)
    d = ImageDraw.Draw(sheet)
    for i, letter in enumerate("ABC"):
        left = i * (cell + gap)
        d.rectangle((left, 0, left + cell - 1, label - 1), fill="#142942")
        d.text((left + cell // 2, label // 2 - 2), letter, anchor="mm", font=font, fill="white")
        with Image.open(folder / f"{row[letter]}.png") as img:
            assert img.size == (w, h)
            sheet.paste(img.resize((cell, height), Image.Resampling.LANCZOS), (left, label))
            sheet.paste(img.crop(crop).resize((cell, cell), Image.Resampling.LANCZOS),
                        (left, label + height + gap))
    sheet.save(path, format="JPEG", optimize=True, quality=88, subsampling=2)


def buat(root):
    folder = root / "survei"
    out = folder / "google"
    out.mkdir(parents=True, exist_ok=True)
    with (folder / "kunci_privat.csv").open(encoding="utf-8-sig", newline="") as f:
        order = urutkan(list(csv.DictReader(f)))
    panels, index = [], []
    for i, row in enumerate(order, 1):
        path = out / f"{i:02}.jpg"
        panel(root, row, path)
        index.append({"nomor": f"{i:02}", "kasus": row["kasus"]})
        panels.append(base64.b64encode(path.read_bytes()).decode("ascii"))
    write_csv(out / "urutan_privat.csv", index)
    template = Path(__file__).with_name("survei_form.gs").read_text(encoding="utf-8")
    code = template.replace("/*PANEL*/[]", json.dumps(panels, indent=1))
    (out / "Kode.gs").write_text(code, encoding="utf-8")
    page = """<!doctype html><html lang="id"><meta charset="utf-8">
    <title>Salin kode survei • 30 panel</title>
    <style>body{font:18px/1.55 system-ui;margin:6vh auto;width:min(90%,740px);color:#142942}
    textarea{box-sizing:border-box;width:100%;height:42vh;padding:1em;border:1px solid #828fa0}
    </style><h1>Survei restorasi foto</h1>
    <p>30 panel siap untuk editor Apps Script pada Google Form kosong.
    Kode hanya mengisi formulir aktif. Periksa tampilan sebelum menerbitkan.</p>
    <p>Klik kotak kode, tekan Ctrl+A dan Ctrl+C. Di editor Code.gs ganti kode awal,
    simpan dan jalankan <b>siapkanSurvei</b>.</p>
    <textarea wrap="off" readonly>""" + html.escape(code) + "</textarea></html>"
    (out / "salin.html").write_text(page, encoding="utf-8")
    print(f"{len(panels)} panel, {len(code)/1e6:.2f} MB kode di {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sementara", action="store_true")
    args = parser.parse_args()
    buat(RESULTS / "sementara" if args.sementara else RESULTS)
