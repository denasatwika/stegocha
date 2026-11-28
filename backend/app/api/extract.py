"""Endpoint ekstraksi + dekripsi. Layar Figma: 03 · Extract Pesan."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/extract", tags=["extract"])

# TODO (Tahap 11): POST /api/extract (multipart/form-data)
#   field: stego (file PNG), secret_key (hex)
#   - panggil app.services.extract_service.extract_message(...)
#   - sukses  -> {"status": "accepted", "message": ...}
#   - gagal   -> {"status": "rejected"} TANPA plaintext parsial (AuthenticationError)
