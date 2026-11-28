"""Endpoint enkripsi + penyisipan. Layar Figma: 02 · Embed Pesan."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/embed", tags=["embed"])

# TODO (Tahap 11): POST /api/embed (multipart/form-data)
#   field: cover (file PNG/BMP), public_key (hex), message (str), method ("lsbmr" | "lsb")
#   - panggil app.services.embed_service.embed_message(...)
#   - kembalikan stego PNG (bytes) beserta metrik MSE/PSNR/SSIM dan info kapasitas
