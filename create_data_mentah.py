"""Buat 10 kertas simulasi TAMBAHAN di folder data_mentah/ untuk coba upload manual."""
from __future__ import annotations

import json
from pathlib import Path

import create_samples as cs

BASE = Path(__file__).resolve().parent
TARGET = BASE / "data_mentah"
TARGET.mkdir(exist_ok=True)

# Ganti identitas perusahaan agar berbeda dari 10 dokumen di samples/
cs.PERUSAHAAN = "CV MAJU SEJAHTERA"
cs.ALAMAT_PERUSAHAAN = "Jl. Diponegoro No. 27, Probolinggo"

DOKUMEN = [
    {
        "file": "11_surat_jalan.jpg", "judul": "SURAT JALAN", "gaya": "cetak",
        "nomor": "SJ/2026/101", "tanggal": "01/07/2026", "nama": "CV Maju Sejahtera",
        "alamat": "Jl. Diponegoro No. 27", "identitas": "", "jumlah": "",
        "keterangan": "Pengiriman barang ke gudang", "jenis": "Surat",
    },
    {
        "file": "12_invoice_scan.jpg", "judul": "INVOICE", "gaya": "resmi",
        "nomor": "INV/2026/102", "tanggal": "04/07/2026", "nama": "PT Sumber Rejeki",
        "alamat": "Jl. Gatot Subroto No. 8", "identitas": "03.456.789.0-015.000",
        "jumlah": "875.000", "keterangan": "Pembayaran jasa cetak", "jenis": "Invoice",
        "derau": True, "miring": 1.2,
    },
    {
        "file": "13_kwitansi_digital.pdf", "judul": "KWITANSI", "gaya": "cetak",
        "nomor": "KWT/2026/103", "tanggal": "07/07/2026", "nama": "Andi Saputra",
        "alamat": "Jl. Ahmad Yani No. 3", "identitas": "", "jumlah": "250.000",
        "keterangan": "Penerimaan pembayaran", "jenis": "Kwitansi", "pdf_teks": True,
    },
    {
        "file": "14_formulir_tangan.jpg", "judul": "FORMULIR", "gaya": "tulis",
        "nomor": "FM/2026/104", "tanggal": "10/07/2026", "nama": "Siti Rahayu",
        "alamat": "Jl. Flamboyan No. 6", "identitas": "04.567.890.1-016.000",
        "jumlah": "", "keterangan": "Pengajuan data nasabah", "jenis": "Formulir",
    },
    {
        "file": "15_surat_keterangan.jpg", "judul": "SURAT KETERANGAN", "gaya": "resmi",
        "nomor": "210/SK/2026", "tanggal": "14/07/2026", "nama": "Rizky Ananda",
        "alamat": "Jl. Pahlawan No. 19", "identitas": "", "jumlah": "",
        "keterangan": "Keterangan domisili", "jenis": "Surat Keterangan",
    },
    {
        "file": "16_nota_dinas.pdf", "judul": "NOTA DINAS", "gaya": "cetak",
        "nomor": "ND/2026/106", "tanggal": "17/07/2026", "nama": "Bagian Keuangan",
        "alamat": "Jl. Diponegoro No. 27", "identitas": "", "jumlah": "",
        "keterangan": "Pemberitahuan rapat", "jenis": "Lainnya", "pdf_teks": True,
    },
    {
        "file": "17_invoice_tulis.jpg", "judul": "INVOICE", "gaya": "tulis",
        "nomor": "INV/2026/107", "tanggal": "20/07/2026", "nama": "Toko Berkah",
        "alamat": "Jl. Pasar No. 11", "identitas": "", "jumlah": "430.000",
        "keterangan": "Pembelian perlengkapan", "jenis": "Invoice",
    },
    {
        "file": "18_kwitansi_scan.pdf", "judul": "KWITANSI", "gaya": "cetak",
        "nomor": "KWT/2026/108", "tanggal": "22/07/2026", "nama": "Dewi Kartika",
        "alamat": "Jl. Kenanga No. 9", "identitas": "", "jumlah": "600.000",
        "keterangan": "Pelunasan tagihan", "jenis": "Kwitansi", "pdf_scan": True,
    },
    {
        "file": "19_surat_pabrik.jpg", "judul": "SURAT PABRIK", "gaya": "resmi",
        "nomor": "145/SP/VII/2026", "tanggal": "25/07/2026", "nama": "CV Maju Sejahtera",
        "alamat": "Jl. Industri No. 14", "identitas": "", "jumlah": "",
        "keterangan": "Konfirmasi stok bahan baku", "jenis": "Surat",
    },
    {
        "file": "20_formulir_berderau.jpg", "judul": "FORMULIR", "gaya": "cetak",
        "nomor": "FM/2026/110", "tanggal": "28/07/2026", "nama": "Fajar Nugroho",
        "alamat": "Jl. Melati No. 22", "identitas": "05.678.901.2-017.000",
        "jumlah": "", "keterangan": "Verifikasi data", "jenis": "Formulir",
        "derau": True, "miring": -0.8,
    },
]

KUNCI = []
for doc in DOKUMEN:
    target = TARGET / doc["file"]
    if doc.get("pdf_teks"):
        cs.pdf_digital(doc, target)
    else:
        img = cs.gambar_dokumen(doc)
        if doc.get("pdf_scan"):
            img.save(target, "PDF", resolution=150.0)
        else:
            img.save(target, quality=92)
    KUNCI.append({
        "file": doc["file"], "jenis": doc["jenis"], "nomor": doc["nomor"],
        "tanggal": doc["tanggal"], "nama": doc["nama"], "alamat": doc["alamat"],
        "identitas": doc["identitas"], "jumlah": doc["jumlah"],
        "keterangan": doc["keterangan"],
    })

with open(BASE / "kunci_data_mentah.json", "w", encoding="utf-8") as f:
    json.dump(KUNCI, f, ensure_ascii=False, indent=2)

print(f"{len(DOKUMEN)} kertas tambahan dibuat di {TARGET}")
