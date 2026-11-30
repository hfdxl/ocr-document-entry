"""Uji akurasi pipeline terhadap kunci_validasi.json (data fiktif)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ocr_engine import extract_text, parse_fields

BASE = Path(__file__).resolve().parent
KUNCI = json.loads((BASE / "kunci_validasi.json").read_text(encoding="utf-8"))
KOLOM = ["jenis", "nomor", "tanggal", "nama", "alamat", "identitas", "jumlah", "keterangan"]


def bersih(nilai: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(nilai or "").lower())


benar = 0
total = 0
baris_laporan = ["LAPORAN VALIDASI — OCR DOCUMENT ENTRY (lokal, offline)", "=" * 62]

for dok in KUNCI:
    jalur = BASE / "samples" / dok["file"]
    teks, mode = extract_text(jalur)
    hasil = parse_fields(teks, dok["file"])
    sesuai = []
    salah = []
    for kolom in KOLOM:
        total += 1
        if bersih(hasil.get(kolom, "")) == bersih(dok.get(kolom, "")):
            benar += 1
            sesuai.append(kolom)
        else:
            salah.append(f"{kolom}: '{hasil.get(kolom, '')}' != '{dok.get(kolom, '')}'")
    baris_laporan.append(
        f"{dok['file']} [{mode}] -> {len(sesuai)}/{len(KOLOM)} cocok"
        + (" | " + "; ".join(salah) if salah else "")
    )

baris_laporan.append("=" * 62)
baris_laporan.append(f"TOTAL: {benar}/{total} pengecekan cocok ({benar / total * 100:.0f}%)")
laporan = "\n".join(baris_laporan) + "\n"
(BASE / "laporan_validasi.txt").write_text(laporan, encoding="utf-8")
print(laporan)
