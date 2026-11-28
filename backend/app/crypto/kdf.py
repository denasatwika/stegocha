"""ECDH X25519 + HKDF-SHA256: satu shared secret, dua kunci terpisah.

    ss      = X25519(sk_E, pk_R)          # sisi pengirim
            = X25519(sk_R, pk_E)          # sisi penerima (hasil sama)
    salt    = pk_E || pk_R
    k_enc   = HKDF(ss, salt, info=INFO_ENC, len=32)
    k_pos   = HKDF(ss, salt, info=INFO_POS, len=32)

Domain separation lewat `info` menjamin k_enc dan k_pos independen.
"""

INFO_ENC = b"stego-v1 enc"
INFO_POS = b"stego-v1 pos"
DERIVED_KEY_SIZE = 32


def shared_secret(sk: bytes, pk: bytes) -> bytes:
    """Hitung shared secret ECDH X25519 (32 byte)."""
    raise NotImplementedError  # Tahap 3


def derive_keys(shared: bytes, pk_e: bytes, pk_r: bytes) -> tuple[bytes, bytes]:
    """Turunkan (k_enc, k_pos) dari shared secret dengan HKDF-SHA256.

    Args:
        shared: shared secret 32 byte.
        pk_e: kunci publik ephemeral pengirim (32 byte).
        pk_r: kunci publik penerima (32 byte).

    Returns:
        (k_enc, k_pos), masing-masing 32 byte dan berbeda satu sama lain.
    """
    raise NotImplementedError  # Tahap 3
