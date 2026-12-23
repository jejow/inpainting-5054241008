# Cara menjelaskan Inpaint Lab ke asdos

**Kalau kamu cuma ingat satu kalimat, ingat ini.** Saya tutup sebagian foto, minta tiga metode mengisinya, lalu bandingkan hasilnya dengan foto asli. Saya juga cek apakah bagian di luar lubang tetap sama.

Buka `Buka_InpaintLab.bat` dengan klik dua kali. Biarkan terminalnya terbuka. Siapkan [Studio](http://127.0.0.1:5054/) dan [kode di GitHub](https://github.com/jejow/inpainting-5054241008/tree/f683f6a685772b791881fa077f35ba6ea71cc408) di dua tab. Tautan kode di bawah langsung menuju baris yang perlu kamu tunjuk. Jika internet putus, buka file yang sama di VS Code, tekan **Ctrl+G** dan ketik nomor baris.

**Kalau waktunya tiga menit**, lakukan langkah 1, 3, dan 4. Akhiri dengan contoh rel di langkah 7. Kalau dapat sekitar delapan menit, ikuti semua langkah. Kalimat dalam kutipan bisa kamu ucapkan dengan bahasamu sendiri.

### Cara memakai naskah ini

Bagian 1–7 adalah urutan demo delapan menit. Bagian 8–10 membantumu menjawab pertanyaan tentang kode. Bagian 11–20 menjelaskan istilah yang muncul saat demo. Kamu bisa membuka penjelasannya saat perlu, lalu kembali ke langkah semula.

**Cari istilah** · [SSIM](#11-ssim) · [PSNR dan dB](#12-psnr-dan-db) · [LPIPS](#13-lpips) · [Perbandingan tiga metrik](#14-perbedaan-psnr-ssim-dan-lpips) · [MSE](#15-mse)

**Bahan belajar** · [Metode](#16-istilah-metode) · [Gambar dan mask](#17-istilah-gambar-mask-dan-radius) · [Eksperimen](#18-istilah-eksperimen) · [Istilah kode](#19-istilah-teknis-di-dalam-kode) · [Ringkasan](#20-ringkasan-sebelum-demo)

## 1. Mulai dari gambar yang hilang

**0–1 menit · Slide 1–3**

**Klik** Panduan → Coba anyaman dengan mask 40% → Lihat masukan. Tunjukkan kotak hitam dan tulisan **Hasil tersimpan**. Pilih **Semua metode**, pastikan radius 3, lalu klik **Jalankan inpainting**. Lakukan ini di awal supaya LaMa bisa berjalan sambil kamu menjelaskan kode.

> Kak, ini foto anyaman. Saya sengaja menghapus bagian tengahnya. Tugas program adalah memperkirakan isi bagian yang hilang dari bagian yang masih terlihat. Karena foto utuhnya masih ada, nanti kita bisa mengecek seberapa dekat hasilnya dengan foto asli.

![Foto 02 dengan masukan hitam, hasil Telea, LaMa, Navier–Stokes, dan acuan](results/sementara/gambar/02/mask_40/grid.png)

**Bedakan tiga hal ini saat menunjuk gambar.**

- **Acuan** adalah salinan foto utuh pada ukuran kerja. Ini yang dipakai untuk memeriksa jawaban.
- **Mask** adalah penanda lokasi. Kotak biru di web membantu kita mengatur posisi. Pada file mask, putih berarti perlu diisi dan hitam berarti dipertahankan.
- **Masukan** adalah foto yang piksel di dalam mask sudah diubah menjadi hitam. Objek hitam asli di luar mask tetap aman karena program mengikuti lokasi yang ditandai.

**Angka pembuka.** Ada 10 foto. Setiap foto ditutup pada tiga ukuran, jadi ada 30 kasus. Setiap kasus dikerjakan tiga metode, sehingga tersedia 90 hasil utama. Uji radius dan survei dihitung terpisah.

### Kalau asdos bertanya apa tujuan proyek ini

> Jadi, Kak, proyek saya membahas image inpainting, yaitu mengisi kembali bagian gambar yang hilang atau rusak menggunakan informasi dari bagian gambar yang masih tersedia. Saya menggunakan 10 foto dan sengaja menghilangkan 10%, 25%, atau 40% luas setiap foto. Lalu saya membandingkan tiga metode untuk melihat hasil mana yang paling mendekati gambar asli.

| Komponen | Jumlah |
|---|---:|
| Foto | 10 |
| Variasi luas mask | 3 |
| Metode | 3 |
| Kasus foto dan mask | 30 |
| Hasil restorasi utama | 90 |
| Baris pengujian variasi radius | 120 |

```text
Foto asli
    ↓
Membuat mask
    ↓
Menghitamkan bagian yang dipilih
    ↓
Menjalankan metode inpainting
    ├── Telea
    ├── Navier–Stokes
    └── LaMa
    ↓
Menghasilkan gambar restorasi
    ↓
Membandingkan dengan foto asli
    ↓
Melaporkan PSNR, SSIM, LPIPS dan waktu pemulihan
```

Lihat [arti piksel, mask, input, output dan ground truth](#17-istilah-gambar-mask-dan-radius).

## 2. Ikuti satu klik dari web ke Python

**Menit 1–2 · Tunjukkan dua tab kode**

**Buka [web/studio.js baris 374–406](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/web/studio.js#L374-L406).** Cari `run()`. Tunjuk baris 377–379 lalu 406. Variabel `pct` berisi persentase luas. Nilai `x` dan `y` adalah posisi sudut kiri atas kotak dalam piksel. `radius` dan `method` mengikuti pilihan pengguna.

> Saat saya klik Jalankan, browser mengirim pilihan tadi ke program Python di laptop. Kalau saya memilih foto contoh, browser cukup mengirim nomor fotonya. Kalau memakai foto dari asdos, browser mengirim berkas itu.

**Lanjut ke [web_demo.py baris 214–230](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/web_demo.py#L214-L230).** `process()` menerima permintaan di `/api/proses`, membaca foto dan mask, memeriksa pengaturan, lalu memanggil `compute()`.

```python
methods = ("telea", "ns", "lama") if choice == "all" else (choice,)
```

> Kalau dipilih semua, Python menjalankan Telea, Navier–Stokes, lalu LaMa. Hasil dikirim begitu setiap metode selesai. Itu sebabnya kita sudah bisa melihat Telea sambil menunggu LaMa.

**Kalau ditanya kenapa hasil sudah ada sebelum tombol diklik**, tunjukkan [refresh() di baris 74–85](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/web/studio.js#L74-L85). Pada foto contoh, hasil lama bisa dibuka ketika ukuran dan posisi mask sesuai eksperimen serta radiusnya 3. Geser kotak sedikit untuk melihat hasil lama menghilang. Setelah menekan **Jalankan inpainting**, lihat status **Hasil demo**. Saat membandingkan hasil awal, lakukan percobaan geser ini setelah proses pertama selesai.

Lihat [arti Flask, API, HTML, CSS, JavaScript, dan CPU](#19-istilah-teknis-di-dalam-kode).

## 3. Buktikan gambar aslinya tidak bocor

**Menit 2–3 · Bagian kode paling penting**

**Buka [src/images.py baris 51–62](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/images.py#L51-L62).** Tunjukkan dua baris ini dari fungsi `square_mask()`.

```python
side = round(math.sqrt(h * w * percent / 100))
mask[top:top + side, left:left + side] = True
```

> Persentase mask mengacu pada luas foto. Gambar ini lebarnya 384 dan tingginya 512 piksel. Untuk menutup 40 persen, luasnya dikali 0,4. Karena bentuknya persegi, saya ambil akar kuadrat untuk mendapat panjang sisi. Hasilnya sekitar 280 piksel.

Perhitungan setelah pembulatan adalah `280 × 280 ÷ (384 × 512) × 100 = 39,88%`. Variabel `top` dan `left` menentukan posisi. `True` berarti piksel itu masuk daerah yang akan diisi. Contoh sederhana untuk menjelaskan rumusnya adalah foto 100 × 100 dengan mask 25%. Persegi yang menutup seperempat foto memiliki sisi 50 piksel.

**Buka [hide() di baris 70–74](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/images.py#L70-L74).**

```python
damaged = image.copy()
damaged[mask] = 0
```

> Baris pertama membuat salinan agar foto utuh tetap tersedia. Baris kedua mengosongkan warna merah, hijau, dan biru di dalam mask. Itulah kotak hitam yang kita lihat tadi.

**Tunjukkan buktinya di [web_demo.py baris 184–205](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/web_demo.py#L184-L205).** Pada baris 192, `restore()` menerima `damaged` beserta mask. Pada baris 203, `compare()` menerima `image` yang masih utuh untuk memeriksa hasil. Perhatikan dua nama variabel itu saat menjawab.

**Terakhir buka [src/methods.py baris 63–73](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/methods.py#L63-L73).**

```python
result[~mask] = damaged[~mask]
```

> Tanda gelombang ini membalik pilihan. Kalau mask menandai bagian dalam, tanda ini memilih bagian luar. Semua piksel di luar kotak disalin kembali dari masukan. Dengan begitu, hasil tiap metode hanya boleh berbeda di dalam kotak.

Kalau diminta bukti tambahan, tunjukkan [pemeriksaan piksel di verifikasi.py baris 60–63](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/verifikasi.py#L60-L63). Program membandingkan semua piksel luar dengan acuan dan melaporkan kesalahan jika satu saja berbeda.

### Baca rumusnya satu per satu

| Bagian kode | Artinya |
|---|---|
| `h` | Tinggi gambar. |
| `w` | Lebar gambar. |
| `percent` | Persentase luas yang ingin dihilangkan. |
| `math.sqrt` | Mengambil akar kuadrat untuk mencari panjang sisi persegi. |
| `round` | Membulatkan hasil ke jumlah piksel. |

Untuk foto 100 × 100 piksel, luasnya 10.000 piksel. Sebanyak 25% dari 10.000 adalah 2.500 piksel. Akar kuadrat dari 2.500 adalah 50, sehingga ukuran mask menjadi 50 × 50 piksel.

Lihat [beda luas mask, posisi, dan radius](#17-istilah-gambar-mask-dan-radius).

## 4. Bandingkan ketiga metode

**Menit 3–4 · Slide 5, 6, dan 11**

Di Studio, klik tab **Telea**, **Navier–Stokes**, lalu **LaMa**. Tunjuk bagian tengah anyaman yang sama setiap kali. Tab di atas gambar memilih hasil yang dilihat. Menu **Metode** di panel pengaturan menentukan apa yang dihitung saat tombol dijalankan.

**Telea dan Navier–Stokes.** Buka [classical() di src/methods.py baris 28–34](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/methods.py#L28-L34).

```python
restored = cv2.inpaint(bgr, mask_u8, radius, flags[method])
```

Baca isi kurungnya dari kiri ke kanan. `bgr` adalah gambar rusak dengan urutan warna yang dipakai OpenCV. `mask_u8` adalah peta hitam-putih bernilai 0 atau 255. `radius` mengatur jangkauan piksel tetangga. `flags[method]` memilih algoritma OpenCV yang dipakai. Kode proyek memanggil implementasi kedua algoritma yang sudah tersedia di OpenCV.

> Telea mengisi lubang dari tepi ke tengah memakai warna di sekitarnya. Pada anyaman ini, warna dari empat sisi bertemu membentuk huruf X. Coba lihat lubang kecil di antara serat yang hilang.

> Navier–Stokes mencoba meneruskan arah garis yang tingkat terangnya mirip. Di sini warnanya memanjang ke dalam, tetapi pola silang seratnya belum tersambung.

**LaMa.** Buka [kelas LaMa di src/methods.py baris 37–60](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/methods.py#L37-L60). Baris 43 memuat model yang sudah dilatih. Baris 56 menjalankannya.

```python
result = self.model(x.to(self.device), m.to(self.device))
```

> LaMa memakai model yang sudah dilatih. Di sini x adalah foto rusak dan m adalah mask. Model bisa memakai pola dari bagian gambar yang lebih jauh. Pada contoh ini lubang anyaman muncul lagi. Mari kita cek apakah posisi lubangnya sama dengan foto asli.

Klik **ikon garis pembagi** di kanan atas gambar. Geser pembatas di atas satu simpul anyaman. Di kiri ada acuan dan di kanan ada hasil. Kalau perlu, klik ikon layar penuh. Jika ditanya soal ukuran dan warna, jelaskan bahwa kode membagi nilai warna dengan 255 agar berada di rentang 0–1. Bila perlu, program menambah tepi sampai ukuran gambar kelipatan delapan, lalu memotong hasil ke ukuran awal. `torch.inference_mode()` dipakai untuk menjalankan prediksi dengan bobot yang sudah ada.

### Kalau asdos meminta kamu membaca parameter di kode

```python
flags = {"telea": cv2.INPAINT_TELEA, "ns": cv2.INPAINT_NS}
```

| Parameter | Penjelasan sederhana |
|---|---|
| `bgr` | Gambar yang sudah dirusak dalam urutan warna biru, hijau, merah. |
| `mask_u8` | Penanda hitam-putih bagian yang harus diisi. |
| `radius` | Jangkauan piksel tetangga. |
| `flags[method]` | Algoritma OpenCV yang dipilih. |
| `x` pada LaMa | Gambar yang sudah rusak dalam bentuk angka yang bisa dibaca model. |
| `m` pada LaMa | Mask yang menandai bagian yang hilang. |
| `self.model` | Model LaMa yang sudah dilatih. |
| `self.device` | Perangkat yang menjalankan perhitungan, yaitu CPU untuk demo web. |

Lihat [arti NS, LaMa, OpenCV, pretrained, dan inference](#16-istilah-metode).

## 5. Jelaskan angka sambil menunjuk gambar

**Menit 4–5 · Slide 7–8**

Lihat **Perbandingan metode → Area mask**. Pastikan fotonya masih 02, mask 40%, posisi awal, radius 3. Angka ini milik **satu foto**.

| Metode | PSNR naik lebih baik | SSIM naik lebih baik | LPIPS turun lebih baik |
|---|---:|---:|---:|
| Telea | 14,08 dB | 0,068 | 0,788 |
| Navier–Stokes | 14,07 dB | 0,062 | 0,764 |
| LaMa | 14,40 dB | 0,285 | 0,219 |

> Kalau hanya melihat PSNR, selisih LaMa dan Telea sekitar 0,32 dB. Tapi coba lihat pola anyamannya. Bentuk lubang kecilnya jauh lebih terlihat pada LaMa. Perbedaan struktur itu juga terlihat dari SSIM yang naik dari 0,068 menjadi 0,285.

**Buka [src/metrics.py baris 25–50](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/metrics.py#L25-L50).**

- **PSNR** menjawab seberapa besar kesalahan nilai piksel. Baris 32 menghitung rata-rata kuadrat selisih, disebut MSE. Baris 33 mengubahnya ke dB. Makin kecil kesalahan, makin tinggi PSNR.
- **SSIM** pada baris 34 membandingkan kecerahan, kontras, dan susunan detail di area kecil. Pola yang bergeser bisa membuat nilainya turun.
- **LPIPS** pada baris 36 membandingkan ciri visual yang dibaca jaringan SqueezeNet. Ini ukuran jarak. Jarak yang kecil berarti ciri hasil dan acuan lebih dekat.
- **Waktu** berasal dari [restore() baris 66–73](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/methods.py#L66-L73). Waktu memuat model dan menghitung skor berada di luar durasi pemulihan. Waktu tunggu di layar bisa lebih lama.

**Klik Foto penuh.** Pada anyaman, PSNR LaMa berubah dari **14,40 ke 18,39 dB**. Buka baris 47–49 di `metrics.py`.

> Gambarnya tetap sama. Yang berubah adalah bagian yang dinilai. Sekitar 60 persen gambar berada di luar mask dan sudah sama persis dengan acuan. Ketika bagian itu ikut dinilai, rata-rata galat mengecil. Karena itu saya melihat skor area mask untuk menilai kualitas pengisian lubang.

Kembali ke **Area mask** sebelum lanjut.

### Kalau diminta menjelaskan singkatannya

> PSNR melihat kesalahan nilai piksel. SSIM melihat kemiripan struktur. LPIPS melihat perbedaan ciri visual. Dua yang pertama dicari setinggi mungkin. Untuk LPIPS, semakin kecil jaraknya, semakin dekat hasilnya dengan acuan.

Buka [SSIM](#11-ssim), [PSNR dan dB](#12-psnr-dan-db), [LPIPS](#13-lpips), [contoh rumah dan anyaman](#14-perbedaan-psnr-ssim-dan-lpips), atau [contoh hitungan MSE](#15-mse).

## 6. Ubah radius, lalu geser mask

**Menit 5–6 · Slide 9**

Kembalikan tampilan berdampingan. Pilih **Telea** di menu **Metode**. Pertahankan foto anyaman, posisi awal, dan luas 40%. Ubah radius ke **1**, jalankan, lalu catat hasilnya. Ulangi dengan radius **7**. Unduh tiap PNG jika ingin memperlihatkan keduanya sekaligus. Studio mengganti hasil saat parameter berubah.

> Saya hanya mengubah radius supaya pengaruhnya bisa dilihat. Radius 1 memakai lingkungan yang lebih dekat. Radius 7 menjangkau lebih jauh. Luas lubangnya tetap 40 persen.

| Radius | PSNR anyaman | SSIM anyaman | Yang bisa kamu simpulkan |
|---|---:|---:|---|
| 1 px | 12,50 dB | 0,051 | Nilai awal untuk perbandingan. |
| 3 px | 14,08 dB | 0,068 | Struktur paling dekat di antara tiga pilihan ini. |
| 7 px | 14,43 dB | 0,064 | PSNR tertinggi, tetapi SSIM sedikit di bawah radius 3. |

**Kalau asdos minta bukti bahwa aplikasi benar-benar menghitung**, setelah percobaan radius selesai, kembalikan tampilan ke kotak biru. Klik **Lihat sumber** lalu **Tampilkan mask** jika masih terlihat kotak hitam. Geser kotaknya ke tepi anyaman, pertahankan radius 7 dan klik Jalankan lagi. Tunjuk perubahan lokasi pada hasil. Jangan pakai skor posisi baru untuk menyimpulkan pengaruh radius tadi.

**Buka tab Eksperimen → Semua foto → 40% → Area mask**. Di tabel **Pengaruh radius Telea**, rata-rata PSNR 10 foto naik dari 15,11 ke 15,31 dB saat radius berubah dari 3 ke 7. Waktu rata-rata naik dari 0,135 ke 0,624 detik. Angka ini berasal dari pengujian tersimpan.

> Untuk tambahan sekitar 0,20 dB, waktu proses di pengujian ini menjadi sekitar 4,6 kali lipat. Itulah alasan praktis memakai radius 3 sebagai pembanding.

Untuk percobaan tambahan, coba [geser mask ke percabangan teralis](#17-istilah-gambar-mask-dan-radius). Lihat juga [arti uji ablasi dan contoh empat radius](#18-istilah-eksperimen).

## 7. Tunjukkan batas kemampuan metode

**Menit 6–8 · Slide 7, 8, 10, 12, dan 14**

**Tunjukkan tiga kelompok angka secara terpisah.**

1. **Semua foto → 25% → Area mask.** Di sini ada rata-rata 10 foto. PSNR LaMa 17,24 dB, Telea 15,68 dB dan Navier–Stokes 15,73 dB. Waktu LaMa sekitar 10,66 detik per foto pada CPU eksperimen. Metode klasik sekitar 0,13–0,14 detik.
2. **Foto baru → 40% → Area mask.** Kelompok ini hanya berisi foto 01–08. Foto 09 dan 10 sudah pernah diuji sebelum prediksi dicatat. Empat dari lima prediksi didukung. Contohnya, LPIPS LaMa 0,292 di kelompok ini. Untuk menjelaskan prediksi yang meleset, buka [evaluasi hipotesis](EVALUASI_HIPOTESIS.md). Khusus keramik dan teralis dengan mask 10%, SSIM Telea 0,219 mengungguli Navier–Stokes 0,195. Tabel delapan foto di web tidak menampilkan rata-rata khusus dua foto tersebut.
3. **Pilihan responden.** Ada 12 respons lengkap untuk 6 soal. LaMa dipilih 68 kali, Telea 2, dan Navier–Stokes 2. Sebut 94,4% sebagai bagian dari 72 pilihan pada enam kasus survei. Angka ini tidak menyatakan akurasi rekonstruksi atau jumlah orang unik. Filter foto tidak mengubah rekap survei.

**Tunjukkan satu kegagalan.** Pilih **Semua foto → 40%**. Klik foto **09 Rel dan peron** di galeri bawah. Pilih tab **LaMa**, lalu geser pembatas. Ikuti garis rel dari kiri bawah dan perhatikan tiang di sekitar peron.

![Masukan, hasil tiga metode dan acuan pada foto rel dengan mask 40%](results/sementara/gambar/09/mask_40/grid.png)

> Di foto anyaman, LaMa berhasil membuat pola yang masuk akal. Pada foto ini, sebagian rel kabur dan beberapa tiang menghilang. Salah satu kemungkinan penyebabnya adalah banyak petunjuk arah rel tertutup mask. Saya bisa mengusulkan pengujian dengan bantuan garis perspektif. Usulan itu belum diuji di proyek ini.

**Contoh penutup**

> Kalau butuh pratinjau cepat di CPU, saya akan mencoba Telea atau Navier–Stokes. Kalau harus mengisi pola besar seperti anyaman, saya akan mencoba LaMa. Contoh rel memperlihatkan kenapa hasil yang tampak alami tetap perlu diperiksa terhadap acuan jika tersedia.

Lihat [contoh mean, median, penilaian subjektif, dan pengukuran objektif](#18-istilah-eksperimen).

## 8. Kalau asdos membuka demo.py

**Buka [demo.py baris 21–55](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/demo.py#L21-L55).** Ini versi terminal. Web dan terminal sama-sama memanggil `hide()` dan `restore()`. Web memproses permintaan melalui `web_demo.py`. Keduanya bisa dijalankan sendiri.

| Baris | Yang kamu tunjuk | Cara menjelaskannya |
|---|---|---|
| 21–34 | `argparse` | Membaca lokasi foto, mask, pilihan metode, radius dan perangkat dari perintah terminal. |
| 35–36 | `read_pair()` dan `hide()` | Memastikan pasangan foto dan mask cocok, lalu menghitamkan bagian yang akan diisi. |
| 37–40 | `output_path()` dan `save()` | Menyiapkan folder, menyimpan masukan dan mask agar percobaan mudah diperiksa. |
| 41–45 | `LaMa(device)` | Memuat model hanya kalau LaMa diminta. |
| 46–53 | `for method in methods` | Mengulang proses untuk metode yang dipilih, menyimpan gambar, dan mencetak durasinya. |
| 54–55 | `compare()` | Menyusun panel gambar dan detail pembesaran. Lokasi `grid.png` dicetak di terminal. |

**Jangan sampai tertukar.** [compare() di src/visuals.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/visuals.py#L30-L41) menyusun gambar untuk dilihat. [Metrics.compare() di src/metrics.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/metrics.py#L39-L50) menghitung skor terhadap acuan. Versi terminal `demo.py` hanya menggunakan pembuat panel.

**Kalau diminta menjalankannya**, buka PowerShell di folder `inpainting-5054241008` lalu salin dua baris ini. Telea dipilih agar cepat.

```powershell
$kasus = "results/sementara/gambar/02/mask_40"
python demo.py --image "$kasus/input.png" --mask "$kasus/mask.png" --method telea --radius 3 --out demo_output/latihan_asdos
```

Buka `grid.png` di lokasi yang dicetak program. Ganti `--method telea` menjadi `--method all` jika diminta menjalankan ketiganya. Gunakan [panduan teknis](PANDUAN_DEMO.md) untuk perintah verifikasi dan contoh menggeser mask lewat terminal.

Lihat [arti perangkat dan format berkas seperti CPU, GPU, CSV, JSON, dan EXIF](#19-istilah-teknis-di-dalam-kode).

## 9. Peta singkat isi GitHub

Mulai dengan [README](README.md). Buka file tambahan saat asdos menanyakan tugasnya. Semua tautan kode mengacu ke versi `f683f6a`.

| Kalau ditanya tentang | File yang dibuka | Yang terjadi |
|---|---|---|
| Tampilan | [web/index.html](web/index.html), [web/studio.css](web/studio.css) | HTML mengatur isi halaman. CSS mengatur tata letak dan warna. |
| Interaksi | [web/studio.js](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/web/studio.js#L197-L229) | Gerakan tetikus diubah menjadi koordinat piksel pada foto. |
| Ukuran dan parameter | [src/config.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/config.py#L7-L14), [data/posisi.csv](data/posisi.csv) | Sisi terpanjang 512 piksel, radius dasar 3, pilihan 1/3/5/7. CSV menyimpan posisi pusat tiap foto sebagai pecahan lebar dan tinggi. |
| Eksperimen lengkap | [run_all.py](run_all.py), [src/experiment.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/experiment.py#L33-L65) | Memeriksa data, membuat mask, menjalankan metode, mengukur skor, dan menyimpan hasil. Proses lengkap memakan waktu dan bisa memperbarui keluaran. |
| Skor per foto | [metrik.csv](results/sementara/metrik.csv), [ablation.csv](results/sementara/ablation.csv) | Cari foto, luas mask, metode dan radius yang sama dengan tampilan. |
| Rata-rata dan waktu | [src/report.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/report.py#L27-L42), [per_kelompok.csv](results/sementara/per_kelompok.csv) | Tabel web memakai rata-rata. Hipotesis waktu memakai median, yaitu nilai tengah setelah durasi diurutkan. |
| Survei | [src/survey.py](src/survey.py), [rekap_survei.csv](data/rekap_survei.csv) | Urutan pilihan A/B/C diacak per kasus. Web menjumlahkan pilihan yang sudah dikelompokkan per metode. |
| Pengujian | [tests/test_web_demo.py](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/tests/test_web_demo.py#L60-L71), [verifikasi.py](verifikasi.py) | Tes memeriksa perilaku aplikasi. Verifikasi lokal mengaudit hasil eksperimen yang sudah disimpan. |

### Kalau waktu belajar terbatas

| Prioritas | File yang dibuka | Fungsi |
|---|---|---|
| Sangat penting | [src/images.py](src/images.py) | Membaca gambar dan membuat mask. |
| Sangat penting | [src/methods.py](src/methods.py) | Menjalankan ketiga algoritma. |
| Sangat penting | [src/metrics.py](src/metrics.py) | Menghitung kualitas hasil. |
| Sangat penting | [web_demo.py](web_demo.py) | Menghubungkan web dengan Python. |
| Penting | [demo.py](demo.py) | Menjalankan demo melalui terminal. |
| Penting | [src/experiment.py](src/experiment.py) | Menjalankan seluruh eksperimen. |
| Pendukung | [src/config.py](src/config.py) | Menyimpan pengaturan eksperimen. |
| Pendukung | [web/studio.js](web/studio.js) | Mengatur interaksi pengguna di web. |

## 10. Latihan tanya jawab

Coba jawab dengan bahasamu sendiri sebelum membaca jawabannya.

### Kalau asdos memberi foto dan mask baru, apa yang kamu lakukan?

Klik **Unggah gambar → Unggah mask**. Pastikan ukuran dan arah gambar sama. Periksa **Lihat masukan**. Jika bagian yang hilang terbalik, centang **Balik hitam dan putih**. Pilih metode dan jalankan. Dengan mask unggahan, aplikasi menampilkan hasil dan durasi saja. Kalau hanya ada foto utuh, buat persegi di Studio dan aktifkan **Foto utuh sebagai acuan** agar skor bisa dihitung. Untuk foto yang sudah rusak, matikan pilihan itu.

### Apa bedanya mengubah luas mask, posisi mask dan radius?

Luas menentukan berapa banyak piksel yang hilang. Posisi menentukan objek mana yang tertutup. Radius menentukan seberapa jauh Telea atau Navier–Stokes mencari informasi di sekitar piksel yang diisi. LaMa tidak memakai radius ini.

### Apa LaMa dilatih menggunakan sepuluh foto ini?

Proyek memuat Big-LaMa yang sudah dilatih sebelumnya. Sepuluh foto dipakai untuk menguji hasil. Saat prediksi, model menerima foto rusak dan mask. Kode tidak memperbarui bobot model.

### Mengapa 90 hasil utama tetapi ada 120 baris uji radius?

Ada 30 pasangan foto dan ukuran mask. Tiga metode menghasilkan 90 hasil utama. Uji radius khusus Telea memakai empat pilihan sehingga ada 120 baris. Tiga puluh hasil radius 3 dipakai kembali dari percobaan utama.

### Kalau hasilnya terlihat bagus, kenapa SSIM bisa rendah?

Pada foto 07 dengan mask 25%, 12 dari 12 pilihan pada soal itu jatuh ke LaMa. SSIM LaMa 0,163, sedangkan Telea 0,241. Responden memilih tampilan yang terasa alami. SSIM memeriksa kecocokan susunan detail dengan gambar acuan. Pola yang tampak wajar bisa berada di posisi berbeda.

### Kenapa waktu di laptop hari ini berbeda dari slide?

Tabel eksperimen merangkum beberapa foto setelah pemanasan. Demo mengukur satu kasus pada kondisi CPU saat itu. Waktu tunggu di layar juga dapat mencakup pemuatan model, pengiriman gambar, dan penghitungan skor. Baca angka yang tampil saat demo.

### Pernah ada kesalahan program yang bisa ditunjukkan?

Pada versi awal demo terminal, dua mask berbeda untuk foto yang sama bisa menulis ke folder yang sama. [output_path()](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/demo.py#L12-L18) sekarang menyertakan penanda dari data foto dan mask. [Tes dua mask](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/tests/test_pipeline.py#L72-L83) memastikan dua panel tetap tersimpan.

### Apa yang perlu disampaikan tentang kontribusi dan batasan?

Jelaskan sesuai [deklarasi proyek](AI_DECLARATION.md) dan [logbook](LOGBOOK.md). Pisahkan bantuan Codex, fungsi dari OpenCV, model LaMa pralatih, dan langkah yang kamu lakukan sendiri. Sebut hasil sebagai uji sementara selama bukti NRP dan pernyataan izin foto belum lengkap.

## 11. SSIM

**Structural Similarity Index Measure** mengukur seberapa mirip struktur gambar hasil perbaikan dengan gambar asli.

Saat asdos bertanya apa yang dimaksud dengan struktur, arahkan perhatian ke tiga hal ini.

- **Brightness atau kecerahan.** Apakah bagian terang dan gelap pada hasil masih mirip dengan foto asli?
- **Contrast atau kontras.** Apakah perbedaan terang dan gelapnya masih terlihat jelas?
- **Structure atau struktur.** Apakah susunan bentuk, garis, dan pola di bagian kecil gambar masih mirip?

### Contoh pada foto anyaman

Pada gambar asli ada pola silang. Hasil Telea terlihat buram dan kehilangan pola silang. Pada hasil LaMa, sebagian pola yang menyerupai anyaman muncul kembali. Itulah salah satu alasan SSIM LaMa bisa lebih tinggi pada foto ini.

| Contoh nilai SSIM | Cara membayangkannya |
|---|---|
| 1,00 | Gambar yang identik menghasilkan nilai ini. |
| 0,80 | Struktur relatif mirip. |
| 0,50 | Sebagian struktur berbeda. |
| 0,20 | Banyak struktur berbeda. |
| 0,00 | Kemiripan struktur yang terukur sangat rendah. |

Angka di tabel hanya membantu membayangkan urutan kemiripan. Tidak ada batas kategori resmi di angka tersebut. SSIM juga bisa bernilai negatif. Bandingkan skor pada foto, ukuran mask, dan wilayah pengukuran yang sama.

**Semakin tinggi SSIM, semakin mirip strukturnya.** Nilai 0,285 adalah indeks kemiripan. Jangan membacanya sebagai akurasi 28,5%.

### Kalau asdos bertanya tentang SSIM

> SSIM digunakan untuk mengukur seberapa mirip struktur, pola, kecerahan, dan kontras gambar hasil restorasi dengan gambar aslinya. Di foto anyaman ini, saya melihat apakah susunan seratnya masih mirip.

## 12. PSNR dan dB

**PSNR** adalah **Peak Signal-to-Noise Ratio**. Dalam proyek ini, PSNR membantu kita melihat seberapa kecil kesalahan nilai piksel antara gambar hasil perbaikan dan gambar asli.

Piksel adalah titik kecil yang menyusun gambar. Setiap piksel pada foto berwarna memiliki nilai merah, hijau, dan biru. Sebagai latihan, kita ambil satu nilai warna di satu lokasi.

| Gambar | Nilai piksel | Selisih dari asli |
|---|---:|---:|
| Asli | 200 | 0 |
| Telea | 150 | 50 |
| LaMa | 195 | 5 |

Pada contoh ini, nilai LaMa lebih dekat ke nilai asli. Program melakukan perbandingan seperti itu di seluruh piksel dan saluran warna dalam area yang dievaluasi. Program kemudian menghitung [MSE](#15-mse) dan mengubah hasil perhitungan itu ke skala desibel.

### Apa itu dB?

**dB** adalah singkatan dari **decibel** atau **desibel**. Di proyek ini, dB merupakan satuan PSNR. Ketika asdos menunjuk angka 14,40 dB, bacalah “empat belas koma empat puluh desibel”.

Untuk gambar dengan nilai warna dari 0 sampai 255, proyek menggunakan rumus `PSNR = 10 × log₁₀(255² / MSE)`. Kalau semua piksel persis sama, MSE bernilai nol dan kode menampilkan PSNR tak terhingga.

**Semakin tinggi PSNR, semakin kecil rata-rata kuadrat kesalahan piksel.**

### Kalau asdos bertanya tentang PSNR

> PSNR digunakan untuk mengetahui seberapa kecil perbedaan nilai piksel antara gambar hasil restorasi dan gambar asli. Contohnya, kalau nilai aslinya 200, hasil 195 lebih dekat dibandingkan 150.

## 13. LPIPS

**LPIPS** adalah **Learned Perceptual Image Patch Similarity**. Istilah yang terdengar seperti “LIPS” di sini ditulis **LPIPS**.

LPIPS mengukur seberapa berbeda kedua gambar berdasarkan ciri visual yang dibaca oleh jaringan saraf. Ciri visual itu bisa berupa tekstur, bentuk, dan pola.

### Bayangkan dua foto rumput

- Foto pertama memiliki rumput dengan susunan tertentu.
- Foto kedua memiliki rumput dengan susunan sedikit berbeda.
- Ketika dilihat, keduanya masih tampak seperti rumput yang alami.

Kalau letak helai rumput bergeser, nilai piksel pada posisi yang sama bisa berubah banyak. Jaringan saraf masih mungkin menemukan ciri tekstur yang mirip. LPIPS menghitung jarak antara ciri-ciri tersebut.

Dalam proyek ini, jaringan untuk menghitung LPIPS adalah **SqueezeNet**. LaMa bertugas mengisi gambar, sedangkan SqueezeNet membantu menilai seberapa dekat ciri visual hasil dan acuan.

| Contoh nilai LPIPS | Makna saat membandingkan dengan acuan yang sama |
|---|---|
| 0,00 | Jarak fitur visual yang terukur nol. |
| 0,10 | Perbedaan relatif kecil. |
| 0,50 | Perbedaan lebih besar. |
| 0,80 | Perbedaan semakin besar. |

Angka ini menggambarkan urutan jarak. LPIPS tidak memiliki batas maksimum baku sebesar 1. Meskipun namanya memuat kata *similarity*, kode yang dipakai di sini menghasilkan nilai jarak.

**Semakin rendah LPIPS, semakin dekat ciri visualnya.** Untuk mengetahui pilihan manusia, lihat hasil survei.

### Kalau asdos bertanya tentang LPIPS

> LPIPS digunakan untuk mengukur perbedaan visual antara dua gambar menggunakan jaringan saraf yang sudah dilatih. Semakin kecil nilainya, semakin dekat ciri visual kedua gambar.

## 14. Perbedaan PSNR, SSIM dan LPIPS

Bayangkan kamu sedang menggambar ulang sebuah rumah. Lalu kamu membandingkan gambar buatanmu dengan contoh aslinya.

| Metrik | Pertanyaan yang dijawab |
|---|---|
| **PSNR** | Apakah nilai warna setiap titiknya sama dengan gambar asli? |
| **SSIM** | Apakah bentuk rumah, jendela, pintu dan susunan garisnya mirip? |
| **LPIPS** | Apakah kedua gambar memiliki ciri visual yang mirip? |

### Contoh hasil proyek pada foto 02 dengan mask 40%

![Anyaman 40% dengan masukan, Telea, LaMa, Navier–Stokes, dan acuan](results/sementara/gambar/02/mask_40/grid.png)

| Metode | PSNR ↑ | SSIM ↑ | LPIPS ↓ |
|---|---:|---:|---:|
| Telea | 14,08 dB | 0,068 | 0,788 |
| Navier–Stokes | 14,07 dB | 0,062 | 0,764 |
| **LaMa** | **14,40 dB** | **0,285** | **0,219** |

Cara membaca hasil di **Area mask** pada foto ini sebagai berikut.

- **PSNR LaMa paling tinggi.** Rata-rata kuadrat kesalahan pikselnya paling kecil di antara ketiga metode.
- **SSIM LaMa paling tinggi.** Struktur yang diukur paling mirip dengan acuan.
- **LPIPS LaMa paling rendah.** Ciri visualnya paling dekat dengan acuan menurut jaringan yang digunakan.

**Ingat, SSIM 0,285 merupakan nilai indeks kemiripan.** Angka itu tidak berarti akurasinya 28,5%. Perhatikan juga bahwa hasil terbaik di antara tiga metode masih bisa memiliki detail yang keliru.

### Kalau asdos bertanya mengapa memakai tiga metrik

> Satu angka saja belum cukup untuk menjelaskan hasilnya. PSNR menunjukkan kesalahan nilai piksel, SSIM menunjukkan kemiripan struktur, dan LPIPS menunjukkan jarak ciri visual. Pada anyaman, selisih PSNR Telea dan LaMa hanya sekitar 0,32 dB. Kalau kita lihat foto dan SSIM, perbedaan pada pola seratnya jauh lebih mudah dijelaskan.

Coba bandingkan dengan foto 07 pada [latihan tanya jawab](#10-latihan-tanya-jawab). Pilihan manusia dan urutan skor SSIM bisa berbeda karena tugas penilaiannya juga berbeda.

## 15. MSE

**MSE** adalah **Mean Squared Error** atau **rata-rata kuadrat kesalahan**.

Misalnya terdapat tiga piksel. Untuk memudahkan latihan, kita cukup melihat satu nilai warna per piksel.

| Piksel asli | Piksel hasil | Selisih | Selisih dikuadratkan |
|---:|---:|---:|---:|
| 100 | 90 | 10 | 100 |
| 150 | 145 | 5 | 25 |
| 200 | 190 | 10 | 100 |

**MSE = (100 + 25 + 100) ÷ 3 = 75.**

### Kenapa dikuadratkan?

Kalau satu piksel terlalu terang 10 tingkat dan satu lagi terlalu gelap 10 tingkat, selisih +10 dan −10 bisa saling menghilangkan ketika dijumlahkan. Setelah dikuadratkan, keduanya bernilai 100. Kesalahan yang lebih besar juga mendapat bobot lebih besar.

### Hubungannya dengan PSNR

- MSE kecil → PSNR tinggi → kesalahan piksel lebih kecil.
- MSE besar → PSNR rendah → kesalahan piksel lebih besar.

### Tunjukkan kode perhitungannya

Buka [src/metrics.py baris 32–33](https://github.com/jejow/inpainting-5054241008/blob/f683f6a685772b791881fa077f35ba6ea71cc408/src/metrics.py#L32-L33).

```python
mse = np.mean((original.astype(np.float64) - result) ** 2)
```

Baca baris itu dari bagian dalam kurung. `original.astype(np.float64)` mengubah nilai warna ke jenis angka yang bisa menampung hasil pengurangan negatif. `- result` menghitung selisih. `** 2` menguadratkan setiap selisih. `np.mean` menghitung rata-ratanya.

> Di sini saya hitung selisih piksel hasil dengan piksel acuan. Selisihnya saya kuadratkan lalu saya ambil rata-ratanya. Hasilnya disebut MSE dan dipakai untuk menghitung PSNR.

## 16. Istilah metode

| Istilah | Kepanjangan atau arti | Bahasa sederhana |
|---|---|---|
| **Inpainting** | Image Inpainting | Mengisi bagian gambar yang hilang atau rusak. |
| **Telea** | Nama algoritma dari Alexandru Telea | Mengisi lubang menggunakan informasi piksel sekitar, mulai dari tepi. |
| **NS** | Navier–Stokes | Meneruskan arah garis dari tepi menuju area kosong. |
| **LaMa** | Large Mask Inpainting | Model AI yang mampu mengisi area gambar yang besar. |
| **Big-LaMa** | Varian model LaMa | Model LaMa yang digunakan dalam proyek ini. |
| **OpenCV** | Open Source Computer Vision Library | Kumpulan fungsi untuk mengolah gambar dan video. Telea dan NS dijalankan lewat pustaka ini. |
| **AI** | Artificial Intelligence | Kecerdasan buatan. |
| **ML** | Machine Learning | Komputer belajar mengenali pola dari data. |
| **DL** | Deep Learning | Pembelajaran menggunakan jaringan saraf berlapis. |
| **CNN** | Convolutional Neural Network | Jaringan saraf yang dapat mempelajari pola visual seperti garis dan tekstur. |
| **FFC** | Fast Fourier Convolution | Teknik yang membantu LaMa memanfaatkan informasi dari area gambar yang luas. |

### Apa itu pretrained?

Model *pretrained* sudah dilatih menggunakan banyak data. Ibaratnya kamu menggunakan jasa seseorang yang sudah pernah belajar memperbaiki foto. Di proyek ini, pengetahuan yang diperoleh selama latihan tersimpan sebagai kumpulan angka yang disebut **bobot model**.

### Apa itu inference?

*Inference* adalah proses menggunakan model yang sudah dilatih untuk menghasilkan prediksi baru.

- **Training** berarti melatih model dan memperbarui bobotnya.
- **Inference** berarti menggunakan model untuk memprediksi hasil dari masukan baru.

Proyek ini menggunakan **Big-LaMa pretrained** untuk melakukan **inference**. Pada [langkah 4](#4-bandingkan-ketiga-metode), tunjukkan `torch.jit.load` saat menjelaskan pemuatan model dan `self.model(...)` saat menjelaskan prediksi.

> Kak, saya memakai model Big-LaMa yang sudah dilatih sebelumnya. Sepuluh foto di proyek ini digunakan untuk menguji kemampuannya mengisi bagian gambar yang hilang.

## 17. Istilah gambar, mask dan radius

| Istilah | Arti sederhana |
|---|---|
| **Pixel / px** | Piksel, yaitu titik kecil penyusun gambar. |
| **Resolution** | Resolusi atau ukuran gambar berdasarkan jumlah piksel, misalnya 384 × 512. |
| **RGB** | Red, Green, Blue atau merah, hijau, biru. |
| **BGR** | Blue, Green, Red, urutan warna yang digunakan OpenCV dalam proyek ini. |
| **Grayscale** | Gambar dengan tingkatan warna abu-abu. |
| **Mask** | Penanda bagian gambar yang harus diperbaiki. |
| **Binary mask** | Mask dengan dua pilihan, yaitu diisi atau dipertahankan. |
| **Ground Truth (GT)** | Gambar asli yang menjadi acuan untuk memeriksa hasil. |
| **Input** | Masukan, misalnya gambar rusak yang diberikan kepada program. |
| **Output** | Keluaran, misalnya gambar hasil perbaikan. |
| **Radius** | Jangkauan piksel tetangga yang digunakan algoritma klasik. |
| **Texture** | Tekstur atau pola permukaan objek, seperti anyaman, kain atau rumput. |
| **Edge** | Tepi atau batas antara dua bagian gambar. |
| **Blur** | Gambar terlihat kabur. |
| **Artifact** | Keanehan visual yang muncul akibat pengolahan gambar, misalnya pola X pada anyaman. |
| **Resize** | Mengubah ukuran gambar. |
| **Crop** | Mengambil sebagian area gambar, misalnya hanya persegi yang dinilai. |
| **Padding** | Menambahkan piksel di tepi gambar agar ukurannya sesuai kebutuhan model. |

### Apa bedanya mask 10%, 25%, dan 40%?

Bayangkan gambar kamu adalah selembar kertas.

- **Mask 10%** berarti menutup sepersepuluh luas kertas.
- **Mask 25%** berarti menutup seperempat luas kertas.
- **Mask 40%** berarti menutup hampir setengah luas kertas.

Semakin luas area yang ditutup, semakin banyak informasi yang harus diperkirakan algoritma. Lihat [cara menghitung panjang sisi mask](#3-buktikan-gambar-aslinya-tidak-bocor) untuk menjelaskan kenapa rumusnya memakai akar kuadrat.

### Apa bedanya mask dengan radius?

**Luas mask menentukan seberapa besar bagian yang harus diisi.** Posisi mask menentukan bagian foto mana yang ditutup.

**Radius menentukan seberapa jauh algoritma klasik mencari informasi piksel tetangga.** Nilai itu dihitung dalam piksel.

Keduanya merupakan parameter berbeda. Misalnya, ketika mask 40% dipertahankan dan radius Telea dinaikkan dari 1 ke 7, ukuran lubangnya tetap. Yang berubah hanya jangkauan tetangganya.

### Latihan langsung pada foto 06

Pilih foto **06 Teralis**, mask **25%**, metode **Navier–Stokes** dan radius **3**. Klik **Jalankan inpainting**. Setelah hasil awal terlihat, geser kotak biru sampai mengenai percabangan besi. Jalankan lagi tanpa mengubah luas atau radius.

> Saya mengubah posisi mask untuk melihat pengaruh struktur objek terhadap kemampuan restorasi. Ketika mask mengenai percabangan besi, algoritma harus memperkirakan bagaimana garis tersebut seharusnya tersambung.

![Foto 06 dengan mask 25% pada posisi awal eksperimen, tiga hasil dan acuan](results/sementara/gambar/06/mask_25/grid.png)

Gambar di atas memperlihatkan posisi awal eksperimen. Setelah menggeser mask, tunjukkan hasil baru di Studio. Periksa apakah arah batangnya tetap sama dan apakah simpulnya menyambung.

## 18. Istilah eksperimen

| Istilah | Bahasa sederhana |
|---|---|
| **Dataset** | Kumpulan data yang digunakan dalam eksperimen, misalnya 10 foto proyek. |
| **Hipotesis** | Dugaan awal sebelum melakukan pengujian. |
| **Evaluasi** | Memeriksa seberapa baik hasil yang diperoleh. |
| **Metrik** | Ukuran berupa angka untuk menilai hasil. |
| **Ablation study** | Pengujian dengan mengubah atau menghilangkan satu komponen untuk melihat pengaruhnya. |
| **Baseline** | Hasil awal yang dijadikan patokan perbandingan. |
| **Parameter** | Pengaturan yang dapat memengaruhi hasil, misalnya radius. |
| **Runtime** | Lama waktu program melakukan suatu proses. Dalam tabel proyek, waktu yang diukur adalah pemulihan gambar. |
| **Mean** | Nilai rata-rata. |
| **Median** | Nilai tengah setelah data diurutkan. Jika jumlah data genap, gunakan rata-rata dua nilai di tengah. |
| **Kuantitatif** | Penilaian berdasarkan angka, misalnya SSIM 0,285. |
| **Kualitatif** | Penilaian berdasarkan pengamatan, misalnya bentuk dan tekstur anyaman. |
| **Subjektif** | Penilaian berdasarkan pendapat manusia, misalnya memilih gambar yang terasa paling alami. |
| **Objektif** | Penilaian berdasarkan prosedur pengukuran yang ditetapkan, misalnya menghitung selisih piksel dengan rumus yang sama. |

### Apa itu ablation study di proyek kamu?

Di proyek ini, bagian uji ablasi berisi pengujian pengaruh **satu parameter**, yaitu radius Telea. Pengujian ini juga disebut uji sensitivitas parameter. Foto, posisi mask, luas mask dan metode dipertahankan untuk tiap perbandingan.

| Percobaan | Radius Telea |
|---|---:|
| Pertama | 1 piksel |
| Kedua | 3 piksel |
| Ketiga | 5 piksel |
| Keempat | 7 piksel |

Tujuannya untuk mengetahui pengaruh perubahan radius terhadap kualitas dan waktu pemrosesan. Di [langkah 6](#6-ubah-radius-lalu-geser-mask) kamu cukup menunjukkan radius 1, 3, dan 7 jika waktunya pendek. Tabel eksperimen tetap memuat keempat radius.

### Apa bedanya mean dan median?

Misalnya waktu proses lima percobaan adalah sebagai berikut.

```text
1, 2, 3, 4, 20 detik
```

- **Mean** = (1 + 2 + 3 + 4 + 20) ÷ 5 = **6 detik**.
- **Median** = angka paling tengah setelah diurutkan = **3 detik**.

Percobaan 20 detik menarik rata-rata ke atas. Median lebih tahan terhadap pengaruh nilai yang sangat ekstrem. Di proyek ini, tabel utama menggunakan rata-rata, sedangkan pengujian hipotesis waktu menggunakan median.

### Apakah survei itu subjektif atau kuantitatif?

Keduanya bisa berlaku sekaligus. Ketika seseorang memilih gambar yang terlihat paling alami, ia memberikan penilaian subjektif. Setelah pilihan itu dihitung, **68 dari 72 pilihan** menjadi ringkasan kuantitatif. Hasil tersebut menjelaskan pilihan responden pada enam kasus survei.

## 19. Istilah teknis di dalam kode

| Istilah | Kepanjangan atau arti | Fungsi |
|---|---|---|
| **CPU** | Central Processing Unit | Prosesor utama komputer. Inpaint Lab menjalankan pemulihan di CPU laptop. |
| **GPU** | Graphics Processing Unit | Prosesor yang mampu menjalankan banyak perhitungan secara paralel. |
| **CUDA** | Compute Unified Device Architecture | Teknologi NVIDIA untuk menjalankan komputasi menggunakan GPU yang mendukungnya. |
| **NumPy** | Numerical Python | Pustaka untuk mengolah angka, kumpulan nilai dan matriks. Kode menyingkatnya menjadi `np`. |
| **PIL** | Python Imaging Library | Pustaka pengolahan gambar. Proyek menggunakan Pillow melalui nama `PIL`. |
| **PyTorch** | Kerangka kerja untuk pembelajaran mesin | Pustaka untuk menjalankan dan melatih model deep learning. |
| **TorchScript** | Format representasi model PyTorch | Memungkinkan model yang sudah disiapkan dimuat dan dijalankan. |
| **CSV** | Comma-Separated Values | File untuk menyimpan data berbentuk tabel, misalnya skor per foto. |
| **JSON** | JavaScript Object Notation | Format penyimpanan dan pertukaran data, misalnya pengaturan eksperimen. |
| **EXIF** | Exchangeable Image File Format | Informasi tambahan pada foto, seperti tanggal, kamera dan orientasi. |
| **API** | Application Programming Interface | Penghubung komunikasi antarprogram. Contohnya, browser mengirim permintaan ke `/api/proses`. |
| **Flask** | Kerangka kerja Python untuk web | Menerima permintaan dari aplikasi web dan mengirimkan hasilnya. |
| **HTML** | HyperText Markup Language | Menyusun isi halaman web seperti tombol, judul dan tabel. |
| **CSS** | Cascading Style Sheets | Mengatur tampilan halaman web, misalnya warna dan posisi komponen. |
| **JS** | JavaScript | Mengatur interaksi tombol, pergeseran mask dan pembaruan hasil di web. |

### Hubungkan istilah dengan satu klik

```text
Klik Jalankan inpainting di browser
    ↓
studio.js mengirim pengaturan lewat API
    ↓
web_demo.py menerima permintaan lewat Flask
    ↓
src/images.py menyiapkan gambar dan mask
    ↓
src/methods.py mengisi area yang hilang
    ↓
src/metrics.py menghitung skor jika acuan tersedia
    ↓
Hasil dikirim kembali dan ditampilkan di browser
```

> Saya menggunakan Flask untuk menghubungkan tampilan web dengan program Python. Saat pengguna memilih gambar, persentase mask, radius, dan metode, browser mengirim pengaturan tersebut ke Python. Program mengembalikan gambar dan nilai metrik yang tersedia.

Versi terminal `demo.py` dan versi web `web_demo.py` menggunakan fungsi pemulihan yang sama. Kembali ke [alur web](#2-ikuti-satu-klik-dari-web-ke-python) atau [demo terminal](#8-kalau-asdos-membuka-demopy) untuk membuka cuplikan kodenya.

## 20. Ringkasan sebelum demo

Kalau waktu belajarmu terbatas, pakai tabel ini untuk mengulang istilah. Panah ↑ berarti nilai yang lebih tinggi lebih baik untuk ukuran tersebut. Panah ↓ berarti nilai yang lebih rendah lebih baik.

| Istilah | Ingat saja |
|---|---|
| **Inpainting** | Mengisi gambar yang hilang. |
| **Mask** | Penanda bagian yang harus diisi. |
| **Ground Truth** | Foto asli sebagai pembanding. |
| **Radius** | Jangkauan tetangga. |
| **Telea** | Mengisi dari tepi ke tengah. |
| **Navier–Stokes** | Meneruskan arah garis. |
| **LaMa** | Mengisi menggunakan model AI. |
| **PSNR ↑** | Kemiripan nilai piksel. |
| **SSIM ↑** | Kemiripan struktur. |
| **LPIPS ↓** | Jarak antara ciri visual. |
| **MSE ↓** | Besarnya rata-rata kuadrat kesalahan piksel. |
| **Runtime ↓** | Waktu pemrosesan. |
| **Ablation** | Mengubah satu komponen atau parameter untuk melihat pengaruhnya. |
| **Pretrained** | Sudah pernah dilatih. |
| **Inference** | Menggunakan model untuk memprediksi. |

### Lima hal untuk dikuasai sebelum maju

1. Jelaskan cara membuat mask menggunakan akar kuadrat.
2. Tunjukkan perbedaan Telea, Navier–Stokes, dan LaMa pada foto yang sama.
3. Sebutkan isi empat parameter `cv2.inpaint()` dan tunjukkan pengaruh radius.
4. Jelaskan perbedaan PSNR, SSIM, dan LPIPS sambil membaca tabel.
5. Jelaskan mengapa LaMa bisa menghasilkan gambar yang tampak bagus tetapi detailnya salah.

### Satu kalimat untuk menjawab pertanyaan evaluasi

> PSNR melihat kesalahan nilai piksel, SSIM melihat kemiripan struktur, dan LPIPS melihat perbedaan ciri visual. Saya mencari PSNR dan SSIM yang tinggi, LPIPS yang rendah, lalu memeriksa detail gambar dengan mata.

Kembali ke [awal demo](#1-mulai-dari-gambar-yang-hilang) atau [latihan tanya jawab](#10-latihan-tanya-jawab).
