"""Bangun ulang galeri dari tabel dan PNG yang ada, tanpa menjalankan model."""
import argparse

from src.config import RESULTS
from src.report import generate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sementara", action="store_true")
    args = parser.parse_args()
    generate(RESULTS / "sementara" if args.sementara else RESULTS, args.sementara)
