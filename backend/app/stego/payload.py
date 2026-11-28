"""Format payload dan konversi bit.

    | pk_E 32 B | nonce 12 B | panjang 4 B | ciphertext n B | tag 16 B |
    |<------- header 48 B (region tetap) ->|<-- badan (posisi pseudorandom) -->|

Header disimpan di 384 kanal pertama (48 byte x 8 bit) dan dipakai sebagai
associated data ChaCha20-Poly1305. Field panjang menyimpan n (panjang ciphertext
tanpa tag).
"""

from dataclasses import dataclass

import numpy as np

PK_SIZE = 32
NONCE_SIZE = 12
LENGTH_SIZE = 4
TAG_SIZE = 16
HEADER_SIZE = PK_SIZE + NONCE_SIZE + LENGTH_SIZE      # 48
HEADER_CHANNELS = HEADER_SIZE * 8                     # 384
OVERHEAD = HEADER_SIZE + TAG_SIZE                     # 64


@dataclass(frozen=True)
class Header:
    pk_e: bytes
    nonce: bytes
    length: int


def pack_header(header: Header) -> bytes:
    """Gabungkan header menjadi 48 byte.

    Panjang ditulis sebagai unsigned 32 bit (urutan byte: sepakati di kelompok,
    usulan big-endian). Raise ValueError bila ukuran pk_e/nonce salah.
    """
    raise NotImplementedError  # Tahap 1


def unpack_header(raw: bytes) -> Header:
    """Kebalikan pack_header. Raise ValueError bila raw bukan 48 byte."""
    raise NotImplementedError  # Tahap 1


def bytes_to_bits(data: bytes) -> np.ndarray:
    """Ubah bytes menjadi array bit uint8 (0/1), MSB lebih dulu."""
    raise NotImplementedError  # Tahap 1


def bits_to_bytes(bits: np.ndarray) -> bytes:
    """Kebalikan bytes_to_bits. Raise ValueError bila jumlah bit bukan kelipatan 8."""
    raise NotImplementedError  # Tahap 1


def capacity_bytes(n_channels: int) -> int:
    """Kapasitas maksimum ciphertext (n) untuk citra dengan n_channels kanal.

    Hitung dari kanal di luar region header, dikurangi tag 16 byte.
    """
    raise NotImplementedError  # Tahap 1
