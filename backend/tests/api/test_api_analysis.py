import base64
import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import create_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture
def cover_png(tiny_rgb) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(tiny_rgb).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def scenario(client, cover_png) -> dict:
    """Satu skenario lengkap: kunci penerima dan stego hasil /api/embed."""
    keys = client.post("/api/keys").json()
    response = client.post(
        "/api/embed",
        files={"cover": ("cover.png", cover_png, "image/png")},
        data={"public_key": keys["public_key"], "message": "Rapat jam 10.00"},
    )
    return {"keys": keys, "stego": base64.b64decode(response.json()["stego_png"])}


def png(name: str, data: bytes) -> tuple:
    return (name, data, "image/png")


def test_quality(client, cover_png, scenario):
    response = client.post(
        "/api/analysis/quality",
        files={"cover": png("cover.png", cover_png), "stego": png("stego.png", scenario["stego"])},
    )

    assert response.status_code == 200
    assert set(response.json()) == {"mse", "psnr", "ssim"}


def test_quality_ukuran_berbeda_400(client, scenario):
    small = io.BytesIO()
    Image.new("RGB", (16, 16)).save(small, format="PNG")

    response = client.post(
        "/api/analysis/quality",
        files={"cover": png("a.png", small.getvalue()), "stego": png("b.png", scenario["stego"])},
    )

    assert response.status_code == 400


def test_steganalysis(client, scenario):
    response = client.post("/api/analysis/steganalysis", files={"stego": png("s.png", scenario["stego"])})

    assert response.status_code == 200
    assert set(response.json()) == {"chi_square_pvalue", "rs_estimate"}


def test_robustness(client, scenario):
    response = client.post(
        "/api/analysis/robustness",
        files={"stego": png("s.png", scenario["stego"])},
        data={"secret_key": scenario["keys"]["secret_key"]},
    )

    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) == 4
    assert results[0] == {"attack": "tanpa_serangan", "ber": 0.0, "recovered": True}


def test_crypto(client, scenario):
    response = client.post(
        "/api/analysis/crypto",
        files={"stego": png("s.png", scenario["stego"])},
        data={"secret_key": scenario["keys"]["secret_key"]},
    )

    assert response.status_code == 200
    assert all(r["status"] == r["expected"] for r in response.json()["results"])


@pytest.mark.parametrize("endpoint", ["robustness", "crypto"])
def test_kunci_salah_atau_rusak_400(client, scenario, endpoint):
    other = client.post("/api/keys").json()["secret_key"]
    for secret_key in (other, "bukan-hex"):
        response = client.post(
            f"/api/analysis/{endpoint}",
            files={"stego": png("s.png", scenario["stego"])},
            data={"secret_key": secret_key},
        )
        assert response.status_code == 400