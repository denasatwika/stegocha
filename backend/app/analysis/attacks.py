"""Robustness: manipulasi pada stego dan bit error rate.

Skema ini sengaja fragile: kegagalan pemulihan setelah serangan adalah perilaku
yang diharapkan dan dibuktikan lewat tag Poly1305.
"""

import io

import numpy as np
from PIL import Image

from app.stego.image_io import load_channels, save_png


def _to_array(png: bytes) -> np.ndarray:
    channels, shape = load_channels(png)
    return channels.reshape(shape)


def _to_png(array: np.ndarray) -> bytes:
    return save_png(array.reshape(-1), array.shape)


def jpeg_compress(png: bytes, quality: int = 95) -> bytes:
    if not 1 <= quality <= 100:
        raise ValueError(f"quality harus dalam [1, 100], diterima {quality}")
    buffer = io.BytesIO()
    Image.fromarray(_to_array(png)).save(buffer, format="JPEG", quality=quality)
    decoded = np.asarray(Image.open(io.BytesIO(buffer.getvalue())).convert("RGB"))
    return _to_png(decoded)


def gaussian_noise(png: bytes, sigma: float = 1.0, seed: int = 0) -> bytes:
    if sigma <= 0:
        raise ValueError(f"sigma harus positif, diterima {sigma}")
    image = _to_array(png).astype(np.float64)
    noisy = image + np.random.default_rng(seed).normal(0.0, sigma, size=image.shape)
    return _to_png(np.clip(np.rint(noisy), 0, 255).astype(np.uint8))


def crop(png: bytes, ratio: float = 0.10) -> bytes:
    """Buang `ratio` bagian baris dari bawah; baris atas (region header) tetap utuh."""
    if not 0 < ratio < 1:
        raise ValueError(f"ratio harus dalam (0, 1), diterima {ratio}")
    image = _to_array(png)
    keep = image.shape[0] - int(image.shape[0] * ratio)
    return _to_png(image[:keep])


def bit_error_rate(original_bits: np.ndarray, recovered_bits: np.ndarray) -> float:
    if original_bits.shape != recovered_bits.shape:
        raise ValueError(f"shape berbeda: {original_bits.shape} vs {recovered_bits.shape}")
    if original_bits.size == 0:
        raise ValueError("BER tidak terdefinisi untuk deretan bit kosong")
    return float(np.mean(original_bits != recovered_bits))