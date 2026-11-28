import pytest

from app.crypto.aead import (
    NONCE_SIZE,
    TAG_SIZE,
    AuthenticationError,
    decrypt,
    encrypt,
    generate_nonce,
)

# Vektor uji RFC 8439 §2.8.2
RFC_KEY = bytes(range(0x80, 0xA0))
RFC_NONCE = bytes.fromhex("070000004041424344454647")
RFC_AAD = bytes.fromhex("50515253c0c1c2c3c4c5c6c7")
RFC_PLAINTEXT = b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it."  # salin persis dari RFC 8439 §2.8.2 (114 byte)
RFC_CIPHERTEXT = bytes.fromhex(
    "d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d6"
    "3dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b36"
    "92ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc"
    "3ff4def08e4b7a9de576d26586cec64b6116"
)
RFC_TAG = bytes.fromhex("1ae10b594f09e26a7e902ecbd0600691")
SEALED = RFC_CIPHERTEXT + RFC_TAG


def flip_bit(data: bytes, index: int) -> bytes:
    """Balik bit terendah pada byte ke-index (simulasi manipulasi 1 bit)."""
    tampered = bytearray(data)
    tampered[index] ^= 0x01
    return bytes(tampered)


def test_plaintext_rfc_tersalin_lengkap():
    assert len(RFC_PLAINTEXT) == 114


class TestGenerateNonce:
    def test_panjang_12_byte(self):
        assert len(generate_nonce()) == NONCE_SIZE == 12

    def test_setiap_panggilan_berbeda(self):
        assert generate_nonce() != generate_nonce()


class TestEncrypt:
    def test_sesuai_vektor_uji_rfc8439(self):
        assert encrypt(RFC_KEY, RFC_NONCE, RFC_PLAINTEXT, RFC_AAD) == SEALED

    def test_panjang_output_plaintext_ditambah_tag(self):
        assert len(encrypt(RFC_KEY, RFC_NONCE, b"halo", RFC_AAD)) == 4 + TAG_SIZE


class TestDecrypt:
    def test_sesuai_vektor_uji_rfc8439(self):
        assert decrypt(RFC_KEY, RFC_NONCE, SEALED, RFC_AAD) == RFC_PLAINTEXT

    def test_pesan_kosong_round_trip(self):
        sealed = encrypt(RFC_KEY, RFC_NONCE, b"", RFC_AAD)

        assert decrypt(RFC_KEY, RFC_NONCE, sealed, RFC_AAD) == b""


class TestDecryptMenolakManipulasi:
    @pytest.mark.parametrize(
        "key, nonce, sealed, aad",
        [
            (flip_bit(RFC_KEY, 0), RFC_NONCE, SEALED, RFC_AAD),
            (RFC_KEY, flip_bit(RFC_NONCE, 0), SEALED, RFC_AAD),
            (RFC_KEY, RFC_NONCE, flip_bit(SEALED, 0), RFC_AAD),
            (RFC_KEY, RFC_NONCE, flip_bit(SEALED, len(SEALED) - 1), RFC_AAD),
            (RFC_KEY, RFC_NONCE, SEALED, flip_bit(RFC_AAD, 0)),
            (RFC_KEY, RFC_NONCE, SEALED[:10], RFC_AAD),
        ],
        ids=[
            "kunci-salah",
            "nonce-diubah",
            "bit-ciphertext-dibalik",
            "bit-tag-dibalik",
            "header-aad-diubah",
            "terlalu-pendek",
        ],
    )
    def test_ditolak_dengan_authentication_error(self, key, nonce, sealed, aad):
        with pytest.raises(AuthenticationError):
            decrypt(key, nonce, sealed, aad)


class TestValidasiUkuran:
    def test_kunci_bukan_32_byte_ditolak(self):
        with pytest.raises(ValueError):
            encrypt(bytes(31), RFC_NONCE, b"x", RFC_AAD)

    def test_nonce_bukan_12_byte_ditolak(self):
        with pytest.raises(ValueError):
            encrypt(RFC_KEY, bytes(11), b"x", RFC_AAD)