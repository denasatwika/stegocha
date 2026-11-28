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
from typing import Literal

Method = Literal["lsbmr", "lsb"]


@dataclass(frozen=True)
class EmbedResult:
    stego_png: bytes
    payload_size: int        # header + ciphertext + tag (byte)
    capacity: int            # kapasitas maksimum (byte)


def embed_message(cover: bytes, pk_r: bytes, message: str, method: Method = "lsbmr") -> EmbedResult:
    """Enkripsi lalu sisipkan pesan ke cover.

    Raise ValueError bila pesan melebihi kapasitas atau cover tidak valid.
    """
    raise NotImplementedError  # Tahap 9
