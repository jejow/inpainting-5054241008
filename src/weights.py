"""Unduh bobot sekali ke cache PyTorch di luar repo dan periksa integritas."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

WEIGHTS = {
    "lama": (
        "https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt",
        "344c77bbcb158f17dd143070d1e789f38a66c04202311ae3a258ef66667a9ea9",
    ),
    "squeeze": (
        "https://download.pytorch.org/models/squeezenet1_1-b8a52dc0.pth",
        "b8a52dc049b60e4b6ab68ad0df457362afab8b6304b2febdc1650a5dab4d7e7b",
    ),
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ensure(key):
    import torch

    url, expected = WEIGHTS[key]
    folder = Path(torch.hub.get_dir()) / "checkpoints"
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / url.split("/")[-1]
    if path.exists():
        if digest(path) != expected:
            raise ValueError(f"SHA-256 berbeda. Pindahkan dahulu file {path} lalu ulangi unduhan.")
        return path

    print(f"Mengunduh {path.name} ...", flush=True)
    with NamedTemporaryFile(dir=folder, delete=False) as stream:
        temp = Path(stream.name)
    try:
        with requests.get(url, stream=True, timeout=(20, 240)) as response:
            response.raise_for_status()
            with temp.open("wb") as stream:
                for block in response.iter_content(256 * 1024):
                    stream.write(block)
        if digest(temp) != expected:
            raise ValueError(f"Unduhan {path.name} tidak lolos pemeriksaan SHA-256.")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path
