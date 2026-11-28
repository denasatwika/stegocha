"""ECDH X25519 + HKDF-SHA256: satu shared secret, dua kunci terpisah.

    ss      = X25519(sk_E, pk_R)          # sisi pengirim
            = X25519(sk_R, pk_E)          # sisi penerima (hasil sama)
    salt    = pk_E || pk_R
    k_enc   = HKDF(ss, salt, info=INFO_ENC, len=32)
    k_pos   = HKDF(ss, salt, info=INFO_POS, len=32)

Domain separation lewat `info` menjamin k_enc dan k_pos independen.
"""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.crypto.keys import KEY_SIZE

INFO_ENC = b"stego-v1 enc"
INFO_POS = b"stego-v1 pos"
DERIVED_KEY_SIZE = 32


def shared_secret(sk: bytes, pk: bytes) -> bytes:
    private_key = X25519PrivateKey.from_private_bytes(sk)
    public_key = X25519PublicKey.from_public_bytes(pk)
    return private_key.exchange(public_key)


def _hkdf(shared: bytes, salt: bytes, info: bytes) -> bytes:
    return HKDF(
        algorithm=hashes.SHA256(),
        length=DERIVED_KEY_SIZE,
        salt=salt,
        info=info,
    ).derive(shared)


def derive_keys(shared: bytes, pk_e: bytes, pk_r: bytes) -> tuple[bytes, bytes]:
    if len(pk_e) != KEY_SIZE or len(pk_r) != KEY_SIZE:
        raise ValueError(f"pk_e dan pk_r harus {KEY_SIZE} byte")
    salt = pk_e + pk_r
    return _hkdf(shared, salt, INFO_ENC), _hkdf(shared, salt, INFO_POS)