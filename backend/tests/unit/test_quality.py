import math

import numpy as np
import pytest

from app.analysis.quality import mse, psnr, ssim


def u8(*values: int) -> np.ndarray:
    return np.array(values, dtype=np.uint8)


class TestMse:
    def test_citra_identik_bernilai_nol(self, tiny_rgb):
        assert mse(tiny_rgb, tiny_rgb) == 0.0

    def test_contoh_hitung_manual(self):
        # selisih 1, 0, 2, 0 -> kuadrat 1, 0, 4, 0 -> rata-rata 1,25
        assert mse(u8(10, 20, 30, 40), u8(11, 20, 28, 40)) == pytest.approx(1.25)

    def test_selisih_besar_tidak_membungkus_uint8(self):
        # 20^2 = 400; dengan aritmetika uint8 hasilnya 400 mod 256 = 144
        assert mse(u8(0), u8(20)) == 400.0

    @pytest.mark.parametrize(
        "other",
        [np.zeros(1, dtype=np.uint8), np.zeros(3, dtype=np.uint8)],
        ids=["bisa-broadcast", "tidak-bisa-broadcast"],
    )
    def test_shape_berbeda_ditolak(self, other):
        with pytest.raises(ValueError):
            mse(np.zeros(4, dtype=np.uint8), other)


class TestPsnr:
    def test_citra_identik_tak_hingga(self, tiny_rgb):
        assert psnr(tiny_rgb, tiny_rgb) == math.inf

    def test_mse_satu(self):
        # 10 * log10(255^2 / 1) = 48,13 dB
        assert psnr(u8(0, 0, 0, 0), u8(1, 1, 1, 1)) == pytest.approx(48.13, abs=0.01)

    def test_contoh_hitung_manual(self):
        # 10 * log10(255^2 / 1,25) = 47,16 dB
        assert psnr(u8(10, 20, 30, 40), u8(11, 20, 28, 40)) == pytest.approx(47.16, abs=0.01)


class TestSsim:
    def test_citra_identik_bernilai_satu(self, tiny_rgb):
        assert ssim(tiny_rgb, tiny_rgb) == pytest.approx(1.0)

    def test_perubahan_lsb_menurunkan_sedikit(self, tiny_rgb):
        stego = tiny_rgb ^ 1  # semua kanal berubah tepat 1 tingkat

        assert 0.99 < ssim(tiny_rgb, stego) < 1.0

    def test_input_satu_dimensi_ditolak(self):
        with pytest.raises(ValueError):
            ssim(np.zeros(12, dtype=np.uint8), np.zeros(12, dtype=np.uint8))