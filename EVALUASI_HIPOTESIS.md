# Evaluasi lima hipotesis inpainting

**Empat dari lima prediksi sesuai dengan hasil uji sementara.** Pada foto keramik dan teralis, Telea menghasilkan SSIM lebih tinggi daripada Navier–Stokes. Hasil ini berlawanan dengan prediksi pertama.

## Sumber dan cakupan

OpenAI Codex merumuskan [lima prediksi awal](HIPOTESIS.md) dan menghitung perbandingan di bawah ini dari [metrik per foto](results/sementara/metrik.csv). Commit `3e81c0a` mencatat prediksi sebelum pengujian foto 01–08. Foto 09 dan 10 sudah masuk uji awal sehingga keduanya tidak ikut dalam evaluasi.

Perhitungan menggunakan 8 foto × 3 ukuran mask × 3 metode, sehingga tersedia 72 hasil restorasi. Setiap foto memiliki bobot yang sama. SSIM, LPIPS dan PSNR di bawah ini hanya mengukur area mask. Uji radius Telea dan suara survei terpisah dari pengujian hipotesis.

## 1. SSIM pada keramik dan teralis dengan mask 10%

**Hasil berlawanan dengan prediksi.** Navier–Stokes diperkirakan lebih baik dalam mempertahankan garis. Telea justru mencatat SSIM lebih tinggi pada kedua foto.

| Foto | Telea | Navier–Stokes |
|---|---:|---:|
| 03 Keramik | 0,2447 | 0,2309 |
| 06 Teralis | 0,1927 | 0,1593 |
| **Rata-rata** | **0,2187** | **0,1951** |

Selisih terbesar muncul pada teralis. Keunggulan Telea pada dua contoh ini belum cukup untuk menyimpulkan bahwa Telea selalu lebih baik pada objek bergaris.

## 2. LPIPS pada mask 40%

**Hasil sesuai dengan prediksi.** LaMa menghasilkan LPIPS rata-rata terendah, yaitu **0,2916**, dibandingkan dengan Telea 0,6127 dan Navier–Stokes 0,6382. Pada kedelapan foto, LPIPS LaMa selalu lebih rendah daripada kedua metode klasik. Artinya, menurut metrik ini, area hasil pemulihan LaMa paling dekat dengan acuan pada setiap foto.

## 3. SSIM pada tiga foto berpola dengan mask 25%

**Hasil sesuai dengan prediksi untuk rata-rata tiga foto.** LaMa unggul pada anyaman dan kemeja. Pada kain bermotif, Telea unggul tipis atas Navier–Stokes dan keduanya mengungguli LaMa.

| Foto | Telea | Navier–Stokes | LaMa |
|---|---:|---:|---:|
| 02 Anyaman | 0,0591 | 0,0546 | 0,2922 |
| 07 Kain bermotif | 0,2412 | 0,2394 | 0,1627 |
| 08 Kemeja | 0,4006 | 0,3903 | 0,4776 |
| **Rata-rata** | **0,2337** | **0,2281** | **0,3108** |

Selisih pada anyaman paling memengaruhi hasil. SSIM LaMa di foto itu melampaui Telea sekitar 0,233, lebih besar daripada selisih 0,079 yang menguntungkan Telea pada kain bermotif.

## 4. PSNR saat luas mask bertambah dari 10% ke 40%

**Hasil sesuai dengan prediksi.** Ketiga metode mencatat PSNR rata-rata lebih rendah pada mask 40% dibandingkan dengan 10%. Penurunan terbesar terjadi pada Navier–Stokes dan yang terkecil pada LaMa.

| Metode | Mask 10% | Mask 25% | Mask 40% | Perubahan dari 10% ke 40% |
|---|---:|---:|---:|---:|
| Telea | 16,62 dB | 16,34 dB | 15,85 dB | −0,77 dB |
| Navier–Stokes | 16,60 dB | 16,39 dB | 15,68 dB | −0,91 dB |
| LaMa | 17,75 dB | 17,81 dB | 17,57 dB | −0,18 dB |

Prediksi membandingkan kedua ukuran ujung. PSNR LaMa sempat naik pada mask 25%. Pada lima dari delapan foto, PSNR LaMa bahkan lebih tinggi pada mask 40% daripada 10%. Penurunan pada foto 08 sebesar 5,10 dB ikut menarik rata-rata ke bawah. Semua selisih menggunakan nilai sebelum pembulatan.

## 5. Median waktu pemulihan per foto di CPU

**Hasil sesuai dengan prediksi.** Pada setiap ukuran mask, median waktu Telea dan Navier–Stokes di bawah 0,19 detik, sedangkan LaMa memerlukan sekitar 10 detik per foto.

| Luas mask | Telea | Navier–Stokes | LaMa |
|---|---:|---:|---:|
| 10% | 0,046 detik | 0,072 detik | 9,834 detik |
| 25% | 0,098 detik | 0,126 detik | 10,305 detik |
| 40% | 0,123 detik | 0,185 detik | 10,164 detik |

Setiap sel menunjukkan median dari delapan pengukuran pada CPU yang sama setelah pemanasan. Perbandingan ini berlaku untuk konfigurasi uji tersebut.

## Cara memeriksa angka

Di `metrik.csv`, pilih ID 01–08 dan kelompokkan menurut `method` serta `percent`. Gunakan rata-rata `ssim_mask` untuk 03 dan 06 pada hipotesis 1, serta 02, 07 dan 08 pada hipotesis 3. Untuk hipotesis 2, 4 dan 5, gunakan seluruh delapan foto dan cocokkan dengan kolom `lpips_mask`, `psnr_mask` dan `median_seconds` pada kelompok `baru` di [per_kelompok.csv](results/sementara/per_kelompok.csv).
