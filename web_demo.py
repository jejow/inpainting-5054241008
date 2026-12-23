"""Studio lokal untuk membandingkan hasil tersimpan dan melakukan inferensi CPU."""
import argparse
import base64
import io
import json
import math
import threading
import webbrowser
from functools import lru_cache
from urllib.request import urlopen

import numpy as np
from flask import Flask, Response, abort, jsonify, request, send_file
from PIL import Image
from werkzeug.serving import make_server

from src.config import DATA, MAX_SIDE, METHODS, PERCENTS, RADII, RESULTS, ROOT
from src.images import hide, read_pair, read_rgb, square_mask
from src.methods import LaMa, prepare, restore
from src.report import read_csv

OUT = RESULTS / "sementara"
app = Flask(__name__, static_folder=str(ROOT / "web"), static_url_path="/web")
app.config.update(MAX_CONTENT_LENGTH=36 * 1024 * 1024, MAX_FORM_PARTS=16,
                  TRUSTED_HOSTS=["127.0.0.1", "localhost"])
busy = threading.Lock()


@app.before_request
def same_origin():
    if request.method == "POST" and (
        request.headers.get("X-Inpaint") != "studio"
        or request.headers.get("Origin", request.host_url.rstrip("/")) != request.host_url.rstrip("/")
    ):
        abort(403)


@app.after_request
def private(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; "
        "object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
    )
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Foto dan mask maksimal 36 MB jika digabungkan."), 413


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/api/health")
def health():
    return jsonify(app="inpaint-lab", device="cpu")


@lru_cache(maxsize=1)
def catalog():
    settings = json.loads((OUT / "pengaturan.json").read_text("utf-8"))
    names = {r["sha256"]: r["subjek"] for r in read_csv(DATA / "subjek.csv")}
    pilots = {r["sha256"] for r in read_csv(DATA / "foto_uji_awal.csv")}
    photos = {key: dict(id=key, name=names.get(h, "Foto " + key), pilot=h in pilots, cases={})
              for key, h in settings["sources"].items()}
    for r in read_csv(OUT / "metrik.csv"):
        photo = photos[r["id"]]
        photo.update(w=int(r["width"]), h=int(r["height"]))
        case = photo["cases"].setdefault(r["percent"], dict(
            x=int(r["x"]), y=int(r["y"]), side=int(r["side"]), scores={}))
        case["scores"][r["method"]] = {k: v for k, v in r.items()
                                      if k.startswith(("psnr_", "ssim_", "lpips_")) or k == "seconds"}
    return photos


@app.get("/api/data")
def data():
    return jsonify(photos=list(catalog().values()), summary=read_csv(OUT / "per_kelompok.csv"),
                   radii=read_csv(OUT / "ablation_per_kelompok.csv"),
                   votes=read_csv(DATA / "rekap_survei.csv"))


@app.get("/foto/<key>/<int:pct>/<label>.png")
def photo_file(key, pct, label):
    if key not in catalog() or pct not in PERCENTS or label not in (*METHODS, "acuan", "mask", "input"):
        abort(404)
    folder = OUT / "gambar" / key
    if label != "acuan":
        folder = folder / f"mask_{pct}"
    return send_file(folder / f"{label}.png")


def picture(array):
    buf = io.BytesIO()
    if array.dtype == bool:
        array = array.astype(np.uint8) * 255
    Image.fromarray(array).save(buf, "PNG", compress_level=2)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def checked_file(file):
    stream = file.stream
    with Image.open(stream) as im:
        if im.width * im.height > 32_000_000 or im.format not in {
            "JPEG", "PNG", "WEBP", "HEIF", "AVIF", "BMP", "TIFF"
        }:
            raise ValueError("Gunakan gambar JPEG, PNG, HEIC atau WebP maksimal 32 megapiksel.")
    stream.seek(0)
    return stream


def get_pair():
    key = request.form.get("id", "")
    if key in catalog():
        source = OUT / "gambar" / key / "acuan.png"
    elif not key and "foto" in request.files:
        source = checked_file(request.files["foto"])
    else:
        raise ValueError("Pilih atau unggah foto terlebih dahulu.")
    if "mask" in request.files:
        image, mask = read_pair(source, checked_file(request.files["mask"]), MAX_SIDE,
                                request.form.get("invert") == "1")
    else:
        image, mask = read_rgb(source), None
    if min(image.shape[:2]) < 32:
        raise ValueError("Kedua sisi gambar harus berukuran minimal 32 piksel setelah diperkecil.")
    return image, mask


