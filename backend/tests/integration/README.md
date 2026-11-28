# Integration test (Tahap 9)

Skenario yang perlu dicakup:

- Round-trip: embed lalu extract dengan kunci benar menghasilkan pesan yang sama (LSB dan LSBMR).
- Kunci salah -> AuthenticationError.
- Satu bit ciphertext dibalik -> AuthenticationError.
- Header (nonce/panjang/pk_E) diubah -> AuthenticationError atau ValueError.
- Pesan melebihi kapasitas -> ValueError saat embed.
