"""Jalankan aplikasi: python jalankan.py lalu buka http://127.0.0.1:8000"""
import os

import uvicorn

from app import app

if __name__ == "__main__":
    port = int(os.environ.get("APP_PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
