"""Gabungkan CSV anonim dari formulir lokal. Satu file per responden nyata."""
import argparse
import csv
from pathlib import Path

from src.config import DATA, RESULTS
from src.survey import tally, write_csv


def combine(files, survey, output):
    if output.exists():
        raise ValueError(f"{output} sudah ada. Simpan salinan dan pindahkan berkas lama sebelum mengganti.")
    if len(files) < 5 or len(set(p.resolve() for p in files)) != len(files):
        raise ValueError("Perlu minimal lima berkas berbeda, satu per responden.")
    with (survey / "form_kosong.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = {r["kasus"]: {"kasus": r["kasus"]} for r in csv.DictReader(stream)}
    for i, path in enumerate(files, 1):
        seen = set()
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != ["kasus", "pilihan"]:
                raise ValueError(f"Format salah pada {path.name}.")
            for vote in reader:
                key = vote["kasus"]
                letter = (vote["pilihan"] or "").strip().upper()
                if key in seen or key not in rows or letter not in ("A", "B", "C") or None in vote:
                    raise ValueError(f"Jawaban atau ID tidak cocok pada {path.name}, kasus {key}.")
                rows[key][f"R{i}"] = letter
                seen.add(key)
        if seen != set(rows):
            raise ValueError(f"Jawaban belum lengkap di {path.name}.")
    write_csv(output, list(rows.values()))
    tally(survey, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder berisi file suara-*.csv hasil unduh responden.")
    parser.add_argument("--sementara", action="store_true")
    args = parser.parse_args()
    results = RESULTS / "sementara" if args.sementara else RESULTS
    target = DATA / ("suara_sementara.csv" if args.sementara else "suara.csv")
    try:
        combine(sorted(args.folder.glob("suara-*.csv")), results / "survei", target)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
