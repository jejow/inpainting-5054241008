"""Impor CSV unduhan Google Forms. Hanya pilihan A/B/C yang masuk rekap."""
import argparse
import csv
from pathlib import Path

from src.config import DATA, RESULTS
from src.survey import kasus_ringkas, tally, write_csv


def impor(path, survey, output):
    if output.exists():
        raise ValueError(f"{output} sudah ada. Arsipkan dahulu sebelum impor ulang.")
    with (survey / "google/urutan_privat.csv").open(encoding="utf-8-sig", newline="") as f:
        indeks = {r["nomor"]: r["kasus"] for r in csv.DictReader(f)}
    with (survey / "form_kosong.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["kasus"]: {"kasus": r["kasus"]} for r in csv.DictReader(f)}
    if set(indeks) != {f"{i:02}" for i in range(1, 31)} or set(indeks.values()) != set(rows) or len(rows) != 30:
        raise ValueError("Versi urutan Google Form tidak sesuai dengan dataset.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, [])
        singkat = "1. Mana yang paling realistis?" in header
        if singkat:
            pilihan = kasus_ringkas(rows)
            if pilihan != [indeks[f"{n:02}"] for n in (7, 8, 13, 17, 26, 29)]:
                raise ValueError("Urutan panel tidak sesuai dengan Google Form enam soal.")
            indeks = {str(i): case for i, case in enumerate(pilihan, 1)}
            rows = {case: rows[case] for case in pilihan}
        if sum("paling realistis?" in h.lower() for h in header) != len(indeks):
            raise ValueError("Jumlah kolom pertanyaan tidak cocok dengan versi survei.")
        columns = {}
        for n, case in indeks.items():
            judul = n + (". Mana yang paling realistis?" if singkat else ". Foto mana yang paling realistis?")
            if header.count(judul) != 1:
                raise ValueError(f"Periksa judul soal {n} di CSV asli Google Forms.")
            columns[header.index(judul)] = case
        total = 0
        for i, line in enumerate(reader, 2):
            if not line:
                continue
            if len(line) != len(header):
                raise ValueError(f"Panjang baris {i} tidak sesuai.")
            total += 1
            for j, case in columns.items():
                vote = line[j].strip().upper()
                if vote not in ("A", "B", "C"):
                    raise ValueError(f"Pilihan tidak valid di baris {i}, kolom {j+1}.")
                rows[case][f"R{total}"] = vote
        if total < 5:
            raise ValueError("Belum ada lima jawaban lengkap. Tunggu responden tambahan.")
    write_csv(output, list(rows.values()))
    tally(survey, output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path, help="CSV asli dari menu Tanggapan, setelah diekstrak dari ZIP.")
    p.add_argument("--sementara", action="store_true")
    args = p.parse_args()
    try:
        impor(args.csv, (RESULTS / "sementara" if args.sementara else RESULTS) / "survei",
              DATA / ("suara_sementara.csv" if args.sementara else "suara.csv"))
    except (OSError, ValueError) as e:
        raise SystemExit(str(e)) from e
