"""Pastikan data tanpa bukti hanya bisa masuk alur uji sementara."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from src.dataset import inspect, preview


class TestProvisional(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.data = Path(temporary.name)
        (self.data / "raw/bukti").mkdir(parents=True)
        self.photos = self.data / "raw/foto"
        self.photos.mkdir()
        for n in range(10):
            exif = Image.Exif()
            exif[272] = "TEST_ONLY"
            Image.new("RGB", (180, 120), (0, n, 0)).save(self.photos / f"{n}.png", exif=exif)

    def test_missing_proof_is_not_a_pair(self):
        pairs, errors = inspect(self.data)
        self.assertEqual(len(pairs), 0)
        self.assertEqual(len(errors), 10)
        candidates, errors = inspect(self.data, provisional=True)
        self.assertEqual(errors, [])
        self.assertTrue(all(p.proof is None for p in candidates))
        self.assertEqual(len(candidates), 10)
        preview(candidates, self.data / "example")
        self.assertTrue((self.data / "example/kandidat.png").is_file())
        self.assertFalse((self.data / "example/kolase.png").exists())

    def test_exif_still_checked(self):
        Image.new("RGB", (180, 120), (0, 0, 2)).save(self.photos / "1.png")
        _, errors = inspect(self.data, provisional=True)
        self.assertTrue(any("EXIF" in problem for problem in errors))
