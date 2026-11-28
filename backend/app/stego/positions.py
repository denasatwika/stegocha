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


def random_below(stream, bound: int) -> int:
    """Ambil bilangan acak seragam dalam [0, bound) dari keystream (rejection sampling)."""
    raise NotImplementedError  # Tahap 6


def generate_positions(k_pos: bytes, n_channels: int, count: int, offset: int) -> np.ndarray:
    """Hasilkan `count` indeks kanal unik untuk badan payload.

    Args:
        k_pos: kunci posisi 32 byte.
        n_channels: total kanal citra.
        count: jumlah posisi yang dibutuhkan.
        offset: indeks kanal pertama di luar region header (biasanya HEADER_CHANNELS).

    Returns:
        array int64 berisi indeks absolut, tanpa duplikat, semuanya >= offset.
    """
    raise NotImplementedError  # Tahap 6
