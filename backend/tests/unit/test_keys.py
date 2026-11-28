import pytest

from app.crypto.keys import KEY_SIZE, from_hex, generate_keypair, public_from_secret, to_hex

# Vektor uji RFC 7748 §6.1
ALICE_SK = bytes.fromhex("77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a")
ALICE_PK = bytes.fromhex("8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a")
BOB_SK = bytes.fromhex("5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb")
BOB_PK = bytes.fromhex("de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f")


class TestPublicFromSecret:
    @pytest.mark.parametrize(
        "sk, pk", [(ALICE_SK, ALICE_PK), (BOB_SK, BOB_PK)], ids=["alice", "bob"]
    )
    def test_sesuai_vektor_uji_rfc7748(self, sk, pk):
        assert public_from_secret(sk) == pk

    @pytest.mark.parametrize("size", [31, 33], ids=["31B", "33B"])
    def test_ukuran_sk_salah_ditolak(self, size):
        with pytest.raises(ValueError):
            public_from_secret(bytes(size))


class TestGenerateKeypair:
    def test_menghasilkan_dua_kunci_32_byte(self):
        sk, pk = generate_keypair()

        assert len(sk) == len(pk) == KEY_SIZE

    def test_pk_cocok_dengan_sk(self):
        sk, pk = generate_keypair()

        assert public_from_secret(sk) == pk

    def test_setiap_panggilan_menghasilkan_kunci_berbeda(self):
        sk1, _ = generate_keypair()
        sk2, _ = generate_keypair()

        assert sk1 != sk2


class TestHex:
    def test_to_hex_menghasilkan_64_karakter_huruf_kecil(self):
        assert to_hex(ALICE_PK) == (
            "8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a"
        )

    def test_from_hex_round_trip(self):
        assert from_hex(to_hex(BOB_PK)) == BOB_PK

    def test_from_hex_menerima_format_tampilan_ui(self):
        ui_text = (
            "8520 F009 8930 A754 748B 7DDC B43E F75A\n"
            "0DBF 3A0D 2638 1AF4 EBA4 A98E AA9B 4E6A"
        )

        assert from_hex(ui_text) == ALICE_PK

    @pytest.mark.parametrize(
        "text",
        ["zz" * 32, "8520f009", ""],
        ids=["bukan-hex", "terlalu-pendek", "kosong"],
    )
    def test_from_hex_input_tidak_valid_ditolak(self, text):
        with pytest.raises(ValueError):
            from_hex(text)