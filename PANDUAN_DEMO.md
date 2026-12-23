# Demo inpainting untuk asdos

Untuk latihan bicara, buka [naskah demo dan penjelasan kode](NASKAH_DEMO.md). Di sana setiap langkah terhubung ke baris kode GitHub yang bisa ditunjukkan saat menjawab pertanyaan.

**Mulai dari foto 02, anyaman dengan mask 40%.** Tunjukkan lubangnya, jalankan ketiga metode, lalu cocokkan pola yang muncul di tengah dengan foto acuan. Setelah itu, gunakan satu contoh ketika hasil yang tampak meyakinkan ternyata salah.

![Anyaman dengan mask 40%, tiga hasil pemulihan dan foto acuan](results/sementara/gambar/02/mask_40/grid.png)

## Sebelum maju

### Jalur cepat di browser

1. Klik dua kali **`Buka_InpaintLab.bat`**. Biarkan terminal terbuka. Di [Inpaint Lab](http://127.0.0.1:5054/), klik **Panduan → Coba anyaman dengan mask 40%**. Tunjukkan foto ketika status masih **Hasil tersimpan**.
2. Klik **Lihat masukan** untuk menunjukkan piksel hitam yang diterima metode. Pilih **Semua metode → Jalankan inpainting**. Sambil menunggu LaMa, klik tab Telea dan Navier–Stokes untuk melihat hasil yang sudah selesai. Setelah selesai, tunjukkan status **Hasil demo**.
3. Klik tab LaMa dan ikon garis pembagi. Geser pembatas untuk membandingkan bentuk lubang anyaman dengan acuan. Kembali ke tampilan berdampingan, lalu pilih **Lihat sumber → Tampilkan mask** jika masukan hitam masih terlihat.
4. Pilih Telea di menu metode untuk menguji radius 1 dan 7 secara cepat. Jalankan ulang setiap kali radius berubah. Di bagian **Perbandingan metode**, ubah wilayah penilaian dari area mask ke foto penuh.
5. Buka **Eksperimen**. Pilih semua foto dengan mask 25% untuk slide 7, lalu kelompok foto baru untuk slide 10. Rekap survei tetap mencakup enam kasus. Untuk berkas asdos, kembali ke Studio lalu unggah gambar dan mask dengan dimensi yang sama.

### Jalur terminal dan penjelasan kode

1. Sambungkan laptop ke daya. Buka PowerShell di folder `inpainting-5054241008`, tempat `demo.py` berada. Jika memakai komputer baru, ikuti [instalasi di README](README.md#instalasi-pada-komputer-baru) sebelum sesi.
2. Siapkan [presentasi](Presentasi/Draf_Inpainting_5054241008_Ardhian_Junior_Caesar.pdf), [galeri](results/sementara/index.html) dan editor kode. Untuk galeri, buka `index.html` dari folder lokal yang sudah diekstrak lengkap. GitHub hanya menampilkan kode HTML.
3. Jalankan sekali demo di bawah. Pastikan LaMa berhasil dimuat di CPU dan file `grid.png` terbuka. Simpan [panel pembanding](results/sementara/gambar/02/mask_40/grid.png) sebagai cadangan. Jika memakai hasil tersimpan, sampaikan bahwa itu hasil eksperimen sebelumnya.

**Jika hanya mendapat tiga menit**, jalankan demo anyaman, tunjukkan perbedaan Telea dan LaMa, lalu buka foto 09 di galeri untuk menjelaskan kegagalan LaMa. Tutup dengan angka kualitas dan waktu pada slide 14.

## 1. Menit 0–1 · Tujuan dan masukan

Contoh pembukaan untuk slide 1–3

> Saya menguji seberapa baik tiga metode mengisi bagian foto yang sengaja dihilangkan. Karena foto utuhnya masih ada, hasilnya bisa saya bandingkan dengan isi aslinya. Ada 10 foto, masing-masing dengan tiga ukuran mask. Jadi ada 30 kasus dan 90 hasil pemulihan.

Jalankan blok berikut. Jendela pertama menampilkan [gambar rusak](results/sementara/gambar/02/mask_40/input.png) dan jendela kedua menampilkan [mask](results/sementara/gambar/02/mask_40/mask.png).

```powershell
$kasus = "results/sementara/gambar/02/mask_40"
Invoke-Item -LiteralPath "$kasus/input.png"
Invoke-Item -LiteralPath "$kasus/mask.png"
python demo.py --image "$kasus/input.png" --mask "$kasus/mask.png" --method all --radius 3 --device cpu --out demo_output/anyaman
```

Sambil menunggu LaMa, tunjuk bagian putih pada mask dan kotak hitam pada gambar.

> Warna putih pada mask menandai lokasi yang harus diisi. Pada gambar masukan, piksel di lokasi itu sudah diubah menjadi nol. Kalau ada objek hitam asli di luar mask, program tetap mempertahankannya. Ketiga metode mendapat gambar rusak dan mask yang sama.

**Mengapa ukuran kotaknya 280 × 280?** Resolusi kerja foto 02 adalah 384 × 512 piksel. Target 40% mengacu pada luas. Panjang sisi persegi diperoleh dari `round(√(384 × 512 × 0,40)) = 280`. Setelah pembulatan, luas yang tertutup mencapai 39,88%. Posisi pusat mengikuti [data/posisi.csv](data/posisi.csv).

## 2. Menit 1–3 · Baca hasil dan tunjukkan kodenya

Buka `grid.png` yang lokasinya dicetak terminal. Untuk contoh di atas, perintahnya sebagai berikut.

```powershell
$hasil = "demo_output/anyaman/input_all_r3_05e97234c7"
Invoke-Item -LiteralPath "$hasil/grid.png"
Invoke-Item -LiteralPath "$hasil/zoom.png"
Invoke-Item -LiteralPath "results/sementara/gambar/02/acuan.png"
```

Jika berkas masukan berubah, ikuti lokasi baru yang dicetak terminal. Panel demo berisi empat kolom. Panel eksperimen di galeri menambahkan kolom acuan.

| Kolom yang ditunjuk | Penjelasan lisan untuk slide 5–6 dan 11 |
|---|---|
| Input | Di dalam persegi, seluruh informasi warna dan pola sudah dihapus. Garis anyaman masih tampak di tepinya. |
| Telea | Telea mengisi dari tepi ke dalam menggunakan informasi tetangga. Pada contoh ini, sapuan dari empat sisi bertemu seperti huruf X. Lubang-lubang kecil anyaman menghilang. |
| LaMa | Model Big-LaMa pralatih menggunakan konteks yang luas melalui konvolusi Fourier. Pola berlubang muncul kembali. Geser pembatas terhadap acuan dan perhatikan ukuran serta letak lubang yang berubah. |
| Navier–Stokes | Metode ini meneruskan arah garis dengan intensitas serupa dari batas mask. Pada anyaman ini terlihat garis-garis memanjang ke tengah. Persilangan serat tidak terbentuk kembali. |

Di [galeri](results/sementara/index.html), pilih **Semua foto → 40% → Detail area → Area mask**. Cari foto 02, klik Telea lalu geser pembatas. Ulangi untuk LaMa. SSIM pada area ini **0,068 untuk Telea dan 0,285 untuk LaMa**. Angka itu berlaku untuk satu foto.

### Jika diminta membedah kode

| Buka fungsi berikut | Bagian yang perlu ditunjuk |
|---|---|
| [demo.py](demo.py) · `main()` | Membaca opsi, membuat input rusak, memuat model sekali, menjalankan metode lalu menyimpan gambar dan waktu. |
| [src/images.py](src/images.py) · `read_pair()`, `hide()` | Memeriksa kesamaan dimensi setelah orientasi EXIF. Mask diperkecil dengan tetangga terdekat agar batas biner terjaga. Baris `damaged[mask] = 0` menghapus area sasaran. |
| [src/images.py](src/images.py) · `square_mask()` | Eksperimen membentuk persegi dari persentase luas. Demo dengan mask eksternal langsung membaca bentuk yang diberikan. |
| [src/methods.py](src/methods.py) · `classical()` | Mengubah urutan warna RGB ke BGR dan mask menjadi satu kanal 0/255. `cv2.inpaint` memakai flag Telea atau NS dan radius dalam piksel. Hasil dikembalikan ke RGB. |
| [src/methods.py](src/methods.py) · `LaMa.__call__()` | Menambah piksel di tepi jika ukuran belum kelipatan delapan. RGB dibagi 255, mask menjadi 0/1, model membuat prediksi dan hasil dipotong kembali. Proyek menggunakan bobot siap pakai tanpa pelatihan ulang. |
| [src/methods.py](src/methods.py) · `restore()` | `result[~mask] = damaged[~mask]` menyalin persis piksel yang harus dipertahankan. Tanda `~` membalik mask boolean. |
| [src/experiment.py](src/experiment.py) dan [src/metrics.py](src/metrics.py) | Eksperimen membandingkan hasil dengan acuan. `Metrics.compare()` mengukur persegi yang hilang dan foto utuh secara terpisah. |

**Buktikan piksel di luar mask tetap sama.** Jalankan dari PowerShell setelah demo anyaman. Setiap baris menghitung jumlah piksel yang berubah di luar mask. Ketiganya seharusnya nol.

```powershell
@'
from pathlib import Path
import numpy as np
from PIL import Image
p = Path("demo_output/anyaman/input_all_r3_05e97234c7")
def baca(nama):
    return np.array(Image.open(p / (nama + ".png")))
luar = baca("mask") == 0
for metode in ("telea", "lama", "ns"):
    beda = np.any(baca(metode) != baca("input"), axis=2)
    print(metode, np.count_nonzero(beda & luar))
'@ | python -
```

## 3. Menit 3–4 · Ubah satu parameter

Gunakan foto, mask dan resolusi yang sama. Radius mengatur jangkauan tetangga dalam piksel untuk Telea dan Navier–Stokes. LaMa tidak memakai parameter ini.

```powershell
$kasus = "results/sementara/gambar/02/mask_40"
foreach ($r in 1,7) {
    python demo.py --image "$kasus/input.png" --mask "$kasus/mask.png" --method telea --radius $r --out demo_output/anyaman
}
```

Bandingkan `zoom.png` di kedua folder hasil. Gunakan [grafik slide 9](results/sementara/ablation.png) untuk membedakan contoh satu foto dari rata-rata eksperimen.

| Radius | PSNR anyaman 40% | SSIM anyaman 40% | PSNR rata-rata 10 foto, mask 40% | Waktu rata-rata 10 foto |
|---|---:|---:|---:|---:|
| [1 px](results/sementara/gambar/02/mask_40/telea_r1.png) | 12,50 dB | 0,051 | 14,35 dB | 0,063 dtk |
| [3 px](results/sementara/gambar/02/mask_40/telea.png) | 14,08 dB | 0,068 | 15,11 dB | 0,135 dtk |
| [5 px](results/sementara/gambar/02/mask_40/telea_r5.png) | 14,32 dB | 0,065 | 15,25 dB | 0,376 dtk |
| [7 px](results/sementara/gambar/02/mask_40/telea_r7.png) | 14,43 dB | 0,064 | 15,31 dB | 0,624 dtk |

> Pada anyaman, radius 7 memberi PSNR tertinggi, tetapi SSIM tertinggi terjadi pada radius 3. Untuk sepuluh foto dengan mask 40%, kenaikan radius dari 3 ke 7 hanya menambah sekitar 0,20 dB dan memerlukan waktu sekitar 4,6 kali lipat. Radius 3 masuk akal sebagai titik pembanding di eksperimen ini.

Ada **120 baris** pada [uji radius](results/sementara/ablation.csv) karena 30 kasus dikalikan empat radius. Tiga puluh hasil radius 3 dipakai kembali dari eksperimen utama.

## 4. Menit 4–6 · Jelaskan skor, waktu dan survei

Pilih **Semua foto → 25% → Area mask** di galeri. Cocokkan tabel paling atas dengan slide 7. Setiap angka di sini adalah rata-rata 10 foto pada CPU.

| Metode | PSNR ↑ | SSIM ↑ | LPIPS ↓ | Waktu per foto |
|---|---:|---:|---:|---:|
| Telea | 15,68 dB | 0,313 | 0,611 | 0,137 dtk |
| Navier–Stokes | 15,73 dB | 0,304 | 0,635 | 0,130 dtk |
| LaMa | 17,24 dB | 0,340 | 0,271 | 10,660 dtk |

- **PSNR** merangkum besar kesalahan nilai piksel terhadap acuan. Untuk citra 8 bit, rumusnya `10 log₁₀(255² / MSE)`. Jika rata-rata kuadrat selisih piksel turun, PSNR naik.
- **SSIM** membandingkan kecerahan, kontras, dan struktur lokal. Pergeseran letak motif bisa menurunkan nilai walaupun motifnya masih terlihat alami.
- **LPIPS** mengukur jarak fitur visual dari jaringan pralatih. Kode ini menggunakan SqueezeNet untuk menghitung jarak itu. Nilai lebih kecil berarti fitur hasil lebih dekat ke fitur acuan. Penilaian manusia tetap diukur lewat survei.
- **Waktu** pada tabel berasal dari pemulihan setelah pemanasan. Membaca file, memuat model, menyimpan PNG dan menghitung metrik berada di luar pengukuran. Demo satu gambar dapat lebih lambat karena model baru dimuat dan belum dipanaskan.

**Coba ganti Metrik dari Area mask ke Foto penuh.** PSNR LaMa berubah dari 17,24 menjadi 23,25 dB. Sekitar 75% piksel foto sudah sama persis dengan acuan. Saat galat dirata-ratakan ke seluruh foto, MSE menjadi sekitar seperempatnya sehingga PSNR naik sekitar 6 dB. Gambar yang dibandingkan tetap sama. Kembalikan ke **Area mask** sebelum membaca skor berikutnya.

### Pertanyaan yang menarik untuk slide 8

Tunjuk [foto 07, kain bermotif, mask 25%](results/sementara/gambar/07/mask_25/grid.png). Pada [soal ke-3](data/rekap_survei.csv), seluruh 12 respons memilih LaMa. Namun SSIM Telea 0,241 dan LaMa 0,163. Mengapa?

> Responden memilih hasil yang paling alami dari tiga gambar tanpa label metode. SSIM membandingkan struktur lokal dengan foto asli. Pola baru bisa terlihat masuk akal walau letaknya berbeda. Pada contoh ini, LPIPS LaMa 0,280 juga lebih rendah daripada Telea 0,708. Ketiga ukuran itu menjawab pertanyaan yang berbeda.

Survei ringkas memakai enam foto, dua kasus untuk tiap ukuran mask. Posisi A/B/C diacak per kasus dan setiap metode menempati tiap posisi dua kali. **12 respons lengkap × 6 soal = 72 pilihan.** LaMa mendapat 68 pilihan (94,4%), Telea 2 dan Navier–Stokes 2. Sebut angka 94,4% sebagai proporsi pilihan pada enam kasus. Satu respons menyumbang enam pilihan. Rekap anonim tidak memastikan jumlah orang unik. Ada undian sukarela dan kode undian dikeluarkan dari rekap.

## 5. Menit 6–8 · Hipotesis, kegagalan dan kesimpulan

Untuk slide 4 dan 10, pilih **Foto baru**. Delapan foto 01–08 digunakan untuk [evaluasi hipotesis](EVALUASI_HIPOTESIS.md). Hasil foto 09–10 sudah dilihat pada uji awal sebelum prediksi dicatat di commit `3e81c0a`. Keduanya tetap muncul dalam statistik 10 foto di slide 7 dan 14.

| Hipotesis | Jawaban singkat jika ditanya |
|---|---|
| 1. NS lebih baik pada keramik dan teralis dengan mask 10% | Tidak didukung. Rata-rata SSIM Telea 0,219 melampaui NS 0,195. Dua contoh belum cukup untuk menggeneralisasi semua objek bergaris. |
| 2. LaMa memiliki LPIPS terendah pada mask 40% | Didukung. Rata-rata LaMa 0,292 pada delapan foto. Untuk kelompok semua 10 foto, nilainya 0,310. |
| 3. LaMa unggul pada tiga foto berpola dengan mask 25% | Didukung secara rata-rata. SSIM LaMa 0,311. Foto 07 merupakan pengecualian. |
| 4. Rata-rata PSNR menurun dari mask 10% ke 40% | Didukung untuk semua metode. Penurunan sekitar 0,18–0,91 dB. Pada beberapa foto, PSNR justru naik. Ukuran mask juga mengubah bagian yang diukur. |
| 5. Metode klasik lebih cepat pada CPU | Didukung. Di setiap ukuran mask, median keduanya di bawah 0,19 detik. Median LaMa sekitar 10 detik. |

**Tunjukkan dua kegagalan berikut setelah anyaman.** Kembalikan kelompok ke **Semua foto** supaya foto 09 muncul.

1. [Foto 06, teralis, mask 25%](results/sementara/gambar/06/mask_25/grid.png). Ikuti batang dari tepi mask. Di hasil Navier–Stokes, batang terputus. Beberapa percabangan mungkin membuat arah sambungan sulit diperkirakan. Bandingkan SSIM NS 0,172 dengan LaMa 0,274. Periksa juga bentuk simpul pada acuan.
2. [Foto 09, rel dan peron, mask 40%](results/sementara/gambar/09/mask_40/grid.png). Ikuti rel dan batas peron sampai ke area yang diisi LaMa. Sebagian garis kabur dan sejumlah tiang hilang. Bandingkan dengan [mask 10%](results/sementara/gambar/09/mask_10/grid.png). SSIM LaMa berubah dari 0,232 pada 10% menjadi 0,173 pada 40%. Salah satu dugaan adalah semakin sedikit petunjuk perspektif yang tersisa. Metode dengan panduan garis dapat diuji berikutnya.

**Slide 13.** Jelaskan kontribusi AI sesuai [catatan proyek](AI_DECLARATION.md). Untuk contoh debugging, buka [fungsi output_path](demo.py). Versi awal dapat menimpa hasil ketika nama foto sama dan mask berbeda. Versi sekarang memasukkan sidik data gambar dan mask ke nama folder. Tunjukkan [tes dua mask](tests/test_pipeline.py). Sebut contoh perubahan pribadi sebagai pengalamanmu hanya jika sudah kamu kerjakan dan bisa kamu tunjukkan.

**Contoh penutup untuk slide 14**

> Pada mask 25%, LaMa paling dekat dengan acuan menurut ketiga metrik rata-rata. Di CPU, biayanya sekitar 10,66 detik per foto, sedangkan metode klasik sekitar 0,13–0,14 detik. Untuk pratinjau cepat saya akan mencoba metode klasik. Untuk pola luas seperti anyaman saya akan mencoba LaMa, lalu memeriksa garis dan detail terhadap acuan bila tersedia. Contoh rel menunjukkan batas kemampuan model.

## Jika asdos meminta posisi mask digeser

Latihan tambahan ini memakai [foto teralis](results/sementara/gambar/06/acuan.png), mask 10% dan Navier–Stokes radius 3. Lokasi pertama mengikuti `data/posisi.csv`. Lokasi kedua berpusat di simpul teralis kiri atas. Berkas latihan tersimpan di `demo_output/posisi` sehingga data eksperimen dan slide tetap sama.

```powershell
@'
from src.images import read_rgb, save, square_mask
from pathlib import Path
foto = read_rgb("results/sementara/gambar/06/acuan.png")
for nama, pusat in [("awal", (0.52, 0.51)), ("simpul", (0.32, 0.32))]:
    mask = square_mask(foto.shape, 10, pusat)
    save(Path("demo_output/posisi") / (nama + ".png"), mask)
    print(nama, int(mask.sum()), "piksel")
'@ | python -
foreach ($nama in "awal","simpul") {
    python demo.py --image "results/sementara/gambar/06/acuan.png" --mask "demo_output/posisi/$nama.png" --method ns --radius 3 --out "demo_output/posisi/$nama"
}
```

Buka kedua `grid.png` yang dicetak terminal. Masing-masing persegi menutup 19.600 piksel. Koordinat pertama adalah pecahan lebar dari kiri dan koordinat kedua pecahan tinggi dari atas. Tunjuk bagaimana warna dari sekitar lubang berubah saat pusatnya digeser. Periksa apakah batang dan simpul terhubung kembali. Kedua lokasi memuat objek dan latar berbeda sehingga perbandingan ini hanya menunjukkan pengaruh konteks pada contoh tersebut.

## Jika asdos memberikan gambar baru

Ganti dua lokasi berkas sesuai masukan asdos. Gunakan tanda kutip jika nama folder mengandung spasi.

```powershell
$foto = "C:\Demo\foto.jpg"
$mask = "C:\Demo\mask.png"
python demo.py --image "$foto" --mask "$mask" --method all --radius 3 --device cpu
```

| Situasi | Langkah langsung |
|---|---|
| Mask hitam menandai bagian yang harus diisi | Tambahkan `--invert` dan periksa `mask.png` yang disimpan demo. |
| Mask berbentuk bebas | Gunakan perintah yang sama. Demo menerima mask bebas. Pengukuran area di eksperimen memakai persegi penuh. |
| Dimensi tidak sama | Periksa lebar, tinggi, dan rotasi EXIF. Gunakan pasangan yang sejajar. `--max-side` bekerja setelah pemeriksaan dimensi. |
| Mask seluruhnya putih atau hitam | Periksa apakah ada wilayah hilang dan wilayah yang masih terlihat. Gunakan mask biner yang benar. |
| CPU lambat | Ganti `--method all` dengan `--method telea` untuk melihat hasil cepat. Jika perlu, tambahkan `--max-side 320`. Sebutkan perubahan resolusi saat menyajikan hasil. |
| Diminta menampilkan NS saja | Pakai `--method ns --radius 3`. Untuk LaMa saja gunakan `--method lama`. |
| Ditanya mengapa skor tidak keluar | Foto eksternal mungkin belum punya acuan utuh. `demo.py` menyimpan gambar dan mencetak durasi. Metrik di slide berasal dari eksperimen dengan acuan. |

### Bukti teknis bila diminta

```powershell
python -m unittest discover -s tests -q
python verifikasi.py --sementara
```

Tes unit memeriksa perilaku program dengan data uji terpisah. Perintah kedua membutuhkan foto sumber dan materi survei lokal pada laptop eksperimen. Pemeriksaan ini mencocokkan sumber, mask, piksel luar, PSNR, kelengkapan kombinasi dan panel. SSIM serta LPIPS diperiksa kewajaran nilainya. Verifikasi tidak mengulang inferensi. Angka **30 soal** yang dicetak mengacu pada kumpulan panel awal. Hanya enam panel digunakan di Google Form ringkas.

Hasil masih berstatus sementara. Bukti NRP untuk foto 01–10 dan pernyataan izin foto belum lengkap. Hindari menjalankan ulang seluruh eksperimen saat maju karena prosesnya lama dan bisa memperbarui hasil yang dipakai di slide.
