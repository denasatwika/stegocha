"""Pembangkitan posisi pseudorandom untuk badan payload.

- Kandidat: semua kanal di luar region header (indeks >= HEADER_CHANNELS).
- Acak dengan Fisher-Yates memakai keystream ChaCha20 berkunci k_pos.
- Gunakan rejection sampling saat mengambil bilangan acak dalam [0, i]
  agar tidak terjadi bias modulo.
- Penerima dengan k_pos yang sama harus mendapat urutan identik (deterministik).

Catatan: ChaCha20 di library cryptography memerlukan nonce 16 byte. Sepakati
nilainya di kelompok (usulan: nilai tetap, karena k_pos sudah unik per pesan).
"""

import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms

POSITION_NONCE = bytes(16)  
WORD_SIZE = 4            


class KeyStream:
    """Keystream ChaCha20 berkunci k_pos, dibaca berurutan seperti file."""

    def __init__(self, key: bytes):
        cipher = Cipher(algorithms.ChaCha20(key, POSITION_NONCE), mode=None)
        self._encryptor = cipher.encryptor()

    def read(self, n: int) -> bytes:
        # Mengenkripsi byte nol menghasilkan keystream itu sendiri.
        return self._encryptor.update(bytes(n))


def random_below(stream, bound: int) -> int:
    if bound <= 0:
        raise ValueError(f"bound harus positif, diterima {bound}")
    limit = 2**32 - (2**32 % bound)  # nilai >= limit berada di zona bias
    while True:
        x = int.from_bytes(stream.read(WORD_SIZE), "big")
        if x < limit:
            return x % bound


def generate_positions(k_pos: bytes, n_channels: int, count: int, offset: int) -> np.ndarray:
    available = n_channels - offset
    if count < 0 or count > available:
        raise ValueError(f"count harus dalam [0, {available}], diterima {count}")

    candidates = np.arange(offset, n_channels, dtype=np.int64)
    stream = KeyStream(k_pos)
    for i in range(count):
        j = i + random_below(stream, available - i)
        candidates[i], candidates[j] = candidates[j], candidates[i]
    return candidates[:count].copy()
