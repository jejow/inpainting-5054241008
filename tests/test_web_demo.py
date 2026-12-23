"""Tes antarmuka lokal. Tidak memuat bobot dan tidak membutuhkan foto kamera."""
import base64
import io
import json
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

from web_demo import app, busy


def png(array):
    stream = io.BytesIO()
    Image.fromarray(array).save(stream, "PNG")
    stream.seek(0)
    return stream


class WebTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.image = np.full((80, 120, 3), [62, 132, 201], dtype=np.uint8)
        self.mask = np.zeros((80, 120), dtype=np.uint8)
        self.mask[6:56, 12:32] = 255

    def post(self, action, **fields):
        data = {"foto": (png(self.image), "foto.png"), **fields}
        return self.client.post("/api/" + action, data=data,
                                headers={"X-Inpaint": "studio"}, buffered=True)

    def test_catalog_and_routes(self):
        with self.client.get("/api/data") as response:
            data = response.get_json()
            self.assertEqual(len(data["photos"]), 10)
            self.assertEqual(len(data["summary"]), 27)
            self.assertEqual(sum(int(v["respons"]) for v in data["votes"]), 72)
            self.assertNotIn("kunci_privat", response.get_data(as_text=True))
        for path in ["/", "/web/studio.js", "/foto/02/40/lama.png"]:
            with self.client.get(path) as r:
                self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get("/foto/02/40/kunci_privat.png").status_code, 404)
        self.assertEqual(self.client.get("/data/raw/foto/01.jpg").status_code, 404)
        self.assertEqual(self.client.post("/api/proses").status_code, 403)

    def test_binary_mask(self):
        for invert in ("0", "1"):
            data = self.post("pratinjau", mask=(png(self.mask), "m.png"), invert=invert).get_json()
            ratio = (self.mask > 0).mean()
            self.assertAlmostEqual(data["share"], (ratio if invert == "0" else 1-ratio) * 100)

    def test_mismatched_empty_and_oversize_masks(self):
        for bad in (self.mask.T, self.mask * 0, self.mask * 0 + 255):
            r = self.post("pratinjau", mask=(png(bad), "bad.png"))
            self.assertEqual(r.status_code, 400)
        for fields in ({"pct": 44}, {"pct": 25, "x": 100}, {"pct": 25, "radius": 9}):
            self.assertEqual(self.post("proses", **fields).status_code, 400)

    @patch("web_demo.evaluator")
    def test_external_mask_is_not_ground_truth(self, evaluator):
        self.image[self.mask > 0] = 0
        r = self.post("proses", method="telea", mask=(png(self.mask), "mask.png"))
        msgs = [json.loads(line) for line in r.data.splitlines()]
        self.assertEqual([m["stage"] for m in msgs], ["run", "image", "done"])
        result = np.asarray(Image.open(io.BytesIO(base64.b64decode(msgs[1]["src"].split(",")[1]))))
        outside = self.mask == 0
        self.assertTrue(np.array_equal(self.image[outside], result[outside]))
        self.assertTrue(np.any(result[~outside]))
        evaluator.assert_not_called()
        self.assertFalse(busy.locked())

    @patch("web_demo.evaluator")
    def test_scores_use_original_and_requested_position(self, evaluator):
        evaluator.return_value.compare.return_value = {"psnr_mask": float("inf")}
        r = self.post("proses", method="ns", pct=25, x=3, y=7, radius=5)
        msgs = [json.loads(line) for line in r.data.splitlines()]
        self.assertEqual(msgs[-2]["scores"]["psnr_mask"], "inf")
        original, _, mask = evaluator.return_value.compare.call_args.args
        self.assertTrue(np.array_equal(self.image, original))
        self.assertEqual(mask.sum(), 49**2)
        self.assertTrue(mask[7:56, 3:52].all())
        self.assertFalse(busy.locked())
