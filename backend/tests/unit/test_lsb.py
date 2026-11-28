import numpy as np
import pytest

from app.stego.lsb import embed_bits, extract_bits


def u8(*values: int) -> np.ndarray:
    return np.array(values, dtype=np.uint8)


ALL_VALUES = np.arange(256, dtype=np.uint8)  # setiap kemungkinan nilai kanal
EVERY_POSITION = np.arange(256)


class TestEmbedBits:
    def test_lsb_diganti_sesuai_bit(self):
        stego = embed_bits(u8(10, 11, 12, 13), np.arange(4), u8(1, 1, 0, 0))

        assert stego.tolist() == [11, 11, 12, 12]

    def test_input_tidak_diubah(self):
        cover = u8(10, 11, 12, 13)

        embed_bits(cover, np.arange(4), u8(1, 1, 1, 1))

        assert cover.tolist() == [10, 11, 12, 13]

    def test_hanya_posisi_terpilih_yang_berubah(self):
        stego = embed_bits(u8(10, 10, 10, 10), np.array([1, 3]), u8(1, 1))

        assert stego.tolist() == [10, 11, 10, 11]

    def test_tipe_tetap_uint8(self):
        stego = embed_bits(u8(255, 0), np.arange(2), u8(0, 1))

        assert stego.dtype == np.uint8
        assert stego.tolist() == [254, 1]

    @pytest.mark.parametrize("bit", [0, 1])
    def test_tujuh_bit_atas_tidak_pernah_berubah(self, bit):
        stego = embed_bits(ALL_VALUES, EVERY_POSITION, np.full(256, bit, dtype=np.uint8))

        assert np.array_equal(stego >> 1, ALL_VALUES >> 1)

    def test_jumlah_posisi_dan_bit_berbeda_ditolak(self):
        with pytest.raises(ValueError):
            embed_bits(u8(1, 2, 3), np.arange(3), u8(1, 0))


class TestExtractBits:
    def test_membaca_lsb_pada_posisi(self):
        assert extract_bits(u8(10, 11, 12, 13), np.array([3, 0, 1])).tolist() == [1, 0, 1]

    def test_round_trip(self, tiny_rgb, rng):
        cover = tiny_rgb.reshape(-1)
        positions = rng.choice(cover.size, size=500, replace=False)
        bits = rng.integers(0, 2, size=500, dtype=np.uint8)

        stego = embed_bits(cover, positions, bits)

        assert np.array_equal(extract_bits(stego, positions), bits)


class TestKarakteristikLsbReplacement:
    def test_nilai_genap_hanya_naik_dan_ganjil_hanya_turun(self):
        ones = embed_bits(ALL_VALUES, EVERY_POSITION, np.ones(256, dtype=np.uint8))
        zeros = embed_bits(ALL_VALUES, EVERY_POSITION, np.zeros(256, dtype=np.uint8))
        diff_ones = ones.astype(int) - ALL_VALUES
        diff_zeros = zeros.astype(int) - ALL_VALUES

        even = ALL_VALUES % 2 == 0
        assert set(diff_ones[even]) == {1} and set(diff_zeros[even]) == {0}
        assert set(diff_ones[~even]) == {0} and set(diff_zeros[~even]) == {-1}

    def test_rata_rata_setengah_perubahan_per_bit(self, rng):
        cover = rng.integers(0, 256, size=20_000, dtype=np.uint8)
        bits = rng.integers(0, 2, size=20_000, dtype=np.uint8)

        stego = embed_bits(cover, np.arange(cover.size), bits)
        change_rate = np.mean(stego != cover)

        assert 0.48 <= change_rate <= 0.52