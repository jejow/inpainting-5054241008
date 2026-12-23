# Cara menjelaskan Inpaint Lab ke asdos

**Kalau kamu cuma ingat satu kalimat, ingat ini.** Saya tutup sebagian foto, minta tiga metode mengisinya, lalu bandingkan hasilnya dengan foto asli. Saya juga cek apakah bagian di luar lubang tetap sama.

Buka `Buka_InpaintLab.bat` dengan klik dua kali. Biarkan terminalnya terbuka. Siapkan [Studio](http://127.0.0.1:5054/) dan [kode di GitHub](https://github.com/jejow/inpainting-5054241008/tree/f683f6a685772b791881fa077f35ba6ea71cc408) di dua tab. Tautan kode di bawah langsung menuju baris yang perlu kamu tunjuk. Jika internet putus, buka file yang sama di VS Code, tekan **Ctrl+G** dan ketik nomor baris.

**Kalau waktunya tiga menit**, lakukan langkah 1, 3, dan 4. Akhiri dengan contoh rel di langkah 7. Kalau dapat sekitar delapan menit, ikuti semua langkah. Kalimat dalam kutipan bisa kamu ucapkan dengan bahasamu sendiri.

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
