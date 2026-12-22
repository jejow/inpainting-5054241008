# Image Inpainting · CPMK 4 Visi Komputer

**NRP 5054241008 · Track I · Tugas individu · ITS**

Tenggat di myITS Classroom pada 23 Desember 2026 pukul 23.59 WIB.

| Digit dari kanan | Aturan | Penugasan |
|---|---|---|
| D1 = 8 | Genap | Inpainting dengan Telea dan LaMa pretrained |
| D2 = 0 | 0 mod 3 = 0 | Navier–Stokes sebagai metode ketiga |
| D3 = 0 | 0 mod 3 = 0 | Mask persegi seluas 10%, 25%, dan 40% dari gambar |

## Mulai di laptop ini

Buka PowerShell di folder `inpainting-5054241008`. Python 3.12, library dan dua bobot model sudah disiapkan untuk pengguna Windows yang menjalankan uji awal. Jalankan latihan teknis kapan saja tanpa foto pribadi.

```powershell
python sample.py
python demo.py --image demo_output/ext_latihan.png --mask demo_output/ext_mask.png
```

Buka `grid.png` di folder yang dicetak terminal. Untuk mencoba perubahan parameter dengan cepat, jalankan dua perintah berikut.

```powershell
python demo.py --image demo_output/ext_latihan.png --mask demo_output/ext_mask.png --method telea --radius 1
python demo.py --image demo_output/ext_latihan.png --mask demo_output/ext_mask.png --method telea --radius 7
```

## 1. Masukkan foto

Potret minimal 10 foto di ITS atau lingkungan pribadi. Untuk setiap foto, potret lagi di lokasi yang sama dengan kertas bertuliskan **5054241008 dan tanggal pengambilan**. Salin file kamera asli tanpa mengubah EXIF. Ganti nama berkas saja agar pasangan memiliki ID yang sama di dua folder.

```text
data/raw/foto/01.jpg     data/raw/bukti/01.jpg
data/raw/foto/02.heic    data/raw/bukti/02.heic
...
data/raw/foto/10.jpg     data/raw/bukti/10.jpg
```

Gunakan huruf, angka, garis bawah, atau tanda hubung untuk ID. Ekstensi pasangan boleh berbeda. Program mendukung JPEG, HEIC/HEIF, PNG, TIFF, WebP. Awalan `ext_` disediakan untuk contoh eksternal dan diabaikan dalam eksperimen utama.

**Pernyataan izin foto — wajib dilengkapi mahasiswa sebelum pengumpulan.** Cantumkan apakah ada orang lain yang terlihat. Jika ada, minta izin mereka dan tulis pernyataan yang sesuai fakta. Bagikan data asli dan EXIF hanya kepada pihak yang berhak. Periksa pengaturan akses repo sebelum mengunggah.

```powershell
python run_all.py --check
```

Pemeriksaan mencakup jumlah pasangan, ID, file identik, keberadaan metadata kamera atau tanggal, serta kecocokan ukuran mask. Keterbacaan kertas, keaslian EXIF, izin dan isi adegan tetap harus diperiksa sendiri. Lihat `results/pratinjau/kolase.png` dan `results/pratinjau/posisi/`. Pastikan minimal dua foto memiliki area hilang pada tekstur seperti rumput, bata atau kain. Pastikan satu mask besar memotong struktur seperti garis pagar atau tepi gedung.

Posisi default di tengah. Untuk menggeser pusat mask ke area yang relevan, edit `data/posisi.csv` sebelum eksperimen. Contoh untuk foto 03 dan 07 berikut menggunakan pecahan lebar dari kiri dan tinggi dari atas.

```csv
id,x,y
03,0.35,0.50
07,0.60,0.45
```

Nilai x dan y berada di 0–1. Program menggeser persegi agar tetap muat dan mempertahankan panjang sisinya. Pakai foto dengan rasio wajar, misalnya 4:3. Mask 40% tidak selalu muat pada panorama.

## 2. Prediksi dan eksperimen

Commit `3e81c0a` mencatat usulan hipotesis Codex sebelum pengujian foto 01–08.
Hasil foto 09 dan 10 sudah dilihat pada uji awal. Pertahankan riwayat ini dan
laporkan kedua kelompok secara terpisah. Prediksi untuk data tambahan harus
dicatat sebelum menjalankan pengujian baru.

Saat bukti NRP belum lengkap, hasil uji teknis tersedia di
[`results/sementara/index.html`](results/sementara/index.html) setelah proses selesai.
Buka file ini di browser lokal. Pilih kelompok, ukuran mask dan wilayah pengukuran.
Klik gambar untuk menggeser pembatas antara hasil dan acuan.

