import base64
import io
import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.analysis.quality import quality_report
from app.crypto.keys import from_hex, public_from_secret
from app.main import create_app
from app.stego.image_io import load_channels, save_png


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture
def cover_png(tiny_rgb) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(tiny_rgb).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def keys(client) -> dict:
    return client.post("/api/keys").json()


def embed(client, cover_png, public_key, message="Rapat jam 10.00", method="lsbmr"):
    return client.post(
        "/api/embed",
        files={"cover": ("cover.png", cover_png, "image/png")},
        data={"public_key": public_key, "message": message, "method": method},
    )


def extract(client, stego_png, secret_key, method="lsbmr"):
    return client.post(
        "/api/extract",
        files={"stego": ("stego.png", stego_png, "image/png")},
        data={"secret_key": secret_key, "method": method},
    )


class TestQualityReport:
    def test_citra_identik_psnr_none_dan_aman_untuk_json(self, cover_png):
        report = quality_report(cover_png, cover_png)

        assert report == {"mse": 0.0, "psnr": None, "ssim": pytest.approx(1.0)}
        json.dumps(report, allow_nan=False)  # tidak boleh error

    def test_ukuran_berbeda_ditolak(self, cover_png, tiny_rgb):
        smaller = save_png(tiny_rgb[:16].reshape(-1), (16, 32, 3))

        with pytest.raises(ValueError):
            quality_report(cover_png, smaller)


class TestKeysEndpoint:
    def test_menghasilkan_pasangan_kunci_hex_yang_cocok(self, client):
        response = client.post("/api/keys")

        assert response.status_code == 200
        body = response.json()
        assert len(body["public_key"]) == len(body["secret_key"]) == 64
        assert public_from_secret(from_hex(body["secret_key"])) == from_hex(body["public_key"])

    def test_setiap_panggilan_menghasilkan_kunci_baru(self, client):
        assert client.post("/api/keys").json() != client.post("/api/keys").json()


class TestEmbedEndpoint:
    def test_berhasil_mengembalikan_stego_dan_metrik(self, client, cover_png, keys, tiny_rgb):
        response = embed(client, cover_png, keys["public_key"], "Rapat jam 10.00")

        assert response.status_code == 200
        body = response.json()
        _, shape = load_channels(base64.b64decode(body["stego_png"]))
        assert shape == tiny_rgb.shape
        assert body["payload_size"] == 48 + len("Rapat jam 10.00") + 16
        assert body["capacity"] == 320
        assert body["metrics"]["mse"] > 0
        assert body["metrics"]["psnr"] > 40
        assert body["metrics"]["ssim"] > 0.9

    def test_public_key_format_tampilan_ui_diterima(self, client, cover_png, keys):
        pk = keys["public_key"].upper()
        ui_format = " ".join(pk[i:i + 4] for i in range(0, 64, 4))

        assert embed(client, cover_png, ui_format).status_code == 200

    @pytest.mark.parametrize(
        "case",
        ["public-key-bukan-hex", "pesan-terlalu-panjang", "bukan-citra"],
    )
    def test_input_tidak_valid_400(self, client, cover_png, keys, case):
        pk, message, cover = keys["public_key"], "halo", cover_png
        if case == "public-key-bukan-hex":
            pk = "zz" * 32
        elif case == "pesan-terlalu-panjang":
            message = "a" * 321
        else:
            cover = b"bukan gambar"

        response = embed(client, cover, pk, message)

        assert response.status_code == 400
        assert "detail" in response.json()

    def test_metode_tidak_dikenal_422(self, client, cover_png, keys):
        assert embed(client, cover_png, keys["public_key"], method="dct").status_code == 422


class TestExtractEndpoint:
    def test_round_trip_lewat_api(self, client, cover_png, keys):
        stego = base64.b64decode(embed(client, cover_png, keys["public_key"]).json()["stego_png"])

        body = extract(client, stego, keys["secret_key"]).json()

        assert body == {"status": "accepted", "message": "Rapat jam 10.00", "reason": None}

    def test_kunci_salah_ditolak_tanpa_plaintext(self, client, cover_png, keys):
        stego = base64.b64decode(embed(client, cover_png, keys["public_key"]).json()["stego_png"])
        other = client.post("/api/keys").json()

        response = extract(client, stego, other["secret_key"])

        assert response.status_code == 200
        assert response.json() == {
            "status": "rejected", "message": None, "reason": "authentication_failed",
        }

    def test_header_tidak_masuk_akal_ditolak(self, client, cover_png, keys):
        stego = base64.b64decode(embed(client, cover_png, keys["public_key"]).json()["stego_png"])
        channels, shape = load_channels(stego)
        channels[352] ^= 1  # MSB field panjang
        tampered = save_png(channels, shape)

        body = extract(client, tampered, keys["secret_key"]).json()

        assert body["status"] == "rejected"
        assert body["reason"] == "invalid_stego"
        assert body["message"] is None

    def test_secret_key_bukan_hex_400(self, client, cover_png):
        assert extract(client, cover_png, "bukan-hex").status_code == 400