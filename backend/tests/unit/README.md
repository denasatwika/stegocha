# Unit test

Satu file test per modul, mengikuti struktur `app/`:

```
test_payload.py      -> app/stego/payload.py       (Tahap 1)
test_keys.py         -> app/crypto/keys.py         (Tahap 2)
test_kdf.py          -> app/crypto/kdf.py          (Tahap 3)
test_aead.py         -> app/crypto/aead.py         (Tahap 4)
test_image_io.py     -> app/stego/image_io.py      (Tahap 5)
test_positions.py    -> app/stego/positions.py     (Tahap 6)
test_lsb.py          -> app/stego/lsb.py           (Tahap 7)
test_lsbmr.py        -> app/stego/lsbmr.py         (Tahap 8)
test_quality.py, test_steganalysis.py, test_attacks.py  (Tahap 10)
```
