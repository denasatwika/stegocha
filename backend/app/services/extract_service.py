"""Alur extract-then-decrypt (sisi penerima).

1. Baca header dari 384 kanal pertama -> pk_E, nonce, panjang.
2. ss = X25519(sk_R, pk_E) -> HKDF -> k_enc, k_pos.
3. Bangkitkan ulang posisi dari k_pos, ambil ciphertext || tag.
4. Verifikasi tag dengan aad=header, lalu dekripsi.
"""

from typing import Literal

Method = Literal["lsbmr", "lsb"]


def extract_message(stego: bytes, sk_r: bytes, method: Method = "lsbmr") -> str:
    """Ekstrak dan dekripsi pesan.

    Raises:
        app.crypto.aead.AuthenticationError: kunci salah, stego atau header diubah.
        ValueError: panjang di header tidak masuk akal (melebihi kapasitas).
    """
    raise NotImplementedError  # Tahap 9
