import pytest

from app.crypto.kdf import derive_keys, shared_secret

# RFC 7748 §6.1 — Alice berperan sebagai pengirim (E), Bob sebagai penerima (R)
ALICE_SK = bytes.fromhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
ALICE_PK = bytes.fromhex("8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a")
BOB_SK = bytes.fromhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
BOB_PK = bytes.fromhex("de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f")
SHARED = bytes.fromhex("4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742")

# Known-answer: HKDF-SHA256(SHARED, salt=ALICE_PK || BOB_PK, info=...),
# dihitung terpisah dengan implementasi RFC 5869 berbasis hmac/hashlib.
K_ENC = bytes.fromhex("50e84aeef02dec862dba6cdf27d8ac0439dbc5a65116867e8c78af0799c203b3")
K_POS = bytes.fromhex("beca3f07978b34a5af377c7e2b98b81481862125864d3390d6826d12f4a56617")


class TestSharedSecret:
    def test_sesuai_vektor_uji_rfc7748(self):
        assert shared_secret(ALICE_SK, BOB_PK) == SHARED

    def test_pengirim_dan_penerima_mendapat_nilai_sama(self):
        assert shared_secret(ALICE_SK, BOB_PK) == shared_secret(BOB_SK, ALICE_PK)

    def test_pk_berorde_rendah_ditolak(self):
        with pytest.raises(ValueError):
            shared_secret(ALICE_SK, bytes(32))

    def test_ukuran_pk_salah_ditolak(self):
        with pytest.raises(ValueError):
            shared_secret(ALICE_SK, bytes(31))


class TestDeriveKeys:
    def test_sesuai_known_answer(self):
        assert derive_keys(SHARED, ALICE_PK, BOB_PK) == (K_ENC, K_POS)

    def test_k_enc_dan_k_pos_berbeda(self):
        k_enc, k_pos = derive_keys(SHARED, ALICE_PK, BOB_PK)

        assert k_enc != k_pos

    def test_urutan_pk_e_dan_pk_r_berpengaruh(self):
        assert derive_keys(SHARED, ALICE_PK, BOB_PK) != derive_keys(SHARED, BOB_PK, ALICE_PK)

    @pytest.mark.parametrize(
        "pk_e, pk_r",
        [(bytes(31), BOB_PK), (ALICE_PK, bytes(33))],
        ids=["pk_e-31B", "pk_r-33B"],
    )
    def test_ukuran_kunci_publik_salah_ditolak(self, pk_e, pk_r):
        with pytest.raises(ValueError):
            derive_keys(SHARED, pk_e, pk_r)

    def test_alur_pengirim_dan_penerima_menghasilkan_kunci_identik(self):
        ss_pengirim = shared_secret(ALICE_SK, BOB_PK)
        ss_penerima = shared_secret(BOB_SK, ALICE_PK)

        assert derive_keys(ss_pengirim, ALICE_PK, BOB_PK) == derive_keys(
            ss_penerima, ALICE_PK, BOB_PK
        )