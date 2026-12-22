"""Uji penandaan sampel dan ekspor angket, seluruhnya di direktori sementara."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gabung_suara import combine
from src.metrics import FIELDS
from src.report import summarize_groups
from src.survey import forms, write_csv


class ReportTests(unittest.TestCase):
    def test_groups(self):
        photos = {"01": {"pilot": False}, "09": {"pilot": True}}
        rows = []
        for key, value in (("01", 3), ("09", 7)):
            scores = {field: value for field in FIELDS}
            rows.append(dict(id=key, percent=25, method="telea", seconds=value, **scores))
        result = {row["kelompok"]: row for row in summarize_groups(rows, photos, "method")}
        self.assertEqual(result["baru"]["psnr_mask"], 3)
        self.assertEqual(result["uji_awal"]["median_seconds"], 7)
        self.assertEqual(result["semua"]["n"], 2)
        self.assertEqual(result["semua"]["lpips_mask"], 5)

    def test_blind_votes(self):
        with TemporaryDirectory() as work:
            root = Path(work)
            forms(root, [dict(kasus="example", A="ns", B="lama", C="telea")])
            output = root / "gabungan.csv"
            inputs = [root / f"test-{i}.csv" for i in range(5)]
            for i, file in enumerate(inputs):
                write_csv(file, [dict(kasus="example", pilihan="ABCBA"[i])])
            with self.assertRaises(ValueError):
                combine(inputs[:4], root, output)
            with self.assertRaises(ValueError):
                combine([inputs[0]] * 5, root, output)
            combine(inputs, root, output)
            with (root / "rekap.csv").open(encoding="utf-8") as stream:
                counts = {row["metode"]: row["suara"] for row in csv.DictReader(stream)}
            self.assertEqual(counts, dict(telea="1", lama="2", ns="2"))
            with self.assertRaises(ValueError):
                combine(inputs, root, output)
