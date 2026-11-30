"""Tes integrasi: jalankan server dulu, lalu python uji_api.py."""
from __future__ import annotations

import io
import json
from pathlib import Path

import requests
from openpyxl import load_workbook

BASE = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8000"

contoh = [
    BASE / "samples" / "01_invoice_cetak.png",
    BASE / "samples" / "09_formulir_scan.pdf",
    BASE / "samples" / "10_invoice_digital.pdf",
]

sehat = requests.get(URL + "/health", timeout=10).json()
print("health:", sehat)

multipart = [("files", (p.name, p.read_bytes(), "application/octet-stream")) for p in contoh]
hasil = requests.post(URL + "/api/ocr", files=multipart, timeout=180).json()["results"]
for baris in hasil:
    print(baris["nama_file"], "|", baris.get("mode"), "|", baris.get("jenis"), "|", baris.get("nomor"), "|", baris.get("flag_review"))

xlsx = requests.post(URL + "/api/export", json=hasil, timeout=30).content
wb = load_workbook(io.BytesIO(xlsx))
ws = wb["Data Hasil"]
print("sheet:", wb.sheetnames, "| baris:", ws.max_row - 1, "| kolom:", ws.max_column)
print("baris pertama:", [c.value for c in ws[2]][:11])

assert sehat["status"] == "ok"
assert len(hasil) == 3
assert ws.max_row - 1 == 3
print("TES API: LULUS")
