"""Pembangkitan dan serialisasi pasangan kunci X25519.

Kunci rahasia (sk) dan kunci publik (pk) masing-masing 32 byte mentah.
Library acuan: cryptography.hazmat.primitives.asymmetric.x25519
"""

KEY_SIZE = 32


def generate_keypair() -> tuple[bytes, bytes]:
    """Bangkitkan pasangan kunci baru dari CSPRNG.

    Returns:
        (sk, pk), masing-masing 32 byte.
    """
    raise NotImplementedError  # Tahap 2


def public_from_secret(sk: bytes) -> bytes:
    """Hitung pk dari sk. Tolak sk yang panjangnya bukan 32 byte."""
    raise NotImplementedError  # Tahap 2


def to_hex(key: bytes) -> str:
    """Ubah kunci 32 byte menjadi string hex huruf kecil (64 karakter)."""
    raise NotImplementedError  # Tahap 2


def from_hex(text: str) -> bytes:
    """Ubah hex menjadi kunci 32 byte.

    Spasi dan huruf besar diterima (format tampilan di UI: '8f3a 1c7e ...').
    Raise ValueError bila bukan hex valid atau panjangnya bukan 32 byte.
    """
    raise NotImplementedError  # Tahap 2
