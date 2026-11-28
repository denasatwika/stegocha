"""Alur extract-then-decrypt (sisi penerima).

1. Baca header dari 384 kanal pertama -> pk_E, nonce, panjang.
2. ss = X25519(sk_R, pk_E) -> HKDF -> k_enc, k_pos.
3. Bangkitkan ulang posisi dari k_pos, ambil ciphertext || tag.
4. Verifikasi tag dengan aad=header, lalu dekripsi.
"""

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
    bits_to_bytes,
    capacity_bytes,
    unpack_header,
)
from app.stego.positions import generate_positions


def extract_message(stego: bytes, sk_r: bytes, method: Method = "lsbmr") -> str:
    channels, _ = load_channels(stego)
    if channels.size < HEADER_CHANNELS:
        raise ValueError("citra terlalu kecil untuk memuat header")

    # 1. Header dari region tetap
    header_raw = bits_to_bytes(
        methods.extract_bits(method, channels, np.arange(HEADER_CHANNELS))
    )
    header = unpack_header(header_raw)
    if header.length > capacity_bytes(channels.size):
        raise ValueError(f"panjang di header ({header.length} byte) melebihi kapasitas citra")

    # 2. Kunci sisi penerima; pk_R dihitung dari sk_R untuk salt HKDF
    pk_r = public_from_secret(sk_r)
    k_enc, k_pos = derive_keys(shared_secret(sk_r, header.pk_e), header.pk_e, pk_r)

    # 3. Ambil ciphertext + tag dari posisi pseudorandom
    n_bits = (header.length + TAG_SIZE) * 8
    positions = generate_positions(k_pos, channels.size, n_bits, HEADER_CHANNELS)
    sealed = bits_to_bytes(methods.extract_bits(method, channels, positions))

    # 4. Verifikasi tag (AAD = header persis seperti terbaca) lalu dekripsi
    return decrypt(k_enc, header.nonce, sealed, aad=header_raw).decode("utf-8")