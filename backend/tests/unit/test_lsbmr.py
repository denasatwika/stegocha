import itertools

import numpy as np
import pytest

from app.stego.lsbmr import embed_bits, embed_pair, extract_bits, f

EDGES = [0, 1, 2, 127, 128, 253, 254, 255]  # nilai batas dan tengah


def u8(*values: int) -> np.ndarray:
    return np.array(values, dtype=np.uint8)


class TestFungsiF:
    def test_contoh_dari_slide(self):
        assert f(99, 151) == 0
        assert f(100, 151) == 1

    def test_geser_x1_ke_atas_atau_bawah_selalu_memberi_f_berbeda(self):
        for x1 in range(1, 255):
            for x2 in range(256):
                assert f(x1 - 1, x2) != f(x1 + 1, x2)


class TestEmbedPair:
    def test_contoh_dari_slide(self, rng):
        assert embed_pair(100, 151, 1, 0, rng) == (99, 151)

    def test_tanpa_perubahan_bila_kedua_bit_sudah_cocok(self, rng):
        assert embed_pair(100, 151, 0, 1, rng) == (100, 151)

    def test_hanya_x2_berubah_bila_m1_cocok_tetapi_m2_tidak(self, rng):
        assert embed_pair(100, 151, 0, 0, rng) in {(100, 150), (100, 152)}

    @pytest.mark.parametrize(
        "x1, x2, m1, m2, expected",
        [
            (0, 10, 1, 1, {(1, 9), (1, 11)}),
            (255, 10, 0, 0, {(254, 9), (254, 11)}),
            (100, 255, 0, 0, {(100, 254)}),
            (100, 0, 0, 1, {(100, 1)}),
        ],
        ids=["x1-di-0", "x1-di-255", "x2-di-255", "x2-di-0"],
    )
    def test_nilai_saturasi_tidak_keluar_rentang(self, x1, x2, m1, m2, expected, rng):
        assert embed_pair(x1, x2, m1, m2, rng) in expected

    def test_semua_kombinasi_nilai_batas(self, rng):
        for x1, x2, m1, m2 in itertools.product(EDGES, EDGES, (0, 1), (0, 1)):
            y1, y2 = embed_pair(x1, x2, m1, m2, rng)

            assert 0 <= y1 <= 255 and 0 <= y2 <= 255
            assert abs(y1 - x1) <= 1 and abs(y2 - x2) <= 1
            assert (y1 & 1, f(y1, y2)) == (m1, m2)


class TestEmbedDanExtract:
    def test_round_trip(self, tiny_rgb, rng):
        cover = tiny_rgb.reshape(-1)
        positions = rng.choice(cover.size, size=1000, replace=False)
        bits = rng.integers(0, 2, size=1000, dtype=np.uint8)

        stego = embed_bits(cover, positions, bits, rng)

        assert np.array_equal(extract_bits(stego, positions), bits)

    def test_input_tidak_diubah_dan_tipe_tetap_uint8(self, rng):
        cover = u8(0, 255, 100, 151)

        stego = embed_bits(cover, np.arange(4), u8(1, 1, 1, 0), rng)

        assert cover.tolist() == [0, 255, 100, 151]
        assert stego.dtype == np.uint8

    def test_array_uint8_di_batas_rentang(self, rng):
        cover = u8(0, 10, 255, 10)
        bits = u8(1, 1, 0, 0)

        stego = embed_bits(cover, np.arange(4), bits, rng)

        assert np.array_equal(extract_bits(stego, np.arange(4)), bits)
        assert np.all(np.abs(stego.astype(int) - cover) <= 1)

    @pytest.mark.parametrize(
        "positions, bits",
        [(np.arange(4), u8(1, 0, 1)), (np.arange(3), u8(1, 0, 1))],
        ids=["jumlah-berbeda", "bit-ganjil"],
    )
    def test_input_tidak_valid_ditolak(self, positions, bits, rng):
        with pytest.raises(ValueError):
            embed_bits(u8(1, 2, 3, 4), positions, bits, rng)


class TestKarakteristikLsbmr:
    def test_rata_rata_0_375_perubahan_per_bit(self, rng):
        cover = rng.integers(0, 256, size=20_000, dtype=np.uint8)
        bits = rng.integers(0, 2, size=20_000, dtype=np.uint8)

        stego = embed_bits(cover, np.arange(cover.size), bits, rng)
        change_rate = np.sum(stego != cover) / bits.size

        assert 0.36 <= change_rate <= 0.39

    def test_tidak_terkunci_pada_pasangan_nilai(self, rng):
        cover = rng.integers(0, 256, size=20_000, dtype=np.uint8)
        bits = rng.integers(0, 2, size=20_000, dtype=np.uint8)

        diff = embed_bits(cover, np.arange(cover.size), bits, rng).astype(int) - cover
        even = cover % 2 == 0

        assert np.any(diff[even] == -1)   # genap bisa turun
        assert np.any(diff[~even] == +1)  # ganjil bisa naik