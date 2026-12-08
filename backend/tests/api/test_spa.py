import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def dist(tmp_path):
    """Hasil build frontend tiruan: index.html, satu aset, dan berkas rahasia di luar dist."""
    root = tmp_path / "dist"
    (root / "assets").mkdir(parents=True)
    (root / "index.html").write_text("<div id=root>stegocha</div>")
    (root / "assets" / "app.js").write_text("console.log('app')")
    (tmp_path / "rahasia.txt").write_text("jangan disajikan")
    return root


@pytest.fixture
def client(dist):
    return TestClient(create_app(frontend_dist=dist))


def test_root_menyajikan_index(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "stegocha" in response.text


@pytest.mark.parametrize("path", ["/keys", "/analysis", "/extract"])
def test_rute_react_dimuat_ulang_tetap_mendapat_index(client, path):
    response = client.get(path)

    assert response.status_code == 200
    assert "stegocha" in response.text


def test_aset_statis_disajikan_apa_adanya(client):
    response = client.get("/assets/app.js")

    assert response.status_code == 200
    assert response.text == "console.log('app')"


def test_api_tetap_diproses_api(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/api/tidak-ada").status_code == 404
    assert "swagger" in client.get("/docs").text.lower()


def test_berkas_di_luar_dist_tidak_bisa_diambil(client):
    response = client.get("/assets/..%2F..%2Frahasia.txt")

    assert "jangan disajikan" not in response.text


def test_tanpa_build_frontend_hanya_api(tmp_path):
    client = TestClient(create_app(frontend_dist=tmp_path / "belum-ada"))

    assert client.get("/api/health").status_code == 200
    assert client.get("/").status_code == 404