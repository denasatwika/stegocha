"""Enkripsi terautentikasi ChaCha20-Poly1305.

Header payload (pk_E || nonce || panjang, 48 byte) dipakai sebagai associated data,
sehingga perubahan header ikut terdeteksi saat verifikasi tag.
Library acuan: cryptography.hazmat.primitives.ciphers.aead.ChaCha20Poly1305
"""

import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

NONCE_SIZE = 12
TAG_SIZE = 16


class AuthenticationError(Exception):
    """Tag Poly1305 tidak valid: kunci salah, ciphertext/header diubah, atau stego rusak."""


def generate_nonce() -> bytes:
    return os.urandom(NONCE_SIZE)


def encrypt(k_enc: bytes, nonce: bytes, plaintext: bytes, aad: bytes) -> bytes:
    return ChaCha20Poly1305(k_enc).encrypt(nonce, plaintext, aad)


def decrypt(k_enc: bytes, nonce: bytes, ciphertext_and_tag: bytes, aad: bytes) -> bytes:
    try:
        return ChaCha20Poly1305(k_enc).decrypt(nonce, ciphertext_and_tag, aad)
    except InvalidTag:
        raise AuthenticationError("tag Poly1305 tidak valid") from None