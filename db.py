"""Penyimpanan lokal memakai SQLite (bawaan Python, tanpa server database)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "data" / "ocr_data.db"
KOLOM_DB = [
    "nama_file", "jenis", "nomor", "tanggal", "nama", "alamat",
    "identitas", "jumlah", "keterangan", "flag_review", "teks_mentah", "mode",
]
KOLOMSQL = ", ".join(KOLOM_DB)
TANDA = ", ".join("?" for _ in KOLOM_DB)


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS dokumen (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_file TEXT NOT NULL DEFAULT '',
                jenis TEXT NOT NULL DEFAULT '',
                nomor TEXT NOT NULL DEFAULT '',
                tanggal TEXT NOT NULL DEFAULT '',
                nama TEXT NOT NULL DEFAULT '',
                alamat TEXT NOT NULL DEFAULT '',
                identitas TEXT NOT NULL DEFAULT '',
                jumlah TEXT NOT NULL DEFAULT '',
                keterangan TEXT NOT NULL DEFAULT '',
                flag_review TEXT NOT NULL DEFAULT '',
                teks_mentah TEXT NOT NULL DEFAULT '',
                mode TEXT NOT NULL DEFAULT '',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def ambil_semua() -> list[dict]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        baris = conn.execute("SELECT * FROM dokumen ORDER BY id").fetchall()
    return [dict(b) for b in baris]


def simpan_semua(baris: list[dict]) -> int:
    """Timpa isi tabel dengan snapshot terbaru dari browser."""
    init_db()
    nilai = [tuple(str((b or {}).get(k, "") or "") for k in KOLOM_DB) for b in baris]
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM dokumen")
        if nilai:
            conn.executemany(
                f"INSERT INTO dokumen ({KOLOMSQL}) VALUES ({TANDA})", nilai
            )
    return len(nilai)


def hapus_semua() -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM dokumen")
