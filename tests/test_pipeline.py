"""Tes tanpa foto mahasiswa dan tanpa mengunduh bobot."""
import csv
from contextlib import redirect_stdout
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

import demo
from sample import pattern
from src.config import PERCENTS
from src.dataset import inspect
from src.images import bounds, hide, read_pair, save, square_mask
from src.methods import restore
from src.survey import forms, question, tally, write_csv


class TestPipeline(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_area_not_side(self):
        for h, w in [(384, 512), (517, 331), (500, 500)]:
            for pct in PERCENTS:
                for center in ((0.5, 0.5), (0.95, 0.05)):
                    mask = square_mask((h, w), pct, center)
                    x, y, right, bottom = bounds(mask)
                    self.assertEqual(right - x, bottom - y)
                    self.assertTrue(mask[y:bottom, x:right].all())
                    self.assertLess(abs(mask.mean() - pct / 100), 0.002)
        with self.assertRaises(ValueError):
            square_mask((100, 600), 40)

    def test_no_truth_leak(self):
        gt = pattern(127, 96)
        mask = square_mask(gt.shape, 25)
        other = gt.copy()
        other[mask] = 255 - other[mask]
        damaged = hide(gt, mask)
        np.testing.assert_array_equal(damaged, hide(other, mask))
        for method in ("ns", "telea"):
            result, seconds = restore(damaged, mask, method)
            np.testing.assert_array_equal(result[~mask], gt[~mask])
            self.assertTrue(result[mask].any())
            self.assertGreater(seconds, 0)

    def test_mask_types_and_geometry(self):
        rgb, mask_path = self.root / "foto.png", self.root / "mask.png"
        save(rgb, pattern(200, 160))
        mask = np.zeros((160, 200), np.uint8)
        mask[22:126, 10:20] = 1
        for scale in (1, 255):
            save(mask_path, mask * scale)
            _, binary = read_pair(rgb, mask_path)
            np.testing.assert_array_equal(binary, mask > 0)
            _, inverted = read_pair(rgb, mask_path, invert=True)
            np.testing.assert_array_equal(inverted, mask == 0)
            small, binary = read_pair(rgb, mask_path, 100)
            self.assertEqual(small.shape[:2], binary.shape)
            self.assertEqual(binary.shape, (80, 100))
        for bad in (mask[:10], mask * 0, mask * 0 + 255):
            save(mask_path, bad)
            with self.assertRaises(ValueError):
                read_pair(rgb, mask_path)

    def test_demo_keeps_different_masks(self):
        rgb = self.root / "ext_foto.png"
        mask_path = self.root / "ext_mask.png"
        image = pattern(180, 150)
        save(rgb, image)
        argv = ["demo.py", "--image", str(rgb), "--mask", str(mask_path),
                "--method", "telea", "--out", str(self.root)]
        for pct in (10, 40):
            save(mask_path, square_mask(image.shape, pct))
            with patch("sys.argv", argv), redirect_stdout(io.StringIO()):
                demo.main()
        self.assertEqual(len(list(self.root.glob("*/grid.png"))), 2)

    def test_data(self):
        for name in ("foto", "bukti"):
            directory = self.root / "raw" / name
            directory.mkdir(parents=True)
            save(directory / "ext_abaikan.png", pattern())
        pairs, issues = inspect(self.root)
        self.assertTrue(issues)
        self.assertEqual(len(pairs), 0)
        # Semua fixture dibuat hanya di direktori sementara dengan kamera penanda tes.
        exif = Image.Exif()
        exif[272] = "TEST_ONLY"
        for i in range(10):
            for j, name in enumerate(("foto", "bukti")):
                path = self.root / "raw" / name / f"{i:02}.png"
                image = Image.new("RGB", (180, 120), (i, j, 0))
                image.save(path, exif=exif)
        pairs, issues = inspect(self.root)
        self.assertEqual(issues, [])
        self.assertEqual(len(pairs), 10)
        save(self.root / "raw" / "foto" / "00.png", pattern())
        self.assertTrue(any("EXIF" in problem for problem in inspect(self.root)[1]))

    def test_survey(self):
        outputs = {k: pattern(180, 120) for k in ("telea", "lama", "ns")}
        key = question(self.root, "ext_01", outputs)
        self.assertEqual(key, question(self.root, "ext_01", outputs))
        forms(self.root, [key])
        votes = self.root / "tes.csv"
        with self.assertRaises(ValueError):
            tally(self.root, self.root / "form_kosong.csv")
        write_csv(votes, [dict(kasus="ext_01", R1="A", R2="a", R3="B", R4="C", R5="C")])
        tally(self.root, votes)
        with (self.root / "rekap.csv").open(encoding="utf-8") as file:
            result = {row["metode"]: int(row["suara"]) for row in csv.DictReader(file)}
        self.assertEqual(result, {key["A"]: 2, key["B"]: 1, key["C"]: 2})


if __name__ == "__main__":
    unittest.main()
