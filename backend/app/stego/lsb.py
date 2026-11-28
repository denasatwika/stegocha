"""LSB replacement (metode pembanding dari paper acuan).

Bit terakhir diganti langsung. Nilai genap hanya bisa naik dan nilai ganjil hanya
bisa turun, sehingga pasangan (2k, 2k+1) menjadi seimbang dan terdeteksi chi-square.
Rata-rata 0,5 perubahan per bit pesan.
"""

import numpy as np


def embed_bits(channels: np.ndarray, positions: np.ndarray, bits: np.ndarray) -> np.ndarray:
    if len(positions) != len(bits):
        raise ValueError(f"jumlah posisi ({len(positions)}) dan bit ({len(bits)}) harus sama")
    stego = channels.copy()
    stego[positions] = (stego[positions] & 0xFE) | bits
    return stego


def extract_bits(channels: np.ndarray, positions: np.ndarray) -> np.ndarray:
    return channels[positions] & 1
