# Deklarasi penggunaan AI · draf untuk dilengkapi

## Bantuan yang digunakan

- Alat dan versi — OpenAI Codex, model berbasis GPT-6. Lengkapi versi aplikasi jika tersedia.
- Tujuan — memahami penugasan NRP, menyiapkan struktur Git, menulis dan menguji kode.
- Prompt utama dari percakapan ini
  > cek tugasnya ngapain aja. aku nrp 5054241008, cek teliti lalu tugasnya ngapain

  > oke bantu siapin struktur repo sama codingannya dulu sesuai ketentuan tugas dan nrp aku, nanti fotonya aku masukin sendiri. untuk codingan gimana? apakah hasilnya bakal jelek?

  > cek di phone link ku udah ada foto beberapa foto, kamu cek dan pakai yang cocok

  > coba tes dulu pake 4 foto itu, aku mau liat hasil inpainting ketiga metodenya gimana

  > gabungin sama 4 foto sebelumnya terus pilih 10 foto yang paling cocok buat tugasnya

- Seleksi foto — Codex meninjau 12 kandidat, menyalin 10 berkas asli tanpa mengubah EXIF, dan menyiapkan koordinat di `data/posisi.csv` baris 2–11. Foto 09 dan 10 berasal dari uji awal K01 dan K03. Mahasiswa perlu memverifikasi bukti NRP, izin dan kelayakan lokasi sebelum pengumpulan.

- Uji awal — Codex membantu memilih empat kandidat dari kamera, menentukan pusat mask, dan menjalankan Telea, LaMa serta Navier–Stokes pada salinan kerja. Skrip lokal `kandidat-phone-link/uji_awal.py` dan galeri `kandidat-phone-link/uji-awal/index.html` dibuat oleh Codex di luar repositori. Pratinjau ini dibuat sebelum hipotesis pribadi ditulis. Keempat kandidat tersebut belum memiliki bukti NRP terverifikasi dan dipisahkan dari eksperimen utama.
- Kontribusi AI — seluruh isi awal berkas Python di akar repo, `src/` dan `tests/`,
  requirements.txt, konfigurasi Git, README dan kerangka dokumen Markdown.
  Struktur awal ada pada commit `00d0eaa`, implementasi awal pada `b9c1a84`.
  Rincian baris dapat diperiksa dengan `git log -p` dan `git blame`. Tambahkan perubahan berikutnya.
- Perubahan pribadi dan alasannya — **lengkapi sendiri sesuai perubahan nyata**.

## Perumusan prediksi dan uji sementara

Atas permintaan mahasiswa, Codex mengusulkan dan menulis seluruh prediksi di
`HIPOTESIS.md` pada 23 Desember 2026, sebelum menjalankan model pada foto 01–08.
Foto 09–10 telah dilihat hasilnya dalam uji awal. Permintaan utama berikutnya
adalah melanjutkan eksperimen menggunakan Colab bila perlu dan mengusulkan hipotesis.
Codex juga menyiapkan mode uji sementara di `run_all.py` dan `src/dataset.py`
untuk memisahkan hasil yang masih menunggu bukti foto dari berkas pengumpulan.
Codex menulis kode galeri dan survei lokal di `src/report.py`, `src/templates/`,
`buat_galeri.py` dan `gabung_suara.py`. Alat ini juga membuat `verifikasi.py`
dan tes untuk memeriksa rekap, serta membedakan sampel berdasarkan hash foto
di `data/foto_uji_awal.csv` dan `data/subjek.csv`. Jawaban buatan pada uji kode
hanya disimpan di direktori sementara, terpisah dari rekap responden.
Analisis kasus gagal dan perbandingan prediksi dengan hasil tetap menjadi pekerjaan mahasiswa.

## Pemeriksaan saran AI

Berikut temuan uji Codex. Jalankan juga tesnya dan catat pemeriksaan pribadi.
Jangan mengaku melakukan pemeriksaan yang hanya dijalankan oleh alat.

| Saran dan lokasi terkait | Bukti kesalahan dan cara mendeteksi | Koreksi dan alasan | Hasil verifikasi |
|---|---|---|---|
| Versi awal `demo.py` pada `b9c1a84` menyusun nama folder dari nama foto, metode, dan radius saja. | Codex mencoba satu pola sintetis dengan dua mask, 10% dan 40%, pada Telea radius 3. Hanya satu grid tersisa karena keluaran kedua menimpa yang pertama. | Codex menambahkan fungsi `output_path()` yang menyertakan sidik data foto dan mask agar hasil tiap masukan terpisah. | Tes `test_demo_keeps_different_masks` di `tests/test_pipeline.py` lulus. Dua grid tersimpan meski nama file mask sama. |

Foto wajib harus dipotret sendiri. Analisis kasus gagal dan perbandingan
hipotesis dengan hasil harus ditulis sendiri tanpa AI.
