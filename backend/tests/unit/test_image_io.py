import io

import numpy as np
import pytest
from PIL import Image

from app.stego.image_io import load_channels, save_png


def encode(image: Image.Image, fmt: str) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    return buffer.getvalue()

TWO_PIXELS = np.array([[[10, 20, 30], [40, 50, 60]]], dtype=np.uint8)


class TestLoadChannels:
    def test_png_rgb_menjadi_array_1d_uint8(self, tiny_rgb):
        channels, shape = load_channels(encode(Image.fromarray(tiny_rgb), "PNG"))

        assert shape == (32, 32, 3)
        assert channels.dtype == np.uint8
        assert channels.shape == (32 * 32 * 3,)

    @pytest.mark.parametrize("fmt", ["PNG", "BMP"])
    def test_urutan_kanal_r_g_b_per_piksel(self, fmt):
        channels, _ = load_channels(encode(Image.fromarray(TWO_PIXELS), fmt))

        assert channels.tolist() == [10, 20, 30, 40, 50, 60]

    def test_grayscale_dikonversi_ke_rgb(self):
        channels, shape = load_channels(encode(Image.new("L", (2, 2), 77), "PNG"))

        assert shape == (2, 2, 3)
        assert set(channels.tolist()) == {77}

    def test_hasil_bisa_diubah(self, tiny_rgb):
        channels, _ = load_channels(encode(Image.fromarray(tiny_rgb), "PNG"))

        channels[0] ^= 1  

    @pytest.mark.parametrize(
        "data",
        [
            encode(Image.fromarray(TWO_PIXELS), "JPEG"),
            encode(Image.new("RGBA", (2, 2), (1, 2, 3, 4)), "PNG"),
            b"bukan gambar",
        ],
        ids=["jpeg-lossy", "rgba", "bukan-citra"],
    )
    def test_input_tidak_didukung_ditolak(self, data):
        with pytest.raises(ValueError):
            load_channels(data)


class TestSavePng:
    def test_round_trip_tanpa_perubahan_piksel(self, tiny_rgb):
        original = tiny_rgb.reshape(-1)

        channels, shape = load_channels(save_png(original, tiny_rgb.shape))

        assert shape == tiny_rgb.shape
        assert np.array_equal(channels, original)

    def test_hasil_berformat_png(self, tiny_rgb):
        png = save_png(tiny_rgb.reshape(-1), tiny_rgb.shape)

        assert Image.open(io.BytesIO(png)).format == "PNG"

    def test_jumlah_kanal_tidak_cocok_dengan_shape_ditolak(self):
        with pytest.raises(ValueError):
            save_png(np.zeros(10, dtype=np.uint8), (2, 2, 3))

    def test_tipe_selain_uint8_ditolak(self):
        with pytest.raises(ValueError):
            save_png(np.full(12, 256, dtype=np.int16), (2, 2, 3))