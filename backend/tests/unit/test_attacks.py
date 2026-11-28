import io

import numpy as np
import pytest
from PIL import Image

from app.analysis.attacks import bit_error_rate, crop, gaussian_noise, jpeg_compress
from app.analysis.quality import mse
from app.stego.image_io import load_channels


def to_png(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(array).save(buffer, format="PNG")
    return buffer.getvalue()


def to_array(png: bytes) -> np.ndarray:
    channels, shape = load_channels(png)
    return channels.reshape(shape)


@pytest.fixture
def cover_png(tiny_rgb) -> bytes:
    return to_png(tiny_rgb)


WHITE = np.full((32, 32, 3), 255, dtype=np.uint8)
BLACK = np.zeros((32, 32, 3), dtype=np.uint8)


class TestJpegCompress:
    def test_hasil_png_dengan_ukuran_sama(self, cover_png, tiny_rgb):
        assert to_array(jpeg_compress(cover_png)).shape == tiny_rgb.shape

    def test_nilai_piksel_berubah(self, cover_png, tiny_rgb):
        assert mse(to_array(jpeg_compress(cover_png, 95)), tiny_rgb) > 0

    def test_kualitas_rendah_lebih_merusak(self, cover_png, tiny_rgb):
        q95 = mse(to_array(jpeg_compress(cover_png, 95)), tiny_rgb)
        q50 = mse(to_array(jpeg_compress(cover_png, 50)), tiny_rgb)

        assert q50 > q95

    @pytest.mark.parametrize("quality", [0, 101])
    def test_kualitas_di_luar_rentang_ditolak(self, cover_png, quality):
        with pytest.raises(ValueError):
            jpeg_compress(cover_png, quality)


class TestGaussianNoise:
    def test_deterministik_untuk_seed_sama(self, cover_png):
        assert gaussian_noise(cover_png, 1.0, seed=7) == gaussian_noise(cover_png, 1.0, seed=7)

    def test_seed_berbeda_menghasilkan_noise_berbeda(self, cover_png):
        assert gaussian_noise(cover_png, 1.0, seed=1) != gaussian_noise(cover_png, 1.0, seed=2)

    def test_sigma_satu_mengubah_nilai_sedikit(self, cover_png, tiny_rgb):
        noisy = to_array(gaussian_noise(cover_png, 1.0))
        diff = np.abs(noisy.astype(int) - tiny_rgb)

        assert 0 < diff.mean() < 1.5
        assert diff.max() <= 6

    @pytest.mark.parametrize("array", [WHITE, BLACK], ids=["putih-255", "hitam-0"])
    def test_nilai_dipotong_ke_rentang_tanpa_membungkus(self, array):
        noisy = to_array(gaussian_noise(to_png(array), 3.0))

        assert np.all(np.abs(noisy.astype(int) - array) <= 15)

    @pytest.mark.parametrize("sigma", [0.0, -1.0])
    def test_sigma_tidak_positif_ditolak(self, cover_png, sigma):
        with pytest.raises(ValueError):
            gaussian_noise(cover_png, sigma)


class TestCrop:
    def test_sepuluh_persen_baris_bawah_dibuang(self, cover_png):
        assert to_array(crop(cover_png, 0.10)).shape == (29, 32, 3)  # 32 - int(3,2)

    def test_baris_atas_termasuk_region_header_tetap_utuh(self, cover_png, tiny_rgb):
        cropped = to_array(crop(cover_png, 0.10))

        assert np.array_equal(cropped, tiny_rgb[:29])

    @pytest.mark.parametrize("ratio", [0.0, 1.0, -0.1])
    def test_rasio_di_luar_rentang_ditolak(self, cover_png, ratio):
        with pytest.raises(ValueError):
            crop(cover_png, ratio)


class TestBitErrorRate:
    @pytest.mark.parametrize(
        "original, recovered, expected",
        [
            ([1, 0, 1, 1], [1, 0, 1, 1], 0.0),
            ([1, 0, 1, 1], [1, 1, 1, 0], 0.5),
            ([0, 0, 0, 0], [1, 1, 1, 1], 1.0),
        ],
        ids=["identik", "setengah-salah", "semua-salah"],
    )
    def test_proporsi_bit_berbeda(self, original, recovered, expected):
        result = bit_error_rate(
            np.array(original, dtype=np.uint8), np.array(recovered, dtype=np.uint8)
        )

        assert result == expected

    @pytest.mark.parametrize(
        "original, recovered",
        [([1, 0, 1], [1, 0]), ([], [])],
        ids=["panjang-berbeda", "kosong"],
    )
    def test_input_tidak_valid_ditolak(self, original, recovered):
        with pytest.raises(ValueError):
            bit_error_rate(
                np.array(original, dtype=np.uint8), np.array(recovered, dtype=np.uint8)
            )