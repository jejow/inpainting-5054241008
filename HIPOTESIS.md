# Hipotesis uji inpainting · NRP 5054241008

23 Desember 2026 · Track I

Commit `3e81c0a` mencatat lima prediksi sebelum pengujian foto 01–08.
Foto 09 dan 10 sudah masuk uji awal dengan ketiga metode sehingga hasilnya
terpisah dari pengujian prediksi. Lihat [sumber prediksi dan evaluasi](EVALUASI_HIPOTESIS.md#sumber-dan-cakupan).

## Prediksi dan cara mengeceknya

| Kondisi | Prediksi yang bisa diuji | Alasan |
|---|---|---|
| Mask 10% pada keramik (03) dan teralis (06) | Rata-rata SSIM area mask Navier–Stokes lebih tinggi daripada Telea. | Penerusan arah garis dengan intensitas yang sama berpotensi mempertahankan tepi yang berpotongan dengan mask. |
| Mask 40% pada 01–08 | Rata-rata LPIPS area mask LaMa paling rendah di antara tiga metode. | Konvolusi Fourier memberi akses ke konteks yang jauh dari tepi lubang, sedangkan dua metode OpenCV meneruskan informasi lokal. |
| Pola berulang pada anyaman (02), kain (07), dan kemeja (08) | Pada mask 25%, rata-rata SSIM area mask LaMa lebih tinggi daripada kedua metode klasik. | Bagian pola yang berulang di sekitar area hilang bisa menjadi acuan untuk menyusun bagian tengah. |
| Kenaikan luas mask dari 10% ke 40% pada 01–08 | Untuk setiap metode, rata-rata PSNR di dalam mask turun. | Saat area hilang membesar, detail di tengah makin jauh dari piksel asli yang masih tersedia. |
| Waktu pemulihan per gambar pada CPU untuk 01–08 | Median waktu Telea dan median waktu Navier–Stokes masing-masing lebih rendah daripada LaMa untuk tiap ukuran mask. | Dua metode klasik mengisi area terpilih. LaMa memproses fitur gambar melalui banyak lapisan jaringan. |

Semua perbandingan menggunakan gambar dan posisi mask yang sama untuk setiap metode.
Radius dasar OpenCV adalah 3 piksel. Uji radius 1, 3, 5, dan 7 pada Telea dilaporkan terpisah.

## Dasar metode

- [OpenCV, Image Inpainting](https://docs.opencv.org/4.x/df/d3d/tutorial_py_inpainting.html)
- [Suvorov dkk., Resolution-robust Large Mask Inpainting with Fourier Convolutions](https://arxiv.org/abs/2109.07161)

Lihat [perbandingan kelima prediksi dengan hasil eksperimen](EVALUASI_HIPOTESIS.md) untuk nilai tiap metode dan pengecualian per foto.
