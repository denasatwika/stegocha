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
    if len(header.pk_e) != PK_SIZE:
        raise ValueError(f"pk_e harus {PK_SIZE} byte, diterima {len(header.pk_e)}")
    if len(header.nonce) != NONCE_SIZE:
        raise ValueError(f"nonce harus {NONCE_SIZE} byte, diterima {len(header.nonce)}")
    if not 0 <= header.length < 2**32:
        raise ValueError(f"panjang harus dalam rentang uint32, diterima {header.length}")
    return header.pk_e + header.nonce + header.length.to_bytes(LENGTH_SIZE, "big")

def unpack_header(raw: bytes) -> Header:
    if len(raw) != HEADER_SIZE:
        raise ValueError(f"header harus {HEADER_SIZE} byte, diterima {len(raw)}")
    pk_e = raw[:PK_SIZE]
    nonce = raw[PK_SIZE:PK_SIZE + NONCE_SIZE]
    length = int.from_bytes(raw[PK_SIZE + NONCE_SIZE:], "big")
    return Header(pk_e=pk_e, nonce=nonce, length=length)


def bytes_to_bits(data: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))


def bits_to_bytes(bits: np.ndarray) -> bytes:
    if bits.size % 8 != 0:
        raise ValueError(f"Jumlah bit harus kelipatan 8, diterima {bits.size}")
    return np.packbits(bits.astype(np.uint8)).tobytes()


def capacity_bytes(n_channels: int) -> int:
    if n_channels < 0:
        raise ValueError(f"jumlah kanal tidak boleh negatif, diterima {n_channels}")
    body_channels = n_channels - HEADER_CHANNELS
    return max(0, body_channels // 8 - TAG_SIZE)