@app.errorhandler(Image.DecompressionBombError)
@app.errorhandler(OSError)
def bad_image(_):
    return jsonify(error="Gambar gagal dibaca. Periksa ukuran dan format berkas."), 400


@app.errorhandler(ValueError)
def invalid(error):
    return jsonify(error=str(error)), 400


@app.post("/api/pratinjau")
def preview():
    image, mask = get_pair()
    h, w = image.shape[:2]
    info = dict(src=picture(image), w=w, h=h)
    if mask is not None:
        info.update(mask=picture(mask), share=float(mask.mean()) * 100)
    return jsonify(info)


def mask_from_form(image, form):
    h, w = image.shape[:2]
    pct = int(form.get("pct", 0))
    if pct not in PERCENTS:
        raise ValueError("Luas mask harus 10%, 25%, atau 40%.")
    side = round(math.sqrt(w * h * pct / 100))
    x, y = int(form.get("x", 0)), int(form.get("y", 0))
    if not 0 <= x <= w-side or not 0 <= y <= h-side:
        raise ValueError("Kotak mask berada di luar foto.")
    return square_mask(image.shape, pct, ((x + side/2) / w, (y + side/2) / h))


@lru_cache(maxsize=1)
def model():
    return LaMa(prepare("cpu"))


@lru_cache(maxsize=1)
def evaluator():
    from src.metrics import Metrics
    return Metrics(prepare("cpu"))


def line(**fields):
    return json.dumps(fields, allow_nan=False, separators=(",", ":")) + "\n"


def compute(image, mask, methods, radius, known):
    # Kirim metode klasik terlebih dahulu agar hasilnya bisa dibuka sambil menunggu LaMa.
    damaged = hide(image, mask)
    restored = {}
    can_score = known and mask.sum() >= 32**2
    for method in methods:
        yield line(stage="run", method=method)
        try:
            result, seconds = restore(damaged, mask, method, radius, model() if method == "lama" else None)
            restored[method] = result
            yield line(stage="image", method=method, src=picture(result), seconds=seconds)
        except Exception:
            app.logger.exception("Inferensi gagal pada %s", method)
            yield line(stage="warning", method=method,
                       message=f"{method.upper()} gagal diproses. Periksa dependensi dan bobot model.")
    if can_score and restored:
        yield line(stage="score")
        try:
            for method, result in restored.items():
                scores = evaluator().compare(image, result, mask)
                yield line(stage="metrics", method=method,
                           scores={k: v if math.isfinite(v) else "inf" for k, v in scores.items()})
        except Exception:
            app.logger.exception("Metrik gagal dihitung")
            yield line(stage="warning", message="Gambar tersedia. Periksa instalasi LPIPS untuk metrik.")
    elif known:
        yield line(stage="warning", message="Sisi mask kurang dari 32 px. Evaluasi metrik dilewati.")
    yield line(stage="done")


@app.post("/api/proses")
def process():
    image, mask = get_pair()
    known = mask is None and request.form.get("reference", "1") == "1"
    if mask is None:
        mask = mask_from_form(image, request.form)
    choice = request.form.get("method", "all")
    radius = int(request.form.get("radius", 3))
    if choice not in (*METHODS, "all") or radius not in RADII:
        raise ValueError("Periksa metode dan radius.")
    methods = ("telea", "ns", "lama") if choice == "all" else (choice,)
    if not busy.acquire(blocking=False):
        return jsonify(error="CPU sedang memproses gambar lain. Coba lagi sesaat lagi."), 409
    response = Response(compute(image, mask, methods, radius, known),
                        mimetype="application/x-ndjson")
    response.call_on_close(busy.release)
    return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5054)
    parser.add_argument("--open", action="store_true", help="Buka di browser utama.")
    args = parser.parse_args()
    url = f"http://127.0.0.1:{args.port}/"
    if args.open:
        try:
            with urlopen(url + "api/health", timeout=1) as r:
                if json.load(r).get("app") == "inpaint-lab":
                    webbrowser.open(url)
                    return
        except (OSError, ValueError):
            pass
    server = make_server("127.0.0.1", args.port, app, threaded=True)
    print("Inpaint Lab", url, "\nTekan Ctrl+C untuk berhenti.", flush=True)
    if args.open:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
