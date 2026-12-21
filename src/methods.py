"""Ketiga metode hanya mendapat masukan yang sudah dihitamkan."""
import random
from time import perf_counter

import cv2
import numpy as np

from .config import RADIUS, SEED


def prepare(device="auto"):
    import torch

    random.seed(SEED)
    np.random.seed(SEED)
    cv2.setRNGSeed(SEED)
    torch.manual_seed(SEED)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA tidak tersedia. Gunakan --device cpu.")
    return device


def classical(damaged, mask, method, radius):
    """Fungsi inti untuk demo. Mask OpenCV berupa satu kanal 0 atau 255."""
    flags = {"telea": cv2.INPAINT_TELEA, "ns": cv2.INPAINT_NS}
    mask_u8 = mask.astype(np.uint8) * 255
    bgr = cv2.cvtColor(damaged, cv2.COLOR_RGB2BGR)
    restored = cv2.inpaint(bgr, mask_u8, radius, flags[method])
    return cv2.cvtColor(restored, cv2.COLOR_BGR2RGB)


class LaMa:
    def __init__(self, device):
        import torch
        from .weights import ensure

        self.device = device
        self.model = torch.jit.load(str(ensure("lama")), map_location=device).eval()

    def __call__(self, damaged, mask):
        import torch

        h, w = mask.shape
        # Sesuaikan dimensi ke kelipatan 8, tanpa meregangkan gambar.
        padding = ((0, -h % 8), (0, -w % 8))
        rgb = np.pad(damaged, padding + ((0, 0),), mode="symmetric")
        missing = np.pad(mask, padding, mode="symmetric")
        with torch.inference_mode():
            x = torch.from_numpy(rgb).permute(2, 0, 1)[None].float() / 255
            m = torch.from_numpy(missing)[None, None].float()
            result = self.model(x.to(self.device), m.to(self.device))
            result = result[0, :, :h, :w].permute(1, 2, 0).cpu().numpy()
        if not np.isfinite(result).all():
            raise ValueError("LaMa menghasilkan piksel tidak valid.")
        return np.rint(result.clip(0, 1) * 255).astype(np.uint8)


def restore(damaged, mask, method, radius=RADIUS, lama=None):
    if radius < 1 or radius > 100:
        raise ValueError("Radius harus 1 sampai 100 piksel.")
    start = perf_counter()
    if method == "lama":
        result = lama(damaged, mask)
    else:
        result = classical(damaged, mask, method, radius)
    # Semua metode hanya boleh mengubah piksel di dalam mask.
    result[~mask] = damaged[~mask]
    return result, perf_counter() - start