| Perintah | Kegunaan |
|---|---|
| `python run_all.py --sementara --device cpu` | Jalankan ulang semua kombinasi sementara dengan CPU. |
| `python verifikasi.py --sementara` | Periksa hash, mask, piksel, PSNR, nilai metrik, jumlah kombinasi dan soal. |
| `python buat_galeri.py --sementara` | Buat ulang galeri dan formulir dari keluaran yang sudah lengkap, tanpa inferensi. |

Mode sementara tetap memeriksa keaslian berkas secara terbatas melalui EXIF,
jumlah sumber, pengulangan berkas, serta ukuran mask. Mode ini melaporkan bukti
yang kurang di `STATUS.md` dan tidak menghasilkan kolase bukti lengkap jika ada pasangan yang kurang.
Validasi untuk pengumpulan tetap mewajibkan satu foto bukti per foto utama.

Untuk menjalankan kembali proses setelah data dan bukti dilengkapi, gunakan perintah berikut.

```powershell
python run_all.py --check
python run_all.py
python verifikasi.py
```

Gunakan tanggal commit prediksi di slide 4. Saat siap menghimpun berkas tugas, pastikan semua foto asli dan bukti di `data/raw/` ikut masuk repo yang aksesnya sudah diatur. Setelah pengumpulan suara, sertakan juga `data/suara.csv` agar rekap bisa dibuat ulang.

### Rancangan dan keluaran

- Sisi terpanjang maksimal 512 piksel, proporsi tetap, orientasi mengikuti EXIF. Acuan adalah salinan RGB pada resolusi kerja sebelum mask. Berkas mentah tidak ditimpa.
- Panjang sisi mask dalam piksel adalah `round(sqrt(lebar × tinggi × persen / 100))`. Luas aktual dicatat. Piksel di dalam mask dihitamkan sebelum pemulihan. Setiap metode menerima input dan mask yang sama. Hasil di luar mask dikembalikan persis ke input.
- Metode klasik memakai OpenCV radius 3 piksel. LaMa memakai Big-LaMa TorchScript dengan padding simetris ke kelipatan delapan, lalu hasil dipotong ke dimensi semula. Seed 1008. Perangkat otomatis CPU atau CUDA, dapat dipilih dengan `--device cpu`.
- PSNR dalam dB dan SSIM dihitung pada RGB dengan rentang 255. LPIPS memakai SqueezeNet v0.1 dengan input RGB pada rentang −1 sampai 1. Akhiran `_mask` berarti crop tepat seluas persegi. Akhiran `_full` berarti seluruh gambar. PSNR dan SSIM lebih tinggi serta LPIPS lebih rendah menunjukkan kedekatan lebih besar ke acuan menurut masing-masing metrik. PSNR bernilai inf bila galat nol.
- Kolom `seconds` mengukur satu pemulihan setelah pemanasan, termasuk konversi dan pengembalian piksel luar mask. Waktu muat model, baca/tulis berkas dan penghitungan metrik dikecualikan. Waktu dapat berubah antarproses.
- Dengan 10 foto, ada 90 baris utama. Ablation membandingkan radius Telea 1, 3, 5 dan 7 pada semua mask. Ada 120 baris ablation dengan 30 hasil radius 3 dipakai ulang. Rata-rata dihitung per kelompok dengan bobot yang sama untuk setiap foto.

| Lokasi di results/ | Isi |
|---|---|
| `gambar/<id>/mask_<persen>/` | Input, mask, tiap metode, variasi Telea, grid dan zoom pada batas mask |
| `metrik.csv` dan `ringkasan.csv` | Skor per gambar dan rata-rata per metode serta ukuran mask |
| `index.html`, `per_kelompok.csv`, `ablation_per_kelompok.csv` | Galeri dan tabel untuk foto baru, foto uji awal dan semua foto. Penanda uji awal mengikuti hash foto. |
| `ablation.csv`, `ringkasan_ablation.csv`, `ablation.png` | Hasil per radius, rata-rata dan grafik |
| `pengaturan.json` | Perangkat, versi, seed, ukuran kerja dan identitas sumber |
| `survei/soal/` | Perbandingan A/B/C tanpa nama metode |
| `survei/rekap.csv` dan `survei/per_kasus.csv` | Jumlah suara setelah data responden dimasukkan |

## 3. Lakukan survei dan analisis

