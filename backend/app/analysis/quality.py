"""Imperceptibility: cover vs stego."""

import numpy as np


def mse(cover: np.ndarray, stego: np.ndarray) -> float:
    """Mean squared error. Raise ValueError bila shape berbeda."""
    raise NotImplementedError  # Tahap 10


def psnr(cover: np.ndarray, stego: np.ndarray, max_value: float = 255.0) -> float:
    """Peak signal-to-noise ratio (dB). Kembalikan float('inf') bila MSE = 0."""
    raise NotImplementedError  # Tahap 10


def ssim(cover: np.ndarray, stego: np.ndarray) -> float:
    """Structural similarity untuk citra RGB (H, W, 3). Acuan: skimage.metrics."""
    raise NotImplementedError  # Tahap 10
