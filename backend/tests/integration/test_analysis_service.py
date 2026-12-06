import io

import numpy as np
import pytest
from PIL import Image

from app.crypto.keys import generate_keypair
from app.services.analysis_service import crypto_report, robustness_report, steganalysis_report
from app.services.embed_service import embed_message
from app.services.extract_service import locate_payload
from app.stego import methods
from app.stego.image_io import load_channels
from app.stego.payload import HEADER_CHANNELS, bits_to_bytes, unpack_header

METHODS = ["lsbmr", "lsb"]
MESSAGE = "Rapat dipindah ke Gedung BF lantai 3, pukul 10.00 WITA."


@pytest.fixture
def receiver():
    return generate_keypair()


@pytest.fixture
def make_stego(tiny_rgb, receiver, rng):
    buffer = io.BytesIO()
    Image.fromarray(tiny_rgb).save(buffer, format="PNG")
    cover = buffer.getvalue()

    def _make(method: str) -> bytes:
        return embed_message(cover, receiver[1], MESSAGE, method, rng).stego_png

    return _make


@pytest.mark.parametrize("method", METHODS)
class TestLocatePayload:
    def test_posisi_mencakup_header_dan_badan(self, make_stego, receiver, method):
        channels, _ = load_channels(make_stego(method))

        layout = locate_payload(channels, receiver[0], method)

        assert len(layout.positions) == (48 + len(MESSAGE.encode()) + 16) * 8
        assert np.array_equal(layout.positions[:HEADER_CHANNELS], np.arange(HEADER_CHANNELS))
        assert len(set(layout.positions.tolist())) == len(layout.positions)

    def test_bit_di_posisi_header_membentuk_header_yang_sah(self, make_stego, receiver, method):
        channels, _ = load_channels(make_stego(method))
        layout = locate_payload(channels, receiver[0], method)

        bits = methods.extract_bits(method, channels, layout.positions[:HEADER_CHANNELS])

        assert unpack_header(bits_to_bytes(bits)).length == len(MESSAGE.encode())


@pytest.mark.parametrize("method", METHODS)
class TestRobustnessReport:
    def test_urutan_dan_nama_serangan(self, make_stego, receiver, method):
        report = robustness_report(make_stego(method), receiver[0], method)

        assert [r["attack"] for r in report] == [
            "tanpa_serangan", "jpeg_q95", "noise_sigma_1", "crop_10_persen",
        ]

    def test_tanpa_serangan_utuh_dan_serangan_lain_gagal(self, make_stego, receiver, method):
        report = {r["attack"]: r for r in robustness_report(make_stego(method), receiver[0], method)}

        assert report["tanpa_serangan"] == {"attack": "tanpa_serangan", "ber": 0.0, "recovered": True}
        for name in ("jpeg_q95", "noise_sigma_1", "crop_10_persen"):
            assert report[name]["recovered"] is False
            assert 0 < report[name]["ber"] <= 1


@pytest.mark.parametrize("method", METHODS)
def test_skenario_kriptografi_sesuai_harapan(make_stego, receiver, method):
    report = crypto_report(make_stego(method), receiver[0], method)

    assert [r["scenario"] for r in report] == [
        "kunci_benar", "kunci_salah", "bit_ciphertext_dibalik", "nonce_header_diubah", "kirim_ulang",
    ]
    assert all(r["status"] == r["expected"] for r in report)


def test_laporan_butuh_kunci_yang_benar(make_stego):
    stego = make_stego("lsbmr")
    sk_lain, _ = generate_keypair()

    with pytest.raises(ValueError):
        robustness_report(stego, sk_lain, "lsbmr")
    with pytest.raises(ValueError):
        crypto_report(stego, sk_lain, "lsbmr")


def test_steganalisis_mengembalikan_dua_nilai_dalam_rentang(make_stego):
    report = steganalysis_report(make_stego("lsbmr"))

    assert set(report) == {"chi_square_pvalue", "rs_estimate"}
    assert all(0.0 <= value <= 1.0 for value in report.values())