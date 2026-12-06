import numpy as np
import pytest

from app.analysis.steganalysis import chi_square_pvalue, rs_estimate
from app.stego import lsb, lsbmr


def embed(cover: np.ndarray, rate: float, method: str, rng: np.random.Generator) -> np.ndarray:
    """Sisipkan bit acak ke `rate` bagian kanal (posisi acak), kembalikan citra stego."""
    flat = cover.reshape(-1)
    n = int(flat.size * rate) // 2 * 2
    positions = rng.choice(flat.size, size=n, replace=False)
    bits = rng.integers(0, 2, size=n, dtype=np.uint8)
    if method == "lsb":
        stego = lsb.embed_bits(flat, positions, bits)
    else:
        stego = lsbmr.embed_bits(flat, positions, bits, rng)
    return stego.reshape(cover.shape)


class TestChiSquareHistogramSederhana:
    def test_pasangan_seimbang_sempurna_p_satu(self):
        channels = np.repeat(np.arange(256, dtype=np.uint8), 10)

        assert chi_square_pvalue(channels) == pytest.approx(1.0)

    def test_hanya_nilai_genap_p_nol(self):
        channels = np.repeat(np.arange(0, 256, 2, dtype=np.uint8), 10)

        assert chi_square_pvalue(channels) < 1e-6

    def test_histogram_satu_pasangan_ditolak(self):
        with pytest.raises(ValueError):
            chi_square_pvalue(np.zeros(100, dtype=np.uint8))

    def test_tipe_selain_uint8_ditolak(self):
        with pytest.raises(ValueError):
            chi_square_pvalue(np.arange(256, dtype=np.int64))


class TestChiSquarePadaStego:
    def test_cover_tidak_terdeteksi(self, natural_rgb):
        assert chi_square_pvalue(natural_rgb) < 0.01

    def test_lsb_replacement_penuh_terdeteksi(self, natural_rgb, rng):
        assert chi_square_pvalue(embed(natural_rgb, 1.0, "lsb", rng)) > 0.99

    def test_lsbmr_penuh_tidak_terdeteksi(self, natural_rgb, rng):
        assert chi_square_pvalue(embed(natural_rgb, 1.0, "lsbmr", rng)) < 0.01


class TestRsAnalysis:
    def test_cover_estimasi_mendekati_nol(self, natural_rgb):
        assert rs_estimate(natural_rgb) < 0.1

    def test_lsb_replacement_50_persen_terestimasi(self, natural_rgb, rng):
        assert 0.35 < rs_estimate(embed(natural_rgb, 0.5, "lsb", rng)) < 0.65

    def test_estimasi_lsb_naik_seiring_rasio_penyisipan(self, natural_rgb, rng):
        estimates = [rs_estimate(embed(natural_rgb, r, "lsb", rng)) for r in (0.1, 0.25, 0.5)]

        assert estimates == sorted(estimates)

    def test_lsbmr_50_persen_tidak_terestimasi(self, natural_rgb, rng):
        assert rs_estimate(embed(natural_rgb, 0.5, "lsbmr", rng)) < 0.1

    def test_input_bukan_citra_rgb_ditolak(self):
        with pytest.raises(ValueError):
            rs_estimate(np.zeros((8, 8), dtype=np.uint8))