"""Konversi file citra <-> array kanal.

Hanya format lossless (PNG/BMP) yang diterima sebagai cover. Stego selalu disimpan
sebagai PNG. Kompresi lossy akan merusak bit pesan.
"""

import numpy as np


def load_channels(data: bytes) -> tuple[np.ndarray, tuple[int, int, int]]:
    """Baca bytes file citra menjadi array kanal 1D uint8 beserta shape (H, W, 3).

    Raise ValueError bila format bukan PNG/BMP. Sepakati penanganan RGBA dan
    grayscale (tolak atau konversi ke RGB).
    """
    raise NotImplementedError  # Tahap 5


def save_png(channels: np.ndarray, shape: tuple[int, int, int]) -> bytes:
    """Tulis array kanal kembali sebagai bytes PNG (lossless)."""
    raise NotImplementedError  # Tahap 5
