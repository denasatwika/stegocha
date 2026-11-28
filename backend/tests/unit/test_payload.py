import numpy as np
import pytest

from app.stego.payload import bits_to_bytes, bytes_to_bits


class TestBytesToBits:
    def test_satu_byte_menjadi_delapan_bit_msb_lebih_dulu(self):
        bits = bytes_to_bits(b"\xa5")  # 1010 0101

        assert bits.tolist() == [1, 0, 1, 0, 0, 1, 0, 1]

    def test_hasil_bertipe_uint8_dengan_panjang_delapan_kali_input(self):
        bits = bytes_to_bits(b"\x00\xff\x10")

        assert bits.dtype == np.uint8
        assert bits.shape == (24,)

    def test_bytes_kosong_menghasilkan_array_kosong(self):
        assert bytes_to_bits(b"").size == 0

    def test_urutan_bit_tidak_terbalik(self):
        assert bytes_to_bits(b"\x01").tolist() == [0, 0, 0, 0, 0, 0, 0, 1]


class TestBitsToBytes:
    def test_delapan_bit_menjadi_satu_byte(self):
        bits = np.array([1, 0, 1, 0, 0, 1, 0, 1], dtype=np.uint8)

        assert bits_to_bytes(bits) == b"\xa5"

    def test_jumlah_bit_bukan_kelipatan_delapan_ditolak(self):
        bits = np.array([1, 0, 1], dtype=np.uint8)

        with pytest.raises(ValueError):
            bits_to_bytes(bits)

    def test_round_trip_mengembalikan_data_asli(self):
        data = bytes(range(256)) 

        assert bits_to_bytes(bytes_to_bits(data)) == data