# Deklarasi penggunaan AI · NRP 5054241008

## Alat dan tujuan

OpenAI Codex (GPT-6) membantu menyiapkan eksperimen inpainting, menjalankan pengujian, menyusun survei, dan membuat draf presentasi.

## Prompt utama

> oke bantu siapin struktur repo sama codingannya dulu sesuai ketentuan tugas dan nrp aku, nanti fotonya aku masukin sendiri. untuk codingan gimana? apakah hasilnya bakal jelek?

> gabungin sama 4 foto sebelumnya terus pilih 10 foto yang paling cocok buat tugasnya

> oke lanjudkan yang bisa kamu kerjain dulu, siapin ppt sesuai ketentuan dosen sambil nunggu responden, foto bukti nrp nanti aku masukin sendiri

## Kontribusi Codex

| Bagian | Pekerjaan dan lokasi |
|---|---|
| Repositori | Codex menyiapkan konfigurasi Git, dependensi, README, dan kerangka dokumen. |
| Kode | Codex membantu menyusun dan menguji kode serta melacak dan memperbaiki bug. Bantuan ini mencakup kode Python di akar repositori, `src/`, dan `tests/`. Lihat commit `00d0eaa`, `b9c1a84`, `fa5b5dc`, dan `e96e8ed`. |
| Foto dan eksperimen | Codex menguji empat kandidat, memilih 10 dari 12 foto, mengatur posisi mask di `data/posisi.csv` baris 2–11, lalu menjalankan ketiga metode, evaluasi metrik dan uji ablasi. Hasil ada di `results/sementara/`. |
| Survei | Codex membuat galeri, Google Form, pengacakan pilihan dan rekap suara melalui `src/survey.py`, `buat_form.py`, `survei_form.gs`, `ringkas_form.gs` dan `impor_form.py`. Codex juga menyiapkan undian sukarela di luar repositori. Rekap tidak mencakup kode undian atau data uji sintetis. |
| Presentasi | Codex menyusun tabel, grafik, dan draf 14 slide, lalu mengekspornya ke PDF. Slide 11–12 memuat contoh pembahasan tiga kasus. [Rekap survei](data/rekap_survei.csv) mencakup 12 respons lengkap untuk 6 foto (72 pilihan). |

## Keputusan dan perubahan pribadi

Saya meminta agar survei lebih cepat diisi. Codex mempersingkat formulir dari 30 menjadi 6 soal, masing-masing 2 soal untuk mask 10%, 25%, dan 40%.

**Contoh perubahan pribadi pada slide 13**

Misalnya, mengganti foto polos dengan foto berpola, menggeser mask ke simpul teralis, lalu membandingkan empat radius Telea. Radius yang digunakan dalam uji ablasi adalah 1, 3, 5, dan 7 piksel.

## Contoh kesalahan dan perbaikan

Pada versi awal `demo.py` (`b9c1a84`), hasil kedua menimpa hasil pertama karena nama folder tidak membedakan mask. Codex mendeteksinya dengan menjalankan Telea pada satu foto sintetis dengan mask 10% dan 40%. Hanya satu `grid.png` yang tersimpan.

Codex menambahkan sidik data foto dan mask ke nama folder melalui `output_path()` di `demo.py` baris 12–18. Saat Codex menjalankan ulang tes di `tests/test_pipeline.py` baris 72–83, kedua hasil tersimpan terpisah.
