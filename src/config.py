"""Parameter tetap eksperimen. Semua lokasi relatif terhadap repo."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
NRP = "5054241008"
SEED = 1008
MAX_SIDE = 512
PERCENTS = (10, 25, 40)
METHODS = ("telea", "lama", "ns")
LABELS = {"telea": "Telea", "lama": "LaMa", "ns": "Navier-Stokes"}
RADIUS = 3
RADII = (1, 3, 5, 7)
