"""Uji impor di direktori sementara tanpa menyentuh jawaban Google."""
import csv
import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from buat_form import urutkan
from impor_form import impor
from src.config import METHODS, PERCENTS, SEED
from src.survey import RINGKAS, forms, tally, write_csv


class TestFormRingkas(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.keys = []
        for photo in range(1, 11):
            for pct in PERCENTS:
                case = f"{photo:02}_{pct}_test"
                methods = list(METHODS)
                random.Random(f"{SEED}/{case}").shuffle(methods)
                self.keys.append({"kasus": case, **dict(zip("ABC", methods))})
        forms(self.root, self.keys)
        self.source = self.root / "respons.csv"
        self.out = self.root / "suara.csv"

    def export(self, count, participants):
        order = urutkan(self.keys)
        write_csv(self.root / "google/urutan_privat.csv", [
            {"nomor": f"{i:02}", "kasus": row["kasus"]} for i, row in enumerate(order, 1)])
        if count == 6:
            order = [order[i - 1] for i in (7, 8, 13, 17, 26, 29)]
            self.assertEqual([r["kasus"][:-5] for r in order], list(RINGKAS))
        row = {"Timestamp": "test", "email": "test@example.invalid"}
        if count == 6:
            row["Kode gacha (opsional)"] = "KODESINTETIS26"
        for i, r in reversed(list(enumerate(order, 1))):
            heading = (f"{i}. Mana" if count == 6 else f"{i:02}. Foto mana") + " yang paling realistis?"
            row[heading] = next(c for c in "ABC" if r[c] == "lama")
        write_csv(self.source, [row] * participants)

    def test_short_and_full(self):
        for n in [6, 30]:
            with self.subTest(n=n):
                self.export(n, 5)
                out = self.root / f"{n}.csv"
                impor(self.source, self.root, out)
                self.assertNotIn("example.invalid", out.read_text())
                self.assertNotIn("KODESINTETIS26", out.read_text())
                with (self.root / "rekap.csv").open() as f:
                    votes = {r["metode"]: int(r["suara"]) for r in csv.DictReader(f)}
                self.assertEqual(votes, {"lama": n * 5, "ns": 0, "telea": 0})
                self.assertEqual(len((self.root / "per_kasus.csv").read_text().splitlines()), n + 1)

    def test_wrong_six_and_too_few(self):
        self.export(6, 4)
        with self.assertRaises(ValueError):
            impor(self.source, self.root, self.out)
        self.assertFalse(self.out.exists())
        rows = [{"kasus": r["kasus"], **{f"R{i}": "A" for i in range(5)}} for r in self.keys[:6]]
        write_csv(self.out, rows)
        with self.assertRaises(ValueError):
            tally(self.root, self.out)
