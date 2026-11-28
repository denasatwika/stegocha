"""Robustness: manipulasi pada stego dan bit error rate.

Skema ini sengaja fragile: kegagalan pemulihan setelah serangan adalah perilaku
yang diharapkan dan dibuktikan lewat tag Poly1305.
"""

import numpy as np


def jpeg_compress(png: bytes, quality: int = 95) -> bytes:
    """Kompres ke JPEG lalu kembalikan sebagai PNG agar bisa diekstrak ulang."""
    raise NotImplementedError  # Tahap 10


def gaussian_noise(png: bytes, sigma: float = 1.0, seed: int = 0) -> bytes:
    """Tambahkan noise Gaussian, bulatkan, clip ke [0, 255]."""
    raise NotImplementedError  # Tahap 10


def crop(png: bytes, ratio: float = 0.10) -> bytes:
    """Potong citra sebesar `ratio` (sepakati sisi mana yang dipotong)."""
    raise NotImplementedError  # Tahap 10


def bit_error_rate(original_bits: np.ndarray, recovered_bits: np.ndarray) -> float:
    """Proporsi bit berbeda, dalam [0, 1]."""
    raise NotImplementedError  # Tahap 10
