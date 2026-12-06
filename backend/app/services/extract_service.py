"""Alur extract-then-decrypt (sisi penerima).

1. Baca header dari 384 kanal pertama -> pk_E, nonce, panjang.
2. ss = X25519(sk_R, pk_E) -> HKDF -> k_enc, k_pos.
3. Bangkitkan ulang posisi dari k_pos, ambil ciphertext || tag.
4. Verifikasi tag dengan aad=header, lalu dekripsi.
"""

from dataclasses import dataclass

import numpy as np

from app.crypto.aead import decrypt
from app.crypto.kdf import derive_keys, shared_secret
from app.crypto.keys import public_from_secret
from app.stego import methods
from app.stego.image_io import load_channels
from app.stego.methods import Method
from app.stego.payload import (
    HEADER_CHANNELS,
    TAG_SIZE,
    Header,
    bits_to_bytes,
    capacity_bytes,
    unpack_header,
)
from app.stego.positions import generate_positions


@dataclass(frozen=True)
class PayloadLayout:
    header_raw: bytes
    header: Header
    k_enc: bytes
    positions: np.ndarray


def locate_payload(channels: np.ndarray, sk_r: bytes, method: Method = "lsbmr") -> PayloadLayout:
    if channels.size < HEADER_CHANNELS:
        raise ValueError("citra terlalu kecil untuk memuat header")
    header_raw = bits_to_bytes(methods.extract_bits(method, channels, np.arange(HEADER_CHANNELS)))
    header = unpack_header(header_raw)
    if header.length > capacity_bytes(channels.size):
        raise ValueError(f"panjang di header ({header.length} byte) melebihi kapasitas citra")
    pk_r = public_from_secret(sk_r)
    k_enc, k_pos = derive_keys(shared_secret(sk_r, header.pk_e), header.pk_e, pk_r)
    body = generate_positions(k_pos, channels.size, (header.length + TAG_SIZE) * 8, HEADER_CHANNELS)
    return PayloadLayout(header_raw, header, k_enc, np.concatenate([np.arange(HEADER_CHANNELS), body]))


def extract_message(stego: bytes, sk_r: bytes, method: Method = "lsbmr") -> str:
    channels, _ = load_channels(stego)
    layout = locate_payload(channels, sk_r, method)
    body = layout.positions[HEADER_CHANNELS:]
    sealed = bits_to_bytes(methods.extract_bits(method, channels, body))
    return decrypt(layout.k_enc, layout.header.nonce, sealed, aad=layout.header_raw).decode("utf-8")