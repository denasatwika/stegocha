"""Orkestrasi pengujian untuk layar Analisis & Pengujian."""

import numpy as np

from app.analysis.attacks import bit_error_rate, crop, gaussian_noise, jpeg_compress
from app.analysis.steganalysis import chi_square_pvalue, rs_estimate
from app.crypto.aead import AuthenticationError
from app.crypto.keys import generate_keypair
from app.services.extract_service import extract_message, locate_payload
from app.stego import methods
from app.stego.image_io import load_channels, save_png
from app.stego.methods import Method
from app.stego.payload import HEADER_CHANNELS, PK_SIZE

ATTACKS = {
    "tanpa_serangan": lambda png: png,
    "jpeg_q95": lambda png: jpeg_compress(png, 95),
    "noise_sigma_1": lambda png: gaussian_noise(png, 1.0, seed=0),
    "crop_10_persen": lambda png: crop(png, 0.10),
}
NONCE_FIRST_BIT = PK_SIZE * 8          # kanal 256: bit pertama nonce di header


def _extracts(stego: bytes, sk_r: bytes, method: Method) -> bool:
    try:
        extract_message(stego, sk_r, method)
        return True
    except (AuthenticationError, ValueError):
        return False


def _require_valid(stego: bytes, sk_r: bytes, method: Method) -> None:
    if not _extracts(stego, sk_r, method):
        raise ValueError("stego asli tidak dapat diekstrak dengan kunci dan metode ini")


def steganalysis_report(stego: bytes) -> dict:
    channels, shape = load_channels(stego)
    return {
        "chi_square_pvalue": chi_square_pvalue(channels),
        "rs_estimate": rs_estimate(channels.reshape(shape)),
    }


def _bits_after_attack(attacked: np.ndarray, positions: np.ndarray,
                       original: np.ndarray, method: Method) -> np.ndarray:
    pair_ok = (positions[0::2] < attacked.size) & (positions[1::2] < attacked.size)
    usable = np.repeat(pair_ok, 2)
    recovered = 1 - original                       # bit yang hilang dihitung salah
    recovered[usable] = methods.extract_bits(method, attacked, positions[usable])
    return recovered


def robustness_report(stego: bytes, sk_r: bytes, method: Method = "lsbmr") -> list[dict]:
    _require_valid(stego, sk_r, method)
    channels, _ = load_channels(stego)
    layout = locate_payload(channels, sk_r, method)
    original = methods.extract_bits(method, channels, layout.positions)

    report = []
    for name, attack in ATTACKS.items():
        attacked_png = attack(stego)
        attacked, _ = load_channels(attacked_png)
        recovered = _bits_after_attack(attacked, layout.positions, original, method)
        report.append({
            "attack": name,
            "ber": bit_error_rate(original, recovered),
            "recovered": _extracts(attacked_png, sk_r, method),
        })
    return report


def crypto_report(stego: bytes, sk_r: bytes, method: Method = "lsbmr") -> list[dict]:
    _require_valid(stego, sk_r, method)
    channels, shape = load_channels(stego)
    layout = locate_payload(channels, sk_r, method)
    wrong_sk, _ = generate_keypair()

    def flipped(index: int) -> bytes:
        tampered = channels.copy()
        tampered[index] ^= 1
        return save_png(tampered, shape)

    scenarios = [
        ("kunci_benar", stego, sk_r, "accepted"),
        ("kunci_salah", stego, wrong_sk, "rejected"),
        ("bit_ciphertext_dibalik", flipped(int(layout.positions[HEADER_CHANNELS])), sk_r, "rejected"),
        ("nonce_header_diubah", flipped(NONCE_FIRST_BIT), sk_r, "rejected"),
        ("kirim_ulang", stego, sk_r, "accepted"),
    ]
    return [
        {"scenario": name, "status": "accepted" if _extracts(data, key, method) else "rejected",
         "expected": expected}
        for name, data, key, expected in scenarios
    ]