/** @OnlyCurrentDoc */
// Untuk form 30 soal yang dibuat oleh survei_form.gs dan belum berisi respons.
function ringkasEnam() {
  const f = FormApp.getActiveForm();
  const t = FormApp.ItemType;
  const pilih = [7, 8, 13, 17, 26, 29];
  if (f.getResponses().length) throw Error("Ada respons. Jangan ubah form ini.");
  const items = f.getItems();
  if (items.length !== 65 || f.getTitle() !== "Mana yang paling realistis? · Survei restorasi foto")
    throw Error("Form bukan versi 30 soal.");
  const keep = new Set();
  for (let n = 1; n <= 30; ++n) {
    const i = (n - 1) * 2 + Math.floor((n - 1) / 5);
    const no = String(n).padStart(2, "0");
    if ((n > 1 && n % 5 === 1 && items[i - 1].getType() !== t.PAGE_BREAK) ||
        items[i].getType() !== t.IMAGE || items[i].getTitle() !== no + " / 30" ||
        items[i + 1].getType() !== t.MULTIPLE_CHOICE ||
        items[i + 1].getTitle() !== no + ". Foto mana yang paling realistis?")
      throw Error("Urutan sudah berubah di soal " + no);
    if (pilih.includes(n)) {
      keep.add(i);
      keep.add(i + 1);
    }
  }
  const aktif = f.isAcceptingResponses();
  if (aktif) f.setAcceptingResponses(false);
  try {
    if (f.getResponses().length || f.getItems().length !== 65)
      throw Error("Ada perubahan. Form lama dipertahankan.");
    for (let i = items.length - 1; i >= 0; --i) {
      if (!keep.has(i)) f.deleteItem(i);
    }
    const hasil = f.getItems();
    if (hasil.length !== 12) throw Error("Periksa 12 item.");
    pilih.forEach((asal, j) => {
      const panel = hasil[2 * j].asImageItem();
      if (panel.getTitle() !== String(asal).padStart(2, "0") + " / 30")
        throw Error("Periksa urutan gambar.");
      panel.setTitle((j + 1) + " / 6");
      hasil[2 * j + 1].asMultipleChoiceItem()
        .setTitle((j + 1) + ". Mana yang paling realistis?").setRequired(true);
    });
    f.setDescription("Bantu aku menilai 6 foto untuk tugas Visi Komputer. Pilih A, B, atau C yang paling alami, seolah fotonya belum pernah diedit.\n\nDi setiap kolom, foto utuh ada di atas dan detailnya di bawah. Urutan pilihan bisa berubah di tiap soal. Di HP, perbesar gambar jika perlu.\n\nIsi sekali saja, lalu tekan Kirim. Terima kasih!")
      .setProgressBar(false).setShuffleQuestions(false)
      .setConfirmationMessage("Terima kasih! Keenam pilihanmu sudah tersimpan.");
    const akhir = f.getItems();
    for (let i = 0; i < 6; i++) {
      const q = akhir[2 * i + 1].asMultipleChoiceItem();
      if (akhir[2 * i].getType() !== t.IMAGE || !q.isRequired() ||
          q.getChoices().map(x => x.getValue()).join("") !== "ABC")
        throw Error("Periksa soal " + (i + 1));
    }
    console.log("Lengkap. 6 gambar, 6 soal wajib, 1 halaman.");
  } finally {
    if (aktif) f.setAcceptingResponses(true);
  }
  console.log("Menerima respons " + f.isAcceptingResponses() + " " + f.getPublishedUrl());
}
