# OCR Document Entry

Aplikasi web kecil untuk mengubah foto kertas atau PDF menjadi baris data yang rapi di Excel. OCR-nya jalan di laptop sendiri pakai Tesseract, tanpa API cloud, tanpa kirim data ke internet.

Repository: https://github.com/hfdxl/ocr-document-entry

Seluruh dokumen contoh di repo ini **fiktif** dan dibuat khusus untuk latihan. Tidak ada afiliasi dengan perusahaan atau instansi mana pun.

![Tampilan aplikasi saat mode demo](docs/tampilan_demo.png)

## Masalahnya

Entry manual dari kertas ke spreadsheet itu lambat dan gampang salah. Aplikasi ini bikin alurnya setengah otomatis: mesin yang mengetik dulu, manusia yang memastikan terakhir. Cocok untuk invoice, surat, formulir, kwitansi, dan dokumen sejenisnya.

## Yang bisa dilakukan

- Pilih file dari galeri atau foto lewat satu tombol. Di HP, pemilih sistem yang menawarkan kamera atau galeri.
- Terima gambar (PNG, JPG, WebP, BMP) dan PDF. PDF berisi teks dibaca langsung; PDF hasil scan di-OCR per halaman.
- Tesseract dengan bahasa Indonesia + Inggris, berjalan lokal dan tidak perlu internet saat dipakai.
- Ekstrak kolom umum: jenis dokumen, nomor, tanggal, nama, alamat, NPWP/NIK, jumlah, keterangan, dan teks mentah hasil OCR.
- Tampilkan form yang bisa dikoreksi sebelum data dipakai. Kolom yang terlalu kosong otomatis diberi flag.
- Simpan editan otomatis ke SQLite lokal sekitar 1,5 detik setelah berhenti mengetik. Data lama dimuat lagi saat aplikasi dibuka, dan hasil OCR baru ditambahkan, bukan menimpa.
- Cari kata kunci di semua kolom lewat kolom pencarian di atas tabel.
- Unduh `data_hasil.xlsx` dengan sheet **Data Hasil** dan **Ringkasan**. Sheet Data Hasil punya AutoFilter dan header yang dibekukan, jadi filter tetap terlihat saat scroll.

## Cara kerja

1. Pilih satu atau beberapa file, lalu klik **Upload**.
2. Gambar dirapikan (grayscale, autocontrast, threshold) sebelum dibaca OCR.
3. Teks hasil OCR dipetakan ke kolom dengan aturan label seperti `Nomor :`, `Tanggal :`, dan sebagainya.
4. Hasil muncul di tabel yang bisa dikoreksi dan dicari.
5. Data tersimpan otomatis di SQLite, lalu bisa diunduh ke Excel.

## Teknologi

Python, FastAPI, Tesseract-OCR, PyMuPDF, Pillow, openpyxl, SQLite, HTML/CSS/JavaScript biasa. Tidak ada framework frontend dan tidak ada database server yang perlu diinstall.

## Menjalankan

Siapkan Tesseract sekali saja:

```
winget install --id UB-Mannheim.TesseractOCR -e --accept-source-agreements --accept-package-agreements
```

Lalu di folder proyek:

```
py -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
.venv/Scripts/python.exe jalankan.py
```

Buka `http://127.0.0.1:8000`. Kalau mau lihat contoh tanpa upload: `http://127.0.0.1:8000/?demo=1`. Dokumentasi endpoint otomatis FastAPI ada di `http://127.0.0.1:8000/docs`.

Server mendengarkan di `0.0.0.0`, jadi HP/device lain yang satu WiFi bisa membuka alamat ini:

```
ipconfig        -> cari IPv4 Address, misal 192.168.1.13
http://192.168.1.13:8000
```

Ini masih jaringan lokal, bukan deploy internet. Folder `tessdata/` sudah ikut, jadi setelah Tesseract terpasang aplikasi ini tidak memerlukan koneksi internet. Kalau Tesseract ada di path lain, set variabel `TESSERACT_CMD`.

## Mencoba sendiri

Isi folder `data_mentah/` berisi 10 kertas simulasi tambahan: JPG dan PDF, campuran cetak, tulisan tangan, PDF berisi teks, dan PDF hasil scan. Pilih semua file dari folder itu, klik **Upload**, lalu koreksi hasilnya. Jawaban yang diharapkan ada di `kunci_data_mentah.json`.

## Pengujian

| Pengujian | Hasil |
| --- | --- |
| `uji_akurasi.py`, 8 kolom x 10 dokumen simulasi | 80/80 cocok (100%) |
| `uji_api.py`, upload 3 format lalu export Excel | Lulus |
| Auto-save 1.000 baris ke SQLite | Simpan 0,34 detik, baca 0,20 detik |

Angka 100% itu hanya untuk dokumen simulasi yang bersih dan seragam. Dokumen nyata seperti surat tanah, coretan tangan, atau scan miring biasanya lebih rendah — justru karena itu hasil OCR tetap diberi kolom koreksi dan flag review. Aplikasi ini tidak memaksakan 100% otomatis.

## Isi folder

```
app.py                  API dan halaman web
db.py                   penyimpanan SQLite
ocr_engine.py           preprocessing, OCR, pemetaan kolom
jalankan.py / .bat      launcher server
templates/index.html    tampilan dan logika browser
samples/                10 dokumen simulasi untuk demo
data_mentah/            10 dokumen simulasi untuk coba upload
tessdata/               data bahasa Tesseract
create_samples.py       generator dokumen simulasi
create_data_mentah.py   generator dokumen tambahan
uji_akurasi.py          uji akurasi field
uji_api.py              tes integrasi endpoint
contoh_data_hasil.xlsx  contoh output
laporan_validasi.txt    hasil uji terakhir
docs/                   screenshot
```

## Batasan

- OCR membaca teks, bukan memahami isi surat. Pemetaan kolom memakai aturan label.
- Tulisan tangan yang rapi masih lumayan; coretan bebas sering perlu diketik ulang.
- Jenis dokumen baru dengan format berbeda perlu aturan tambahan di `ocr_engine.py`.
- Data tersimpan di `data/ocr_data.db` di laptop, bukan di cloud. Kalau folder `data/` dihapus, data ikut hilang. Tetap unduh Excel untuk arsip.
- Tombol **Kosongkan tabel** menghapus isi tabel dan database lokal, dengan konfirmasi.
- Mode `?demo=1` sengaja tidak menulis ke database agar data asli tidak tertimpa contoh.
- Pencarian hanya menyembunyikan baris yang tidak cocok, bukan menghapusnya.

## Rencana berikutnya

Paginasi untuk ribuan baris, antrean upload dengan progress per file, skor kepercayaan per kolom, dan deteksi nomor dokumen duplikat.

## Catatan privasi

Jangan pernah memasukkan KTP, surat tanah asli, data karyawan, atau informasi sensitif lain tanpa izin dan tanpa menyamarkannya. Data fiktif di repo ini sengaja dibuat supaya aman dipajang.
