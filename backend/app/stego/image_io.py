"""Konversi file citra <-> array kanal.

Hanya format lossless (PNG/BMP) yang diterima sebagai cover. Stego selalu disimpan
sebagai PNG. Kompresi lossy akan merusak bit pesan.
"""

import io

import numpy as np
from PIL import Image, UnidentifiedImageError

ALLOWED_FORMATS = {"PNG", "BMP"}
CONVERTIBLE_MODES = {"L", "P"}  # tanpa alpha: konversi ke RGB tidak mengubah tampilan


def load_channels(data: bytes) -> tuple[np.ndarray, tuple[int, int, int]]:
    try:
        image = Image.open(io.BytesIO(data))
    except UnidentifiedImageError:
        raise ValueError("file bukan citra yang dikenali") from None

    if image.format not in ALLOWED_FORMATS:
        raise ValueError(f"format {image.format} tidak didukung; gunakan PNG atau BMP")
    if image.mode in CONVERTIBLE_MODES:
        image = image.convert("RGB")
    if image.mode != "RGB":
        raise ValueError(f"mode citra {image.mode} tidak didukung; gunakan RGB")

    array = np.asarray(image, dtype=np.uint8)
    return array.reshape(-1).copy(), array.shape


def save_png(channels: np.ndarray, shape: tuple[int, int, int]) -> bytes:
    if channels.dtype != np.uint8:
        raise ValueError(f"kanal harus bertipe uint8, diterima {channels.dtype}")

    buffer = io.BytesIO()
    Image.fromarray(channels.reshape(shape)).save(buffer, format="PNG")
    return buffer.getvalue()
