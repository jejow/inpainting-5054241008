"""Tes integrasi opsional dengan model asli dan pola sintetis sementara."""
import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from sample import pattern
from src.dataset import Photo
from src.experiment import experiment
from src.images import read_rgb, save
from src.metrics import FIELDS
from src.weights import digest


class TestModels(unittest.TestCase):
    def test_ten_inputs(self):
        with TemporaryDirectory() as temporary:
            folder = Path(temporary)
            photos = []
            for i in range(10):
                name = f"ext_test_{i:02}"
                path = folder / f"{name}.png"
                save(path, np.roll(pattern(137, 115), 7 * i, axis=1))
                photos.append(Photo(name, path, None, (0.5, 0.5), digest(path)))
            experiment(photos, folder, "cpu")
            for name, n in (("metrik", 90), ("ablation", 120),
                            ("ringkasan", 9), ("ringkasan_ablation", 12)):
                with (folder / f"{name}.csv").open(encoding="utf-8") as file:
                    rows = list(csv.DictReader(file))
                self.assertEqual(len(rows), n)
                for row in rows:
                    for field in FIELDS:
                        self.assertTrue(math.isfinite(float(row[field])))
            self.assertEqual(len(list((folder / "survei" / "soal").glob("*.png"))), 30)
            self.assertEqual(len(list(folder.glob("gambar/*/mask_*/zoom.png"))), 30)
            for case in folder.glob("gambar/*/mask_*"):
                gt = read_rgb(case.parent / "acuan.png")
                with Image.open(case / "mask.png") as image:
                    mask = np.asarray(image) > 0
                for name in ("lama", "telea", "ns"):
                    result = read_rgb(case / f"{name}.png")
                    np.testing.assert_array_equal(gt[~mask], result[~mask])
                    self.assertTrue(result[mask].any())
