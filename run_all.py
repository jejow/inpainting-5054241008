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
    parser.add_argument("--sementara", action="store_true",
                        help="Uji terpisah jika sebagian bukti NRP belum ada. Validasi utama tetap ketat.")
    args = parser.parse_args()
    folder = RESULTS / "sementara" if args.sementara else RESULTS
    votes = DATA / ("suara_sementara.csv" if args.sementara else "suara.csv")
    if args.rekap:
        tally(folder / "survei", votes)
        return
    pairs, issues = inspect(DATA, provisional=args.sementara)
    missing = [p.name for p in pairs if p.proof is None]
    print(f"Pasangan foto ditemukan: {len(pairs) - len(missing)}")
    if args.sementara:
        print("UJI SEMENTARA. Belum layak dikumpulkan. ID tanpa bukti NRP:", ", ".join(missing) or "nihil")
    if args.check:
        preview(pairs, folder / "pratinjau")
        if pairs:
            print("Periksa isi foto dan posisi mask di", folder / "pratinjau")
    if issues:
        raise ValueError("\n".join(issues))
    if args.check:
        if not args.sementara:
            print("Validasi berkas lolos. Periksa isi foto dan commit hipotesis sebelum eksperimen.")
        return
    if "Status draf kosong" in (ROOT / "HIPOTESIS.md").read_text(encoding="utf-8"):
        raise ValueError("HIPOTESIS.md masih berupa templat. Isi dan commit prediksi sebelum eksperimen.")
    from src.experiment import experiment
    preview(pairs, folder / "pratinjau")
    if args.sementara:
        (folder / "STATUS.md").write_text(
            "# Uji sementara · belum untuk pengumpulan\n\n"
            "Foto tanpa bukti NRP pada saat program dijalankan — " + (", ".join(missing) or "nihil") +
            ".\n\nCek HIPOTESIS.md untuk batasan uji awal. Periksa ulang pasangan dan izin foto.\n",
            encoding="utf-8")
    experiment(pairs, folder, args.device)
    from src.report import generate
    generate(folder, args.sementara)
    tally(folder / "survei", votes)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        raise SystemExit(f"Periksa masukan. {error}") from error
