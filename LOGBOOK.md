# Logbook CPMK 4 · 5054241008

Catat tanggal sebenarnya setiap ada progres, termasuk minggu ke-16. Bedakan
pekerjaan yang dibantu AI dari eksperimen pribadi.

| Tanggal | Pelaksana | Yang dicoba | Hasil singkat | Langkah berikutnya |
|---|---|---|---|---|
| 2026-12-21 | Codex atas permintaan mahasiswa | Memeriksa pembagian NRP dan menyiapkan repo lokal | Track I, Telea, LaMa, Navier–Stokes, mask persegi 10/25/40%. Foto belum dimasukkan. | Siapkan program dan uji teknis terpisah. |
| 2026-12-21 | Codex | Menguji tiga metode di CPU, verifikasi bobot, cek metrik dan keluaran pada pola sintetis | Satu pola dengan 3 ukuran mask menghasilkan 9 baris utama dan 12 baris ablation. Perbandingan gambar identik menghasilkan SSIM 1 dan LPIPS 0. | Uji pergantian input pada mode demo. |
| 2026-12-21 | Codex | Mencoba foto latihan yang sama dengan dua mask berbeda | Folder demo lama tertimpa. Setelah menambahkan penanda isi foto dan mask, dua grid tersimpan. Enam tes otomatis lulus. | Periksa sendiri input demo, siapkan pasangan foto asli, lalu tulis dan commit prediksi sebelum eksperimen pribadi. |
| 2026-12-21 | Codex | Uji integrasi model CPU dengan 10 pola sintetis berukuran 137 × 115 di folder sementara | Tes lulus. Ada 90 hasil utama, 120 baris ablation, 30 soal dan 30 zoom. Piksel di luar mask tetap identik. Data uji ini tidak termasuk hasil tugas. | Mahasiswa memeriksa kode dan menyiapkan data serta hipotesis pribadi. |
| 2026-12-21–22 | Codex atas permintaan mahasiswa | Uji visual empat foto kandidat K01–K04 sebelum hipotesis pribadi ditulis. Mask 10%, 25%, 40%. Telea dan Navier–Stokes radius 3 serta Big-LaMa pada CPU. | 36 keluaran tersimpan di galeri lokal terpisah. Piksel di luar mask identik dengan acuan 384 × 512. File kamera utuh. Bukti NRP belum terverifikasi. | Catat prediksi pribadi sebelum pengujian data utama yang belum dilihat hasilnya. Pisahkan empat contoh ini dari data utama. |
| 2026-12-23 | Codex atas permintaan mahasiswa | Menyeleksi 10 dari 12 kandidat, memeriksa salinan dan EXIF, serta menyiapkan 30 posisi mask. | Foto 01–08 dari sesi baru. Foto 09 (K01) dan 10 (K03) sudah pernah diuji sebelum hipotesis. Belum ada bukti NRP terpasang. Tidak ada inpainting baru pada tahap ini. | Lengkapi bukti dan periksa kelayakan lokasi. Bedakan dua foto uji awal dari data yang belum pernah diuji. |
