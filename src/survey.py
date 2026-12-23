"""Acak posisi A/B/C secara deterministik dan rekap suara asli dari CSV."""
import csv
import random
from collections import Counter

from .config import METHODS, SEED
from .visuals import panel


# Urutan enam foto terpilih pada Google Form ringkas.
RINGKAS = ("05_10", "02_40", "07_25", "09_40", "06_25", "01_10")


def kasus_ringkas(cases):
    by_id = {case.rsplit("_", 1)[0]: case for case in cases}
    if len(by_id) != len(cases) or not set(RINGKAS).issubset(by_id):
        raise ValueError("ID kasus tidak sesuai dengan survei enam soal.")
    return [by_id[key] for key in RINGKAS]


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def question(folder, case, outputs):
    order = list(METHODS)
    random.Random(f"{SEED}/{case}").shuffle(order)
    key = dict(zip("ABC", order))
    items = [(letter, outputs[method]) for letter, method in key.items()]
    panel(folder / "soal" / f"{case}.png", items, 3, width=500, height=400)
    return {"kasus": case, **key}


def forms(folder, keys):
    write_csv(folder / "kunci_privat.csv", keys)
    blanks = {f"R{i}": "" for i in range(1, 6)}
    write_csv(folder / "form_kosong.csv", [{"kasus": k["kasus"], **blanks} for k in keys])


def tally(folder, votes):
    if not votes.exists():
        print("Belum ada data/suara.csv. Form dan soal siap untuk responden.")
        return
    with (folder / "kunci_privat.csv").open(encoding="utf-8", newline="") as file:
        mapping = {row["kasus"]: row for row in csv.DictReader(file)}
    counts = Counter()
    details = []
    seen = set()
    with votes.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames or []
        voters = fields[1:]
        if (fields[:1] != ["kasus"] or len(voters) < 5 or not all(voters)
                or len(set(fields)) != len(fields)):
            raise ValueError("Gunakan form CSV dengan minimal 5 kolom responden yang berbeda.")
        for row in reader:
            case = row["kasus"]
            if case not in mapping or case in seen or None in row:
                raise ValueError(f"Periksa kasus {case} dan pastikan formulir sesuai eksperimen.")
            seen.add(case)
            group = Counter()
            for voter in voters:
                choice = (row[voter] or "").strip().upper()
                if choice not in ("A", "B", "C"):
                    raise ValueError(f"Pilihan {voter} untuk {case} harus A/B/C.")
                group[mapping[case][choice]] += 1
            counts.update(group)
            details.append({"kasus": case, **{k: group[k] for k in METHODS}})
    if len(seen) == 6 and len(mapping) == 30 and seen == set(kasus_ringkas(mapping)):
        print("Rekap hanya mencakup 6 kasus yang ditanyakan dari 30 kasus eksperimen.")
    elif seen != set(mapping):
        raise ValueError("Jumlah kasus di suara.csv belum lengkap.")
    write_csv(folder / "per_kasus.csv", details)
    write_csv(folder / "rekap.csv", [
        {"metode": k, "responden": len(voters), "suara": counts[k],
         "persen": 100 * counts[k] / counts.total()} for k in METHODS])
    print(f"Rekap selesai untuk {len(voters)} responden dan {len(seen)} kasus.")
