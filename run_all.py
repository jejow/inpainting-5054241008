"""Eksperimen Track I, NRP 5054241008."""
import argparse

from src.config import DATA, RESULTS, ROOT
from src.dataset import inspect, preview
from src.survey import tally


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Cek data dan pratinjau mask tanpa eksperimen.")
    modes.add_argument("--rekap", action="store_true", help="Hitung ulang suara tanpa menjalankan model.")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    if args.rekap:
        tally(RESULTS / "survei", DATA / "suara.csv")
        return
    pairs, issues = inspect(DATA)
    print(f"Pasangan foto ditemukan: {len(pairs)}")
    if args.check:
        preview(pairs, RESULTS / "pratinjau")
        if pairs:
            print("Cek kertas NRP dan tanggal, dua tekstur serta satu struktur di results/pratinjau/.")
    if issues:
        raise ValueError("\n".join(issues))
    if args.check:
        print("Validasi berkas lolos. Periksa isi foto dan commit hipotesis sebelum eksperimen.")
        return
    if "Status draf kosong" in (ROOT / "HIPOTESIS.md").read_text(encoding="utf-8"):
        raise ValueError("HIPOTESIS.md masih berupa templat. Isi dan commit prediksi sebelum eksperimen.")
    from src.experiment import experiment
    preview(pairs, RESULTS / "pratinjau")
    experiment(pairs, RESULTS, args.device)
    tally(RESULTS / "survei", DATA / "suara.csv")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        raise SystemExit(f"Periksa masukan. {error}") from error
