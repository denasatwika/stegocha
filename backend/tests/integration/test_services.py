import io

import numpy as np
import pytest
from PIL import Image

from app.crypto.aead import AuthenticationError
from app.crypto.keys import generate_keypair
from app.services.embed_service import embed_message
from app.services.extract_service import extract_message
from app.stego.image_io import load_channels, save_png

METHODS = ["lsbmr", "lsb"]
CAPACITY_TINY = 320  # capacity_bytes(32 * 32 * 3)


@pytest.fixture
def cover_png(tiny_rgb) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(tiny_rgb).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def receiver():
    """Pasangan kunci penerima: (sk_R, pk_R)."""
    return generate_keypair()


def flip_lsb(png: bytes, indices) -> bytes:
    """Simulasi manipulasi: balik LSB kanal-kanal tertentu pada stego."""
    channels, shape = load_channels(png)
    channels[indices] ^= 1
    return save_png(channels, shape)


class TestRoundTrip:
    @pytest.mark.parametrize("method", METHODS)
    @pytest.mark.parametrize(
        "message",
        ["Rapat dipindah ke Gedung BF lantai 3, pukul 10.00 WITA.", "Kunci 🔐 — café", ""],
        ids=["teks-biasa", "unicode", "kosong"],
    )
    def test_pesan_kembali_utuh(self, cover_png, receiver, method, message, rng):
        sk_r, pk_r = receiver

        result = embed_message(cover_png, pk_r, message, method, rng)

        assert extract_message(result.stego_png, sk_r, method) == message

    def test_informasi_ukuran_payload_dan_kapasitas(self, cover_png, receiver, rng):
        result = embed_message(cover_png, receiver[1], "halo", "lsbmr", rng)

        assert result.payload_size == 48 + 4 + 16
        assert result.capacity == CAPACITY_TINY

    def test_pesan_tepat_sebesar_kapasitas_berhasil(self, cover_png, receiver, rng):
        sk_r, pk_r = receiver
        message = "a" * CAPACITY_TINY

        result = embed_message(cover_png, pk_r, message, "lsbmr", rng)

        assert extract_message(result.stego_png, sk_r, "lsbmr") == message

    def test_pesan_melebihi_kapasitas_ditolak(self, cover_png, receiver, rng):
        with pytest.raises(ValueError):
            embed_message(cover_png, receiver[1], "a" * (CAPACITY_TINY + 1), "lsbmr", rng)

    def test_metode_tidak_dikenal_ditolak(self, cover_png, receiver, rng):
        with pytest.raises(ValueError):
            embed_message(cover_png, receiver[1], "halo", "dct", rng)


@pytest.mark.parametrize("method", METHODS)
class TestPenolakan:
    MESSAGE = "Rapat dipindah ke Gedung BF lantai 3, pukul 10.00 WITA."

    def test_kunci_salah_ditolak(self, cover_png, receiver, method, rng):
        stego = embed_message(cover_png, receiver[1], self.MESSAGE, method, rng).stego_png
        sk_lain, _ = generate_keypair()

        with pytest.raises(AuthenticationError):
            extract_message(stego, sk_lain, method)

    def test_badan_pesan_dimanipulasi_ditolak(self, cover_png, receiver, method, rng):
        stego = embed_message(cover_png, receiver[1], self.MESSAGE, method, rng).stego_png
        tampered = flip_lsb(stego, np.arange(384, 32 * 32 * 3))

        with pytest.raises(AuthenticationError):
            extract_message(tampered, receiver[0], method)

    def test_nonce_di_header_dimanipulasi_ditolak(self, cover_png, receiver, method, rng):
        stego = embed_message(cover_png, receiver[1], self.MESSAGE, method, rng).stego_png
        tampered = flip_lsb(stego, [300])  # bit ke-300 berada di field nonce (bit 256–351)

        with pytest.raises(AuthenticationError):
            extract_message(tampered, receiver[0], method)

    def test_field_panjang_tidak_masuk_akal_ditolak(self, cover_png, receiver, method, rng):
        stego = embed_message(cover_png, receiver[1], self.MESSAGE, method, rng).stego_png
        tampered = flip_lsb(stego, [352])  # MSB field panjang → panjang + 2**31

        with pytest.raises(ValueError):
            extract_message(tampered, receiver[0], method)


class TestSifatProtokol:
    def test_pesan_sama_menghasilkan_stego_berbeda(self, cover_png, receiver, rng):
        a = embed_message(cover_png, receiver[1], "halo", "lsbmr", rng).stego_png
        b = embed_message(cover_png, receiver[1], "halo", "lsbmr", rng).stego_png

        assert a != b

    def test_stego_yang_sama_bisa_diekstrak_ulang(self, cover_png, receiver, rng):
        # Batasan yang terdokumentasi: replay tidak terdeteksi
        sk_r, pk_r = receiver
        stego = embed_message(cover_png, pk_r, "halo", "lsbmr", rng).stego_png

        assert extract_message(stego, sk_r, "lsbmr") == extract_message(stego, sk_r, "lsbmr")