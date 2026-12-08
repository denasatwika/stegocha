import csv
import io

import numpy as np
import pytest
from PIL import Image

from app.crypto.keys import generate_keypair
from bench import evaluate, random_message, summarize, to_markdown, write_csv


@pytest.fixture
def cover_png() -> bytes:
    """Citra 32 x 32 acak di rentang 10..245 agar tidak ada saturasi 0/255."""
    pixels = np.random.default_rng(7).integers(10, 246, size=(32, 32, 3), dtype=np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture(scope="module")
def keys():
    return generate_keypair()


class TestRandomMessage:
    def test_panjang_dan_karakter_ascii(self):
        message = random_message(100, np.random.default_rng(0))

        assert len(message) == 100
        assert message.isascii() and message.isalnum()

    def test_deterministik_untuk_seed_sama(self):
        assert random_message(50, np.random.default_rng(1)) == random_message(50, np.random.default_rng(1))


class TestEvaluate:
    def test_satu_baris_berisi_semua_metrik(self, cover_png, keys):
        row = evaluate(cover_png, "acak.png", "lsbmr", 0.5, keys, np.random.default_rng(0))

        assert row["cover"] == "acak.png" and row["method"] == "lsbmr" and row["rate"] == 0.5
        assert row["payload_bytes"] == 48 + 160 + 16
        assert {"mse", "psnr", "ssim", "chi_square_pvalue", "rs_estimate"} <= row.keys()
        assert row["ber_tanpa_serangan"] == 0.0 and row["recovered_tanpa_serangan"] is True
        assert row["recovered_jpeg_q95"] is False
        assert row["crypto_ok"] is True

    @pytest.mark.parametrize(("method", "expected"), [("lsb", 0.5), ("lsbmr", 0.375)])
    def test_perubahan_per_bit_sesuai_teori(self, cover_png, keys, method, expected):
        row = evaluate(cover_png, "acak.png", method, 1.0, keys, np.random.default_rng(3))

        assert row["changes_per_bit"] == pytest.approx(expected, abs=0.05)


def make_row(method, rate, cover, psnr, rs):
    return {
        "cover": cover, "method": method, "rate": rate, "payload_bytes": 100,
        "changes_per_bit": 0.5, "mse": 0.2, "psnr": psnr, "ssim": 0.99,
        "chi_square_pvalue": 0.0, "rs_estimate": rs,
        "ber_jpeg_q95": 0.5, "ber_noise_sigma_1": 0.5, "ber_crop_10_persen": 0.2,
        "crypto_ok": True,
    }


class TestSummarize:
    ROWS = [
        make_row("lsbmr", 0.1, "a.png", 70.0, 0.05),
        make_row("lsb", 0.1, "a.png", 68.0, 0.12),
        make_row("lsbmr", 0.1, "b.png", 72.0, 0.07),
        make_row("lsb", 0.1, "b.png", 66.0, 0.08),
    ]

    def test_dikelompokkan_per_rasio_lalu_metode(self):
        summary = summarize(self.ROWS)

        assert [(s["rate"], s["method"], s["n"]) for s in summary] == [(0.1, "lsb", 2), (0.1, "lsbmr", 2)]

    def test_rata_rata_simpangan_baku_dan_jumlah_terdeteksi(self):
        lsb, lsbmr = summarize(self.ROWS)

        assert lsb["psnr_mean"] == pytest.approx(67.0)
        assert lsb["psnr_std"] == pytest.approx(np.std([68.0, 66.0], ddof=1))
        assert lsb["detected"] == 1
        assert lsbmr["detected"] == 0
        assert lsbmr["crypto_ok"] is True


def test_write_csv_menulis_header_dan_baris(tmp_path):
    path = tmp_path / "hasil" / "raw.csv"

    write_csv([{"method": "lsb", "psnr": 54.1}, {"method": "lsbmr", "psnr": 55.2}], path)

    with path.open(newline="") as file:
        assert list(csv.DictReader(file)) == [{"method": "lsb", "psnr": "54.1"}, {"method": "lsbmr", "psnr": "55.2"}]


def test_markdown_memakai_koma_desimal_dan_rerata_simpangan():
    table = to_markdown(summarize(TestSummarize.ROWS))
    lines = table.splitlines()

    assert lines[0].startswith("| Rasio | Metode |")
    assert "| 10% | LSB replacement |" in lines[2]
    assert "67,00 ± 1,41" in lines[2]
    assert "1/2" in lines[2]