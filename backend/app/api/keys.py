"""Endpoint pembangkitan kunci. Layar Figma: 01 · Generate Key."""

from fastapi import APIRouter

from app.crypto.keys import generate_keypair, to_hex
from app.schemas import KeyPairResponse

router = APIRouter(prefix="/api/keys", tags=["keys"])


@router.post("", response_model=KeyPairResponse)
def create_keypair() -> KeyPairResponse:
    sk, pk = generate_keypair()
    return KeyPairResponse(public_key=to_hex(pk), secret_key=to_hex(sk))