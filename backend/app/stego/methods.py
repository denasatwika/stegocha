"""Pemilih metode penyisipan: satu pintu untuk LSB replacement dan LSBMR."""

from typing import Literal

import numpy as np

from app.stego import lsb, lsbmr

Method = Literal["lsbmr", "lsb"]
METHODS = ("lsbmr", "lsb")


def _check(method: str) -> None:
    if method not in METHODS:
        raise ValueError(f"metode tidak dikenal: {method!r}; pilih salah satu dari {METHODS}")


def embed_bits(method: Method, channels: np.ndarray, positions: np.ndarray,
               bits: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    _check(method)
    if method == "lsbmr":
        return lsbmr.embed_bits(channels, positions, bits, rng)
    return lsb.embed_bits(channels, positions, bits)


def extract_bits(method: Method, channels: np.ndarray, positions: np.ndarray) -> np.ndarray:
    _check(method)
    if method == "lsbmr":
        return lsbmr.extract_bits(channels, positions)
    return lsb.extract_bits(channels, positions)