"""Pembacaan teks dokumen (gambar / PDF) sepenuhnya lokal, tanpa internet."""
from __future__ import annotations

import os
import re
from pathlib import Path

from PIL import Image, ImageOps
import pytesseract

BASE_DIR = Path(__file__).resolve().parent
TESSDATA_DIR = BASE_DIR / "tessdata"
if TESSDATA_DIR.exists():
    os.environ.setdefault("TESSDATA_PREFIX", str(TESSDATA_DIR))

_DEFAULT_TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = os.environ.get(
    "TESSERACT_CMD",
    _DEFAULT_TESS if Path(_DEFAULT_TESS).exists() else "tesseract",
)


def preprocess(img: Image.Image) -> Image.Image:
    """Rapikan gambar sebelum dibaca OCR."""
    if img.mode != "RGB":
        img = img.convert("RGB")
    w, h = img.size
    if w < 1200:
        scale = 1600 / max(w, 1)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    gray = ImageOps.grayscale(img)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    return gray.point(lambda p: 255 if p > 170 else 0)


def ocr_image(img: Image.Image, psm: int = 6) -> str:
    config = f"--oem 3 --psm {psm} -l ind+eng"
    return pytesseract.image_to_string(preprocess(img), config=config)


def extract_text(path: Path) -> tuple[str, str]:
    """Kembalikan (teks, mode: teks_pdf | ocr_pdf | ocr_gambar)."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        import pymupdf

        doc = pymupdf.open(path)
        teks = "\n".join(page.get_text("text") for page in doc).strip()
        if len(re.sub(r"\W", "", teks)) >= 25:
            doc.close()
            return teks, "teks_pdf"
        bagian = []
        for page in doc:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            bagian.append(ocr_image(img))
        doc.close()
        return "\n".join(bagian), "ocr_pdf"

    with Image.open(path) as img:
        return ocr_image(img), "ocr_gambar"


def _cari(patterns: list[str], teks: str) -> str:
    for pola in patterns:
        cocok = re.search(pola, teks, flags=re.IGNORECASE)
        if cocok:
            return cocok.group(1).strip(" :.,\n\t")
    return ""


def parse_fields(teks: str, nama_file: str) -> dict:
    """Petakan teks bebas ke kolom form generik."""
    t = teks.replace("\r", "\n")
    t = re.sub(r"[ \t]+", " ", t)

    # [ \t]* sengaja dipakai, bukan \s*: \s* bisa menelan newline dan
    # membuat nilai kolom diambil dari baris berikutnya.
    nomor = _cari(
        [
            r"\bNomor[ \t]*\.?[ \t]*[:.]?[ \t]*([A-Za-z0-9\-/\.]+)",
            r"\bNo\.[ \t]*([A-Za-z0-9\-/\.]+)",
        ],
        t,
    )
    tanggal = _cari(
        [
            r"\b(?:Tanggal|Tgl)[ \t]*[:.]?[ \t]*([0-9]{1,2}[\-/][0-9]{1,2}[\-/][0-9]{2,4})",
            r"\b(?:Tanggal|Tgl)[ \t]*[:.]?[ \t]*([0-9]{1,2}[ \t]+[A-Za-z]+[ \t]+[0-9]{4})",
        ],
        t,
    )
    nama = _cari(
        [r"\b(?:Nama|Nama Penerima|Yang Bersangkutan|Kepada)[ \t]*[:.]?[ \t]*([^\n]+)"], t
    )
    alamat = _cari([r"\bAlamat[ \t]*[:.]?[ \t]*([^\n]+)"], t)
    identitas = _cari([r"\b(?:NPWP|NIK)[ \t]*[:.]?[ \t]*([0-9][0-9.\-]{6,})"], t)
    jumlah = _cari(
        [r"\b(?:Jumlah|Total|Nilai|Nominal)[ \t]*[:.]?[ \t]*(?:Rp\.?[ \t]*)?([0-9][0-9.,]*)"],
        t,
    )
    keterangan = _cari([r"\b(?:Keterangan|Perihal)[ \t]*[:.]?[ \t]*([^\n]+)"], t)

    # Jenis dokumen diambil dari baris judul, bukan dari seluruh teks
    # (keterangan "Pelunasan invoice" tidak boleh mengalahkan "KWITANSI").
    jenis = "Lainnya"
    aturan_jenis = [
        ("FORMULIR", "Formulir"),
        ("SURAT KETERANGAN", "Surat Keterangan"),
        ("KWITANSI", "Kwitansi"),
        ("INVOICE", "Invoice"),
        ("PENJAMINAN", "Surat Penjaminan"),
        ("SURAT", "Surat"),
    ]
    for baris in t.splitlines()[:12]:
        besar = baris.upper()
        for kata, label in aturan_jenis:
            if kata in besar:
                jenis = label
                break
        if jenis != "Lainnya":
            break

    terisi = sum(bool(v) for v in [nomor, tanggal, nama, alamat, identitas, jumlah, keterangan])
    flag = "Ya" if (terisi < 4 or len(t.strip()) < 60) else "Tidak"

    return {
        "nama_file": nama_file,
        "jenis": jenis,
        "nomor": nomor,
        "tanggal": tanggal,
        "nama": nama,
        "alamat": alamat,
        "identitas": identitas,
        "jumlah": jumlah,
        "keterangan": keterangan,
        "flag_review": flag,
        "teks_mentah": t.strip(),
    }
