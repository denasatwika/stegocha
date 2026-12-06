"""Fixture bersama untuk seluruh test backend."""

from pathlib import Path

import numpy as np
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def rng() -> np.random.Generator:
    """Generator acak dengan seed tetap agar test deterministik."""
    return np.random.default_rng(seed=2026)


@pytest.fixture
def tiny_rgb(rng: np.random.Generator) -> np.ndarray:
    """Citra RGB acak 32x32 (3.072 kanal), cukup untuk header 384 kanal + pesan pendek."""
    return rng.integers(0, 256, size=(32, 32, 3), dtype=np.uint8)

@pytest.fixture
def natural_rgb(rng: np.random.Generator) -> np.ndarray:
    """Citra sintetis 128x128 yang meniru sifat foto: halus, sedikit noise sensor,
    dan histogram bergerigi akibat peregangan kontras (umum pada hasil kamera)."""
    y, x = np.mgrid[0:128, 0:128] / 128
    base = 100 + 50 * np.sin(2 * np.pi * x * 1.5) * np.cos(2 * np.pi * y) + 30 * (x - y)
    image = np.stack([base, base * 0.8 + 15, base * 0.6 + 35], axis=2)
    image = np.rint(image + rng.normal(0, 3, image.shape))  # noise sensor
    image = image * 1.3                                     # peregangan kontras
    return np.clip(np.rint(image), 0, 255).astype(np.uint8)
