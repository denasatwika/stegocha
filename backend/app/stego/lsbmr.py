"""LSB Matching Revisited (usulan).

Dua kanal (x1, x2) membawa dua bit (m1, m2):
    m1 = LSB(x1)
    m2 = f(x1, x2) = LSB(floor(x1 / 2) + x2)

Paling banyak satu nilai berubah +-1, ke dua arah. Rata-rata 0,375 perubahan per bit.

Contoh dari slide: cover (100, 151), bit (1, 0) -> f(99, 151) = 0 -> stego (99, 151).

Nilai saturasi:
- 0 tidak boleh dikurangi, 255 tidak boleh ditambah.
- Bila arah perubahan x1 keluar rentang, pakai arah sebaliknya (LSB(x1) tetap benar).
- Bila f(x1, x2) masih salah, perbaiki dengan menggeser x2 +-1.
- Setiap kanal tetap berubah paling banyak 1.
"""

import numpy as np


def f(x1: int, x2: int) -> int:
    """Fungsi biner LSBMR: LSB(floor(x1 / 2) + x2)."""
    raise NotImplementedError  # Tahap 8


def embed_pair(x1: int, x2: int, m1: int, m2: int, rng: np.random.Generator) -> tuple[int, int]:
    """Sisipkan dua bit ke satu pasangan kanal. rng dipakai untuk memilih arah +-1."""
    raise NotImplementedError  # Tahap 8


def embed_bits(channels: np.ndarray, positions: np.ndarray, bits: np.ndarray,
               rng: np.random.Generator) -> np.ndarray:
    """Sisipkan bits berpasangan pada posisi (positions[0], positions[1]), dst.

    Sepakati aturan padding bila jumlah bit ganjil. Kembalikan salinan baru.
    """
    raise NotImplementedError  # Tahap 8


def extract_bits(channels: np.ndarray, positions: np.ndarray) -> np.ndarray:
    """Baca kembali bit dari pasangan kanal."""
    raise NotImplementedError  # Tahap 8
