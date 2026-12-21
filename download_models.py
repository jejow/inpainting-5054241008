"""Unduh dan verifikasi LaMa serta backbone LPIPS sebelum demo offline."""
from src.weights import WEIGHTS, ensure

if __name__ == "__main__":
    for key in WEIGHTS:
        print("OK", ensure(key))
