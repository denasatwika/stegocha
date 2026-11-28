"""Alur encrypt-then-embed (sisi pengirim).

1. Bangkitkan pasangan ephemeral (sk_E, pk_E) per pesan.
2. ss = X25519(sk_E, pk_R) -> HKDF -> k_enc, k_pos.
3. Nonce acak 12 B; header = pk_E || nonce || panjang.
4. ciphertext || tag = ChaCha20-Poly1305(k_enc, nonce, plaintext, aad=header).
5. Hapus sk_E dari memori.
6. Header -> 384 kanal pertama; badan -> posisi pseudorandom dari k_pos.
7. Simpan sebagai PNG.
"""

from dataclasses import dataclass

import numpy as np

from app.crypto.aead import encrypt, generate_nonce
from app.crypto.kdf import derive_keys, shared_secret
from app.crypto.keys import generate_keypair
from app.stego import methods
from app.stego.image_io import load_channels, save_png
from app.stego.methods import Method
from app.stego.payload import (
    HEADER_CHANNELS,
    HEADER_SIZE,
    Header,
    bytes_to_bits,
    capacity_bytes,
    pack_header,
)
from app.stego.positions import generate_positions


@dataclass(frozen=True)
class EmbedResult:
    stego_png: bytes
    payload_size: int        # header + ciphertext + tag (byte)
    capacity: int            # kapasitas pesan maksimum (byte)


def embed_message(cover: bytes, pk_r: bytes, message: str, method: Method = "lsbmr",
                  rng: np.random.Generator | None = None) -> EmbedResult:
    rng = rng if rng is not None else np.random.default_rng()

    # 1. Cover -> kanal; kapasitas dihitung dalam byte UTF-8
    channels, shape = load_channels(cover)
    plaintext = message.encode("utf-8")
    capacity = capacity_bytes(channels.size)
    if len(plaintext) > capacity:
        raise ValueError(f"pesan {len(plaintext)} byte melebihi kapasitas {capacity} byte")

    # 2. Kunci ephemeral -> ECDH -> HKDF
    sk_e, pk_e = generate_keypair()
    k_enc, k_pos = derive_keys(shared_secret(sk_e, pk_r), pk_e, pk_r)
    del sk_e  # tidak dipakai lagi; tidak pernah disimpan atau dikirim

    # 3. Header sebagai AAD, lalu enkripsi
    nonce = generate_nonce()
    header = pack_header(Header(pk_e=pk_e, nonce=nonce, length=len(plaintext)))
    sealed = encrypt(k_enc, nonce, plaintext, aad=header)

    # 4. Header -> region tetap; badan -> posisi pseudorandom
    stego = methods.embed_bits(method, channels, np.arange(HEADER_CHANNELS),
                               bytes_to_bits(header), rng)
    body_bits = bytes_to_bits(sealed)
    positions = generate_positions(k_pos, channels.size, body_bits.size, HEADER_CHANNELS)
    stego = methods.embed_bits(method, stego, positions, body_bits, rng)

    return EmbedResult(save_png(stego, shape), HEADER_SIZE + len(sealed), capacity)