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
    return (x1 // 2 + x2) & 1


def _step(value: int, rng: np.random.Generator) -> int:
    """Geser ±1 dengan arah acak; dipaksa ke satu-satunya arah sah di 0 dan 255."""
    if value == 0:
        return 1
    if value == 255:
        return 254
    return value + 1 if rng.random() < 0.5 else value - 1


def embed_pair(x1: int, x2: int, m1: int, m2: int, rng: np.random.Generator) -> tuple[int, int]:
    x1, x2 = int(x1), int(x2)  # hindari overflow uint8

    if (x1 & 1) == m1:
        if f(x1, x2) != m2:
            x2 = _step(x2, rng)
        return x1, x2

    # LSB(x1) salah: x1 harus ±1, arahnya ditentukan oleh m2
    candidate = x1 - 1 if f(x1 - 1, x2) == m2 else x1 + 1
    if 0 <= candidate <= 255:
        return candidate, x2

    # Saturasi: pakai arah sebaliknya (LSB tetap benar), lalu perbaiki f lewat x2
    x1 = x1 + 1 if candidate < 0 else x1 - 1
    return x1, _step(x2, rng)


def embed_bits(channels: np.ndarray, positions: np.ndarray, bits: np.ndarray,
               rng: np.random.Generator) -> np.ndarray:
    if len(positions) != len(bits):
        raise ValueError(f"jumlah posisi ({len(positions)}) dan bit ({len(bits)}) harus sama")
    if len(bits) % 2 != 0:
        raise ValueError("LSBMR membutuhkan jumlah bit genap")

    stego = channels.copy()
    for i in range(0, len(bits), 2):
        p1, p2 = positions[i], positions[i + 1]
        stego[p1], stego[p2] = embed_pair(stego[p1], stego[p2], bits[i], bits[i + 1], rng)
    return stego


def extract_bits(channels: np.ndarray, positions: np.ndarray) -> np.ndarray:
    if len(positions) % 2 != 0:
        raise ValueError("LSBMR membutuhkan jumlah posisi genap")

    x1 = channels[positions[0::2]].astype(np.int64)
    x2 = channels[positions[1::2]].astype(np.int64)
    bits = np.empty(len(positions), dtype=np.uint8)
    bits[0::2] = x1 & 1
    bits[1::2] = (x1 // 2 + x2) & 1
    return bits