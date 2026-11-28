import numpy as np
import pytest

from app.stego.payload import (
    HEADER_SIZE,
    Header,
    bits_to_bytes,
    bytes_to_bits,
    pack_header,
    unpack_header,
)

PK_E = bytes(range(32))     
NONCE = bytes([0xAA] * 12)


class TestPackHeader:
    def test_ukuran_header_selalu_48_byte(self):
        raw = pack_header(Header(pk_e=PK_E, nonce=NONCE, length=55))

        assert len(raw) == HEADER_SIZE == 48

    def test_susunan_field_pk_e_lalu_nonce(self):
        raw = pack_header(Header(pk_e=PK_E, nonce=NONCE, length=55))

        assert raw[0:32] == PK_E
        assert raw[32:44] == NONCE

    def test_panjang_ditulis_big_endian_empat_byte(self):
        raw = pack_header(Header(pk_e=PK_E, nonce=NONCE, length=0x01020304))

        assert raw[44:48] == b"\x01\x02\x03\x04"

    @pytest.mark.parametrize(
        "pk_e, nonce",
        [
            (bytes(31), NONCE),  
            (bytes(33), NONCE),   
            (PK_E, bytes(11)),   
            (PK_E, bytes(13)),    
        ],
    )
    def test_ukuran_pk_e_atau_nonce_salah_ditolak(self, pk_e, nonce):
        with pytest.raises(ValueError):
            pack_header(Header(pk_e=pk_e, nonce=nonce, length=55))

    @pytest.mark.parametrize("length", [-1, 2**32])
    def test_panjang_di_luar_rentang_uint32_ditolak(self, length):
        with pytest.raises(ValueError):
            pack_header(Header(pk_e=PK_E, nonce=NONCE, length=length))


class TestUnpackHeader:
    def test_round_trip_mengembalikan_header_yang_sama(self):
        header = Header(pk_e=PK_E, nonce=NONCE, length=55)

        assert unpack_header(pack_header(header)) == header

    @pytest.mark.parametrize("size", [0, 47, 49])
    def test_ukuran_raw_bukan_48_byte_ditolak(self, size):
        with pytest.raises(ValueError):
            unpack_header(bytes(size))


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