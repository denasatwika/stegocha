"""Endpoint pembangkitan kunci. Layar Figma: 01 · Generate Key."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/keys", tags=["keys"])

# TODO (Tahap 11): POST /api/keys
#   - panggil app.crypto.keys.generate_keypair()
#   - kembalikan {"public_key": <hex>, "secret_key": <hex>} (lihat app/schemas)
