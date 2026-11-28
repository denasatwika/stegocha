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