Formulir mandiri tersedia sebagai `survei/pilih.html`. File ini memuat semua
panel A/B/C dan tidak memerlukan internet. Buka di peramban, pilih satu jawaban
per kasus, lalu simpan file `suara-*.csv`. Gunakan hanya satu file per orang
dan pastikan minimal lima orang yang berbeda benar-benar mengisi. Jangan
membagikan kunci, galeri berlabel, atau gambar mentah kepada responden.

Simpan hasil unduhan responden dalam satu folder, misalnya `jawaban/`.
Jalankan `python gabung_suara.py jawaban` untuk keluaran utama atau
`python gabung_suara.py jawaban --sementara` untuk uji sementara. Hasil
sementara memakai `data/suara_sementara.csv` dan rekap yang terpisah.
Pastikan data dan hasil pemulihan pada formulir tetap identik dengan eksperimen
yang dilaporkan. Jika berubah, kumpulkan penilaian baru.

Alternatif pengisian manual berikut menggunakan CSV bersama.

Tunjukkan hanya gambar dalam `results/survei/soal/` kepada minimal lima responden. Minta setiap orang memilih gambar paling realistis per kasus. Posisi A/B/C diacak konsisten per kasus dengan seed tetap. Simpan `kunci_privat.csv` untuk perhitungan.

Salin `results/survei/form_kosong.csv` sebagai `data/suara.csv`. Isi satu kolom per responden, hanya A, B atau C, tanpa mengubah ID kasus. Tambahkan R6 dan seterusnya bila diperlukan. Gunakan pemisah koma. Setelah lengkap, jalankan `python run_all.py --rekap`. Eksekusi penuh `python run_all.py` juga menghitung ulang suara jika CSV tersedia. Jika mengganti data atau metode, gunakan formulir dan penilaian baru yang sesuai.

Interpretasikan grafik dan pilih minimal tiga kasus gagal. Sertakan gambar, zoom, penyebab berbasis teori dan usulan perbaikan. **Tulis sendiri analisis kasus gagal serta perbandingan hipotesis dengan hasil tanpa AI.** Lengkapi deklarasi AI dan catatan perubahan pribadi.

## 4. Live demo dengan masukan dari dosen

```powershell
python demo.py --image "C:\Demo\foto.jpg" --mask "C:\Demo\mask.png" --radius 3
python demo.py --image "C:\Demo\foto.jpg" --mask "C:\Demo\mask.png" --method ns --radius 7
```

Ganti kedua path sesuai file dosen. Gambar dan mask harus berdimensi sama setelah orientasi EXIF. Area putih berarti hilang. Gunakan `--invert` jika hitam berarti hilang. Demo menerima bentuk mask bebas dan tidak menghitung skor terhadap foto yang belum tentu memiliki acuan.

- `--method all` menjalankan ketiganya. Pilihan satu metode ialah `telea`, `ns`, atau `lama`. Radius memengaruhi dua metode OpenCV.
- `--max-side 320` memperkecil input untuk latihan CPU. `--max-side 0` mempertahankan ukuran asli dan dapat memerlukan lebih banyak memori serta waktu. Ukuran kerja demo terpisah dari eksperimen.
- Keluaran tersedia di `demo_output/`. Untuk menjelaskan kode, pelajari `classical()` dalam `src/methods.py`, `square_mask()` dalam `src/images.py` dan `compare()` dalam `src/metrics.py`.

## Instalasi pada komputer baru

Gunakan Python 3.12. Contoh PowerShell untuk CPU berikut menjalankan Python dari virtual environment tanpa perlu mengubah kebijakan PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe download_models.py
```

Pakai `.\.venv\Scripts\python.exe` untuk mengganti `python` pada perintah di atas jika environment belum diaktifkan. Bobot diunduh ke cache PyTorch pengguna, diverifikasi dengan SHA-256 dan dikecualikan dari Git. Siapkan sekali sebelum demo offline.

```powershell
python -m unittest discover -s tests -v
python -m unittest tests.smoke_models -v
```

Tes kedua bersifat opsional, lebih lama, dan menggunakan model asli dengan sepuluh pola sintetis di direktori sementara. Semua uji teknis terpisah dari data pribadi.

## Rujukan implementasi

- [OpenCV inpaint](https://docs.opencv.org/4.x/d7/d8b/group__photo__inpaint.html)
- [LaMa, implementasi penulis](https://github.com/advimman/lama) dan [distribusi bobot TorchScript dari IOPaint](https://github.com/Sanster/IOPaint/blob/main/iopaint/model/lama.py)
- [LPIPS, Perceptual Similarity](https://github.com/richzhang/PerceptualSimilarity)
