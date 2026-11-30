"""Aplikasi web LOKAL: foto / upload gambar / upload PDF -> form -> unduh Excel."""
from __future__ import annotations

import io
import uuid
from pathlib import Path

from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from openpyxl import Workbook
from openpyxl.styles import Font

from ocr_engine import extract_text, parse_fields
from db import ambil_semua, simpan_semua, hapus_semua

app = FastAPI(title="OCR Document Entry (Lokal)")
BASE = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE / "templates"))
DOKUMEN_DIDUKUNG = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".pdf"}


@app.get("/", response_class=HTMLResponse)
def halaman_utama(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})


@app.get("/health")
def health():
    return {"status": "ok", "mode": "offline"}


@app.get("/api/simpan")
def api_ambil_simpanan():
    """Muat data yang sudah tersimpan di SQLite."""
    return {"results": ambil_semua()}


@app.post("/api/simpan")
async def api_simpan(request: Request):
    """Terima snapshot tabel dari browser, tulis ke SQLite."""
    baris = await request.json()
    return {"tersimpan": simpan_semua(baris)}


@app.delete("/api/simpan")
def api_hapus_simpanan():
    hapus_semua()
    return {"tersimpan": 0}


@app.get("/api/demo")
def api_demo():
    """Mode demo: proses semua kertas contoh di folder samples/."""
    folder = BASE / "samples"
    hasil = []
    if folder.exists():
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() in DOKUMEN_DIDUKUNG:
                hasil.append(proses_satu(path.name, path.read_bytes()))
    return {"results": hasil}


@app.post("/api/ocr")
async def api_ocr(files: list[UploadFile] = File(...)):
    hasil = []
    for file in files:
        hasil.append(proses_satu(file.filename or "tanpa_nama", await file.read()))
    return {"results": hasil}


def proses_satu(nama: str, data: bytes) -> dict:
    ekstensi = Path(nama).suffix.lower()
    if ekstensi not in DOKUMEN_DIDUKUNG:
        return {"nama_file": nama, "error": "Format tidak didukung"}
    folder = BASE / "uploads"
    folder.mkdir(exist_ok=True)
    sementara = folder / f"tmp_{uuid.uuid4().hex}_{nama}"
    sementara.write_bytes(data)
    try:
        teks, mode = extract_text(sementara)
        baris = parse_fields(teks, nama)
        baris["mode"] = mode
        return baris
    except Exception as exc:  # jangan sampai satu gagal menghentikan batch
        return {"nama_file": nama, "error": str(exc)}
    finally:
        sementara.unlink(missing_ok=True)


@app.post("/api/export")
async def api_export(request: Request):
    baris = await request.json()
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Hasil"
    headers = [
        "No", "Nama File", "Jenis Dokumen", "Nomor", "Tanggal", "Nama",
        "Alamat", "NPWP/NIK", "Jumlah", "Keterangan", "Flag Review", "Teks Mentah",
    ]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, b in enumerate(baris, 1):
        ws.append([
            i, b.get("nama_file", ""), b.get("jenis", ""), b.get("nomor", ""),
            b.get("tanggal", ""), b.get("nama", ""), b.get("alamat", ""),
            b.get("identitas", ""), b.get("jumlah", ""), b.get("keterangan", ""),
            b.get("flag_review", ""), b.get("teks_mentah", ""),
        ])
    for kolom, lebar in zip("ABCDEFGHIJKL", [5, 22, 20, 18, 16, 24, 28, 20, 16, 30, 13, 60]):
        ws.column_dimensions[kolom].width = lebar
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:L{max(ws.max_row, 1)}"

    ringkas = wb.create_sheet("Ringkasan")
    total = len(baris)
    flag = sum(1 for b in baris if b.get("flag_review") == "Ya")
    ringkas.append(["Metrik", "Nilai"])
    for cell in ringkas[1]:
        cell.font = Font(bold=True)
    ringkas.append(["Jumlah dokumen diproses", total])
    ringkas.append(["Perlu review manual", flag])
    ringkas.append(["Persentase otomatis", f"{(total - flag) / total * 100:.0f}%" if total else "0%"])
    ringkas.append(["Catatan", "Hasil OCR. Koreksi dulu sebelum dipakai."])
    ringkas.append([
        "Filter / pencarian",
        "Klik panah dropdown di baris header sheet 'Data Hasil' untuk mencari/filter. Header tetap terlihat saat scroll.",
    ])
    ringkas.column_dimensions["A"].width = 28
    ringkas.column_dimensions["B"].width = 60

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return Response(
        buffer.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="data_hasil.xlsx"'},
    )
