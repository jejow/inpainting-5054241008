/** @OnlyCurrentDoc */
function siapkanSurvei() {
  const form = FormApp.getActiveForm();
  const fotos = dataPanel_();
  if (!form || fotos.length !== 30) throw Error("Periksa form aktif dan 30 panel.");
  if (form.getResponses().length) throw Error("Sudah ada tanggapan. Form tidak diubah.");
  const awal = form.getItems();
  const tipe = FormApp.ItemType;
  if (awal.length > 1 && awal[0].getTitle() !== "01 / 30" &&
      !(awal.length === 2 && awal[0].getType() === tipe.MULTIPLE_CHOICE &&
        awal[1].getType() === tipe.IMAGE)) throw Error("Periksa isi form.");
  if (awal.length === 1 && ![tipe.MULTIPLE_CHOICE, tipe.IMAGE].includes(awal[0].getType()))
    throw Error("Gunakan form baru.");
  form.setTitle("Mana yang paling realistis? · Survei restorasi foto")
    .setDescription("Bantu aku menilai hasil perbaikan foto untuk tugas Visi Komputer. Ada 30 soal dalam 6 bagian, masing-masing 5 soal.\n\nDi tiap soal, lihat foto utuh di atas dan detailnya di bawah. Pilih A, B, atau C yang terlihat paling alami, seolah tidak pernah diedit. Urutannya bisa berubah di setiap soal.\n\nTunggu gambar muncul sebelum memilih. Di HP, putar layar atau perbesar jika perlu. Isi satu kali saja, lalu tekan Kirim di akhir. Terima kasih!")
    .setCollectEmail(false).setShuffleQuestions(false).setProgressBar(true)
    .setPublishingSummary(false).setShowLinkToRespondAgain(false)
    .setConfirmationMessage("Terima kasih! Semua 30 pilihanmu sudah tersimpan. Kamu boleh menutup halaman ini.");
  // Manfaatkan pertanyaan bawaan Google Forms untuk nomor pertama.
  if (awal.length && awal[0].getType() === tipe.MULTIPLE_CHOICE) {
    if (awal.length === 1) form.addImageItem().setTitle("01 / 30");
    form.moveItem(1, 0);
  }
  const items = form.getItems();
  let pos = 0;
  const mulai = Date.now();
  function ambil(jenis, buat) {
    const lama = items[pos++];
    if (lama && lama.getType() !== jenis) throw Error("Periksa item " + pos);
    return lama || buat();
  }
  for (let i = 0; i < 30; i++) {
    if (Date.now() - mulai > 265000) {
      console.log("Jalankan siapkanSurvei lagi untuk melanjutkan dari soal " + (i + 1));
      return;
    }
    const no = String(i + 1).padStart(2, "0");
    if (i && i % 5 === 0) {
      const halaman = ambil(tipe.PAGE_BREAK, () => form.addPageBreakItem());
      const nama = "Bagian " + (i / 5 + 1) + " dari 6  ·  Foto " + no + "–" + (i + 5);
      if (halaman.getTitle() !== nama) halaman.setTitle(nama);
    }
    const judul = no + ". Foto mana yang paling realistis?";
    const gambar = ambil(tipe.IMAGE, () => form.addImageItem());
    if (items[pos] && items[pos].getType() === tipe.MULTIPLE_CHOICE &&
        items[pos].getTitle() === judul && items[pos].asMultipleChoiceItem().isRequired() &&
        gambar.getTitle() === no + " / 30") {
      pos++;
      continue;
    }
    const blob = Utilities.newBlob(Utilities.base64Decode(fotos[i]), "image/jpeg", no + ".jpg");
    form.getItemById(gambar.getId()).asImageItem().setTitle(no + " / 30")
      .setImage(blob).setWidth(580).setAlignment(FormApp.Alignment.CENTER)
      .setHelpText("A, B, C dari kiri ke kanan. Foto utuh di atas, detail di bawah.");
    const soal = ambil(tipe.MULTIPLE_CHOICE, () => form.addMultipleChoiceItem());
    form.getItemById(soal.getId()).asMultipleChoiceItem().setTitle(judul)
      .setChoiceValues(["A", "B", "C"]).setRequired(true);
    if ((i + 1) % 5 === 0) console.log(i + 1 + " soal tersimpan");
  }
  const hasil = form.getItems();
  if (hasil.length !== 65 || hasil.filter(it => it.getType() === tipe.IMAGE).length !== 30 ||
      hasil.filter(it => it.getType() === tipe.MULTIPLE_CHOICE && it.asMultipleChoiceItem().isRequired()).length !== 30)
    throw Error("Periksa urutan dan jumlah item sebelum menerbitkan.");
  console.log("Lengkap. 30 gambar, 30 soal wajib, 6 bagian. " + form.getEditUrl());
}

function dataPanel_() {
  return /*PANEL*/[];
}
