"""Buat 10 kertas simulasi (data fiktif) untuk uji pipeline OCR."""
from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import pymupdf

BASE = Path(__file__).resolve().parent
SAMPLES = BASE / "samples"
SAMPLES.mkdir(exist_ok=True)

PERUSAHAAN = "PT NUSANTARA MAJU"
ALAMAT_PERUSAHAAN = "Jl. Merdeka No. 12, Surabaya"

FONTS = {
    "cetak": r"C:\Windows\Fonts\arial.ttf",
    "tulis": r"C:\Windows\Fonts\comic.ttf",
    "resmi": r"C:\Windows\Fonts\times.ttf",
}

DOKUMEN = [
    {
        "file": "01_invoice_cetak.png", "judul": "INVOICE", "gaya": "cetak",
        "nomor": "INV/2026/001", "tanggal": "12/03/2026", "nama": "CV Sinar Abadi",
        "alamat": "Jl. Merdeka No. 12 Surabaya", "identitas": "01.234.567.8-012.000",
        "jumlah": "1.250.000", "keterangan": "Pembayaran jasa cetak", "jenis": "Invoice",
    },
    {
        "file": "02_surat_keterangan.png", "judul": "SURAT KETERANGAN", "gaya": "resmi",
        "nomor": "421/SK/2026", "tanggal": "03-04-2026", "nama": "Andi Pratama",
        "alamat": "Jl. Pahlawan No. 8 Probolinggo", "identitas": "",
        "jumlah": "", "keterangan": "Menyatakan yang bersangkutan benar karyawan", "jenis": "Surat Keterangan",
    },
    {
        "file": "03_kwitansi.png", "judul": "KWITANSI", "gaya": "cetak",
        "nomor": "KWT/03/2026", "tanggal": "15/04/2026", "nama": "PT Maju Bersama",
        "alamat": "Jl. Sudirman No. 5 Jakarta", "identitas": "",
        "jumlah": "750.000", "keterangan": "Pelunasan invoice", "jenis": "Kwitansi",
    },
    {
        "file": "04_formulir_penjaminan.png", "judul": "FORMULIR PENJAMINAN", "gaya": "cetak",
        "nomor": "FP/2026/017", "tanggal": "21-05-2026", "nama": "Budi Santoso",
        "alamat": "Jl. Ahmad Yani No. 45", "identitas": "12.345.678.9-013.000",
        "jumlah": "", "keterangan": "Pengajuan penjaminan kredit", "jenis": "Formulir",
    },
    {
        "file": "05_surat_pabrik.png", "judul": "SURAT PABRIK", "gaya": "resmi",
        "nomor": "118/SP/VI/2026", "tanggal": "02/06/2026", "nama": "CV Sinar Abadi",
        "alamat": "Jl. Raya Industri No. 9", "identitas": "",
        "jumlah": "", "keterangan": "Konfirmasi pesanan bahan baku", "jenis": "Surat",
    },
    {
        "file": "06_invoice_tulisan.png", "judul": "INVOICE", "gaya": "tulis",
        "nomor": "INV/2026/006", "tanggal": "07/06/2026", "nama": "Toko Harapan",
        "alamat": "Jl. Pasar No. 21", "identitas": "",
        "jumlah": "340.000", "keterangan": "Pembelian alat tulis", "jenis": "Invoice",
    },
    {
        "file": "07_kwitansi_tulisan.png", "judul": "KWITANSI", "gaya": "tulis",
        "nomor": "KWT/07/2026", "tanggal": "11/06/2026", "nama": "Siti Aminah",
        "alamat": "Jl. Kenanga No. 4", "identitas": "",
        "jumlah": "125.000", "keterangan": "Pembayaran jasa desain", "jenis": "Kwitansi",
    },
    {
        "file": "08_surat_berderau.png", "judul": "SURAT KETERANGAN", "gaya": "cetak",
        "nomor": "077/SK/2026", "tanggal": "18/06/2026", "nama": "Rizky Ramadhan",
        "alamat": "Jl. Mawar No. 3 Malang", "identitas": "",
        "jumlah": "", "keterangan": "Keterangan domisili", "jenis": "Surat Keterangan",
        "derau": True, "miring": -1.0,
    },
    {
        "file": "09_formulir_scan.pdf", "judul": "FORMULIR", "gaya": "cetak",
        "nomor": "FM/2026/009", "tanggal": "20/06/2026", "nama": "Dewi Anggraini",
        "alamat": "Jl. Melati No. 7", "identitas": "11.222.333.4-005.000",
        "jumlah": "", "keterangan": "Verifikasi data nasabah", "jenis": "Formulir",
        "pdf_scan": True, "miring": 0.8,
    },
    {
        "file": "10_invoice_digital.pdf", "judul": "INVOICE", "gaya": "cetak",
        "nomor": "INV/2026/010", "tanggal": "25/06/2026", "nama": "PT Nusantara Maju",
        "alamat": ALAMAT_PERUSAHAAN, "identitas": "02.345.678.9-014.000",
        "jumlah": "2.000.000", "keterangan": "Pembayaran jasa konsultasi", "jenis": "Invoice",
        "pdf_teks": True,
    },
]

