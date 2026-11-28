import hashlib
import io

import numpy as np
import pytest

from app.stego.payload import HEADER_CHANNELS
from app.stego.positions import KeyStream, generate_positions, random_below

# k_pos dari known-answer Tahap 3 (test_kdf.py)
K_POS = bytes.fromhex("beca3f07978b34a5af377c7e2b98b81481862125864d3390d6826d12f4a56617")
N_TINY = 32 * 32 * 3  # 3.072 kanal, sama dengan fixture tiny_rgb


def words(*values: int) -> io.BytesIO:
    """Keystream palsu: deretan bilangan 32 bit big-endian."""
    return io.BytesIO(b"".join(v.to_bytes(4, "big") for v in values))


class TestKeyStream:
    def test_deterministik_untuk_kunci_yang_sama(self):
        assert KeyStream(K_POS).read(64) == KeyStream(K_POS).read(64)

    def test_pembacaan_berurutan_melanjutkan_aliran(self):
        stream = KeyStream(K_POS)
        first, second = stream.read(8), stream.read(8)

        assert first + second == KeyStream(K_POS).read(16)


class TestRandomBelow:
    def test_nilai_di_bawah_batas_dikembalikan_apa_adanya(self):
        assert random_below(words(5), 10) == 5

    def test_nilai_besar_direduksi_modulo(self):
        assert random_below(words(15), 10) == 5

    def test_nilai_di_zona_bias_ditolak_lalu_ambil_ulang(self):
        # 2**32 mod 3 = 1, jadi nilai 2**32 - 1 berada di zona bias
        stream = words(2**32 - 1, 7)

        assert random_below(stream, 3) == 7 % 3
        assert stream.read() == b""  # kedua word terpakai

    @pytest.mark.parametrize("bound", [0, -1])
    def test_batas_tidak_positif_ditolak(self, bound):
        with pytest.raises(ValueError):
            random_below(words(1), bound)


class TestGeneratePositions:
    def test_known_answer(self):
        positions = generate_positions(K_POS, N_TINY, 8, HEADER_CHANNELS)

        assert positions.tolist() == [2588, 774, 1210, 2631, 1072, 2070, 1963, 677]

    def test_deterministik_untuk_kunci_yang_sama(self):
        a = generate_positions(K_POS, N_TINY, 100, HEADER_CHANNELS)
        b = generate_positions(K_POS, N_TINY, 100, HEADER_CHANNELS)

        assert np.array_equal(a, b)

    def test_kunci_berbeda_menghasilkan_urutan_berbeda(self):
        a = generate_positions(K_POS, N_TINY, 100, HEADER_CHANNELS)
        b = generate_positions(bytes(32), N_TINY, 100, HEADER_CHANNELS)

        assert not np.array_equal(a, b)

    def test_posisi_unik_dan_di_luar_region_header(self):
        positions = generate_positions(K_POS, N_TINY, 1000, HEADER_CHANNELS)

        assert len(set(positions.tolist())) == 1000
        assert positions.min() >= HEADER_CHANNELS
        assert positions.max() < N_TINY

    def test_mengambil_semua_kandidat_menghasilkan_permutasi_lengkap(self):
        available = N_TINY - HEADER_CHANNELS
        positions = generate_positions(K_POS, N_TINY, available, HEADER_CHANNELS)

        assert sorted(positions.tolist()) == list(range(HEADER_CHANNELS, N_TINY))

    def test_count_nol_menghasilkan_array_kosong(self):
        assert generate_positions(K_POS, N_TINY, 0, HEADER_CHANNELS).size == 0

    @pytest.mark.parametrize(
        "count",
        [-1, N_TINY - HEADER_CHANNELS + 1],
        ids=["negatif", "melebihi-kandidat"],
    )
    def test_count_di_luar_rentang_ditolak(self, count):
        with pytest.raises(ValueError):
            generate_positions(K_POS, N_TINY, count, HEADER_CHANNELS)

    def test_posisi_pertama_terdistribusi_seragam(self):
        counts = {}
        for i in range(2000):
            key = hashlib.sha256(i.to_bytes(4, "big")).digest()
            first = int(generate_positions(key, 4, 1, 0)[0])
            counts[first] = counts.get(first, 0) + 1

        assert sorted(counts) == [0, 1, 2, 3]
        assert all(400 <= c <= 600 for c in counts.values())