"""Pembangkitan dan serialisasi pasangan kunci X25519.

Kunci rahasia (sk) dan kunci publik (pk) masing-masing 32 byte mentah.
Library acuan: cryptography.hazmat.primitives.asymmetric.x25519
"""

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

KEY_SIZE = 32


def generate_keypair() -> tuple[bytes, bytes]:
    sk = X25519PrivateKey.generate().private_bytes_raw()
    return sk, public_from_secret(sk)

def public_from_secret(sk: bytes) -> bytes:
    return X25519PrivateKey.from_private_bytes(sk).public_key().public_bytes_raw()

def to_hex(key: bytes) -> str:
    return key.hex()


def from_hex(text: str) -> bytes:
    key = bytes.fromhex(text)
    if len(key) != KEY_SIZE:
        raise ValueError(f"kunci harus {KEY_SIZE} byte, diterima {len(key)}")
    return key