KUNCI = []


def font(ukuran: int, gaya: str):
    return ImageFont.truetype(FONTS[gaya], ukuran)


def gambar_dokumen(doc: dict) -> Image.Image:
    gaya = doc["gaya"]
    img = Image.new("RGB", (1200, 820), (252, 251, 247))
    d = ImageDraw.Draw(img)
    f_kecil = font(24, gaya)
    f_judul = font(46, gaya)
    f_isi = font(30, gaya)

    d.text((70, 55), PERUSAHAAN, font=f_kecil, fill=(25, 45, 70))
    d.text((70, 90), ALAMAT_PERUSAHAAN, font=font(20, gaya), fill=(90, 100, 115))
    d.line((70, 135, 1130, 135), fill=(25, 45, 70), width=3)
    d.text((70, 165), doc["judul"], font=f_judul, fill=(20, 35, 60))
    d.line((70, 230, 1130, 230), fill=(150, 160, 175), width=1)

    baris = [
        ("Nomor", doc["nomor"]),
        ("Tanggal", doc["tanggal"]),
        ("Nama", doc["nama"]),
        ("Alamat", doc["alamat"]),
    ]
    if doc["identitas"]:
        baris.append(("NPWP", doc["identitas"]))
    if doc["jumlah"]:
        baris.append(("Jumlah", "Rp " + doc["jumlah"]))
    baris.append(("Keterangan", doc["keterangan"]))

    y = 275
    for label, nilai in baris:
        d.text((75, y), f"{label} : {nilai}", font=f_isi, fill=(25, 35, 50))
        y += 62

    d.line((70, 740, 1130, 740), fill=(180, 185, 195), width=1)
    d.text((70, 760), "Dokumen simulasi - data fiktif untuk latihan OCR", font=font(18, gaya), fill=(120, 125, 135))

    if doc.get("miring"):
        img = img.rotate(doc["miring"], fillcolor=(252, 251, 247))
    if doc.get("derau"):
        acak = random.Random(42)
        for _ in range(700):
            x, y = acak.randrange(1200), acak.randrange(820)
            img.putpixel((x, y), (170, 170, 170))
    return img


def pdf_digital(doc: dict, target: Path) -> None:
    pdf = pymupdf.open()
    halaman = pdf.new_page(width=595, height=842)
    halaman.insert_text((50, 60), PERUSAHAAN, fontsize=12, fontname="hebo")
    halaman.insert_text((50, 78), ALAMAT_PERUSAHAAN, fontsize=9)
    halaman.insert_text((50, 125), doc["judul"], fontsize=22, fontname="hebo")
    y = 180
    pasangan = [
        ("Nomor", doc["nomor"]), ("Tanggal", doc["tanggal"]), ("Nama", doc["nama"]),
        ("Alamat", doc["alamat"]),
    ]
    if doc["identitas"]:
        pasangan.append(("NPWP", doc["identitas"]))
    if doc["jumlah"]:
        pasangan.append(("Jumlah", "Rp " + doc["jumlah"]))
    pasangan.append(("Keterangan", doc["keterangan"]))
    for label, nilai in pasangan:
        halaman.insert_text((50, y), f"{label} : {nilai}", fontsize=13)
        y += 34
    halaman.insert_text((50, 790), "Dokumen simulasi - data fiktif untuk latihan OCR", fontsize=9)
    pdf.save(target)
    pdf.close()


def main():
    for doc in DOKUMEN:
        target = SAMPLES / doc["file"]
        if doc.get("pdf_teks"):
            pdf_digital(doc, target)
        else:
            img = gambar_dokumen(doc)
            if doc.get("pdf_scan"):
                img.save(target, "PDF", resolution=150.0)
            else:
                img.save(target, quality=95)
        KUNCI.append({
            "file": doc["file"],
            "jenis": doc["jenis"],
            "nomor": doc["nomor"],
            "tanggal": doc["tanggal"],
            "nama": doc["nama"],
            "alamat": doc["alamat"],
            "identitas": doc["identitas"],
            "jumlah": doc["jumlah"],
            "keterangan": doc["keterangan"],
        })

    with open(BASE / "kunci_validasi.json", "w", encoding="utf-8") as f:
        json.dump(KUNCI, f, ensure_ascii=False, indent=2)

    print(f"{len(DOKUMEN)} dokumen simulasi dibuat di {SAMPLES}")


if __name__ == "__main__":
    main()
