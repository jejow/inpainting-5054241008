"""Evaluasi GT penuh dan crop tepat pada persegi yang hilang."""
import warnings

import numpy as np
from skimage.metrics import structural_similarity

from .images import bounds

FIELDS = tuple(f"{metric}_{region}" for region in ("mask", "full")
               for metric in ("psnr", "ssim", "lpips"))


class Metrics:
    def __init__(self, device):
        import lpips
        from .weights import ensure

        ensure("squeeze")
        self.device = device
        # lpips 0.1.4 masih memakai nama parameter lama torchvision.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=UserWarning, module="torchvision.models._utils")
            self.model = lpips.LPIPS(net="squeeze", version="0.1", verbose=False).eval().to(device)

    def score(self, original, result):
        import torch

        def tensor(rgb):
            data = torch.from_numpy(np.ascontiguousarray(rgb))
            return data.permute(2, 0, 1)[None].to(self.device).float() / 127.5 - 1

        mse = np.mean((original.astype(np.float64) - result) ** 2)
        psnr = 10 * np.log10(255 ** 2 / mse) if mse else float("inf")
        ssim = structural_similarity(original, result, data_range=255, channel_axis=-1)
        with torch.inference_mode():
            distance = self.model(tensor(original), tensor(result)).item()
        return {"psnr": float(psnr), "ssim": float(ssim), "lpips": distance}

    def compare(self, original, result, mask):
        left, top, right, bottom = bounds(mask)
        crop = np.s_[top:bottom, left:right]
        if not mask[crop].all() or right - left != bottom - top:
            raise ValueError("Evaluasi mask menggunakan persegi penuh sesuai penugasan.")
        if right - left < 32:
            raise ValueError("Resolusi terlalu kecil untuk LPIPS. Gunakan foto lebih besar.")
        scores = {}
        for region, area in (("mask", crop), ("full", np.s_[:, :])):
            for key, value in self.score(original[area], result[area]).items():
                scores[f"{key}_{region}"] = value
        return scores
