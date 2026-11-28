"""Enkripsi terautentikasi ChaCha20-Poly1305.

Header payload (pk_E || nonce || panjang, 48 byte) dipakai sebagai associated data,
sehingga perubahan header ikut terdeteksi saat verifikasi tag.
Library acuan: cryptography.hazmat.primitives.ciphers.aead.ChaCha20Poly1305
"""

NONCE_SIZE = 12
TAG_SIZE = 16


class AuthenticationError(Exception):
    """Tag Poly1305 tidak valid: kunci salah, ciphertext/header diubah, atau stego rusak."""


def generate_nonce() -> bytes:
    """Nonce acak 12 byte dari CSPRNG."""
    raise NotImplementedError  # Tahap 4


def encrypt(k_enc: bytes, nonce: bytes, plaintext: bytes, aad: bytes) -> bytes:
    """Enkripsi plaintext.

    Returns:
        ciphertext || tag, panjang len(plaintext) + 16 byte.
    """
    raise NotImplementedError  # Tahap 4


def decrypt(k_enc: bytes, nonce: bytes, ciphertext_and_tag: bytes, aad: bytes) -> bytes:
    """Verifikasi tag lalu dekripsi.

    Raises:
        AuthenticationError: bila tag tidak valid. Jangan pernah mengembalikan
        plaintext parsial.
    """
    raise NotImplementedError  # Tahap 4
