# Deklarasi penggunaan AI · draf untuk dilengkapi

## Bantuan yang digunakan

- Alat dan versi — OpenAI Codex, model berbasis GPT-6. Lengkapi versi aplikasi jika tersedia.
- Tujuan — memahami penugasan NRP, menyiapkan struktur Git, menulis dan menguji kode.
- Prompt utama dari percakapan ini
  > cek tugasnya ngapain aja. aku nrp 5054241008, cek teliti lalu tugasnya ngapain

  > oke bantu siapin struktur repo sama codingannya dulu sesuai ketentuan tugas dan nrp aku, nanti fotonya aku masukin sendiri. untuk codingan gimana? apakah hasilnya bakal jelek?
- Kontribusi AI — seluruh isi awal berkas Python di akar repo, `src/` dan `tests/`,
  requirements.txt, konfigurasi Git, README dan kerangka dokumen Markdown.
  Struktur awal ada pada commit `00d0eaa`, implementasi awal pada `b9c1a84`.
  Rincian baris dapat diperiksa dengan `git log -p` dan `git blame`. Tambahkan perubahan berikutnya.
- Perubahan pribadi dan alasannya — **lengkapi sendiri sesuai perubahan nyata**.

## Pemeriksaan saran AI

Berikut temuan uji Codex. Jalankan juga tesnya dan catat pemeriksaan pribadi.
Jangan mengaku melakukan pemeriksaan yang hanya dijalankan oleh alat.

| Saran dan lokasi terkait | Bukti kesalahan dan cara mendeteksi | Koreksi dan alasan | Hasil verifikasi |
|---|---|---|---|
| Versi awal `demo.py` pada `b9c1a84` menyusun nama folder dari nama foto, metode, dan radius saja. | Codex mencoba satu pola sintetis dengan dua mask, 10% dan 40%, pada Telea radius 3. Hanya satu grid tersisa karena keluaran kedua menimpa yang pertama. | Codex menambahkan fungsi `output_path()` yang menyertakan sidik data foto dan mask agar hasil tiap masukan terpisah. | Tes `test_demo_keeps_different_masks` di `tests/test_pipeline.py` lulus. Dua grid tersimpan meski nama file mask sama. |

Foto wajib harus dipotret sendiri. Analisis kasus gagal dan perbandingan
hipotesis dengan hasil harus ditulis sendiri tanpa AI.
