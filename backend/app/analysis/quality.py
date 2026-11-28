"""Imperceptibility: cover vs stego."""

import numpy as np
from skimage.metrics import structural_similarity


def _check_same_shape(cover: np.ndarray, stego: np.ndarray) -> None:
    if cover.shape != stego.shape:
        raise ValueError(f"shape berbeda: {cover.shape} vs {stego.shape}")


def mse(cover: np.ndarray, stego: np.ndarray) -> float:
    _check_same_shape(cover, stego)
    diff = cover.astype(np.float64) - stego.astype(np.float64)
    return float(np.mean(diff ** 2))


def psnr(cover: np.ndarray, stego: np.ndarray, max_value: float = 255.0) -> float:
    error = mse(cover, stego)
    if error == 0:
        return float("inf")
    return float(10 * np.log10(max_value ** 2 / error))


def ssim(cover: np.ndarray, stego: np.ndarray) -> float:
    _check_same_shape(cover, stego)
    if cover.ndim != 3 or cover.shape[2] != 3:
        raise ValueError(f"SSIM membutuhkan citra (H, W, 3), diterima {cover.shape}")
    return float(structural_similarity(cover, stego, channel_axis=2, data_range=255))