"""LSB replacement (metode pembanding dari paper acuan).

Bit terakhir diganti langsung. Nilai genap hanya bisa naik dan nilai ganjil hanya
bisa turun, sehingga pasangan (2k, 2k+1) menjadi seimbang dan terdeteksi chi-square.
Rata-rata 0,5 perubahan per bit pesan.
"""

import numpy as np


def embed_bits(channels: np.ndarray, positions: np.ndarray, bits: np.ndarray) -> np.ndarray:
    """Sisipkan bits ke posisi yang diberikan. Kembalikan salinan baru (input tidak diubah)."""
    raise NotImplementedError  # Tahap 7


def extract_bits(channels: np.ndarray, positions: np.ndarray) -> np.ndarray:
    """Ambil LSB pada posisi yang diberikan."""
    raise NotImplementedError  # Tahap 7
