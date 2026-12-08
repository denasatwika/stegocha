# StegoCha
[![CI](https://github.com/denasatwika/stegocha/actions/workflows/ci.yml/badge.svg)](https://github.com/denasatwika/stegocha/actions/workflows/ci.yml)

Project UAS Steganografi Kelas A, Kelompok 3 — Universitas Udayana.
Integrasi **ChaCha20-Poly1305**, pertukaran kunci **X25519 (ECDH + HKDF-SHA256)**, dan
steganografi **LSB Matching Revisited (LSBMR)** dengan urutan *encrypt-then-embed*,
dibandingkan dengan LSB replacement dari paper acuan.

Anggota: … (isi nama dan NIM)

- Mockup UI (Figma): https://www.figma.com/design/sHX1sZvNecQC5eOcdzxcrO
- Diagram alur data (FigJam): https://www.figma.com/board/z8V66gepzN71o2qqe6h1t3

## Menjalankan

Prasyarat: Python 3.10+ dan Node.js 22.22.2+ (disarankan 26 LTS).

```bash
cd backend && python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cd ..
```

**Demo (satu perintah):** `python run_demo.py` → buka http://localhost:8000

**Development (dua terminal):**

```bash
cd backend && uvicorn app.main:app --reload --port 8000   # API + /docs
cd frontend && npm install && npm run dev                 # http://localhost:5173
```

**Test:**

```bash
cd backend && pytest                    # 228 test
cd frontend && npm run test:run         # 117 test
python -m pytest experiments -q         # 9 test (dari root)
```

**Eksperimen untuk laporan:**

```bash
python experiments/prepare_datasets.py  # 4 citra natural dari scikit-image
python experiments/run_all.py           # ± 2 menit → experiments/results/
```

## Arsitektur

```
stegocha/
├── backend/app/
│   ├── crypto/      keys (X25519), kdf (ECDH + HKDF), aead (ChaCha20-Poly1305)
│   ├── stego/       payload (header), image_io, positions (Fisher-Yates + ChaCha20), lsb, lsbmr
│   ├── analysis/    quality (MSE/PSNR/SSIM), attacks, steganalysis (chi-square, RS)
│   ├── services/    alur embed, extract, dan analisis
│   └── api/         endpoint FastAPI
├── frontend/src/    React: 4 layar, komponen, klien API
├── experiments/     eksperimen batch → results/summary.md
└── run_demo.py
```

Format payload: header 48 B (pk_E 32 ‖ nonce 12 ‖ panjang 4) di 384 kanal pertama, lalu
ciphertext + tag 16 B di posisi pseudorandom yang diturunkan dari k_pos.
Kapasitas pesan citra 512 × 512 RGB: 98.240 byte.

## Keputusan desain

| Keputusan | Pilihan | Alasan |
|---|---|---|
| Field panjang di header | uint32 big-endian, panjang ciphertext tanpa tag | Konvensi network byte order; tag selalu 16 B |
| Penyisipan header | Metode yang sama dengan badan pesan | Satu jalur kode; header juga terlindungi LSBMR |
| Nonce keystream posisi | 16 byte nol | k_pos sudah unik per pesan (pk_E ephemeral masuk ke salt HKDF) |
| Citra non-RGB | Grayscale/palet dikonversi ke RGB; RGBA dan JPEG ditolak | Alpha dan kompresi lossy merusak bit pesan |
| Bit ganjil pada LSBMR | Tidak terjadi | Jumlah bit selalu 8 × jumlah byte, jadi selalu genap |
| Header sebagai AAD | Ya | Perubahan pk_E, nonce, atau panjang terdeteksi oleh tag |

## Hasil eksperimen (4 citra, rata-rata ± simpangan baku)

| Rasio | Metode | Perubahan/bit | PSNR (dB) | Estimasi RS | Terdeteksi |
|---|---|---|---|---|---|
| 10% | LSB | 0,499 ± 0,001 | 61,12 ± 0,01 | 0,109 ± 0,021 | 3/4 |
| 10% | LSBMR | 0,378 ± 0,006 | 62,32 ± 0,07 | 0,019 ± 0,027 | 0/4 |
| 50% | LSB | 0,500 ± 0,001 | 54,15 ± 0,01 | 0,511 ± 0,016 | 4/4 |
| 50% | LSBMR | 0,378 ± 0,007 | 55,36 ± 0,08 | 0,052 ± 0,090 | 1/4 |
| 100% | LSB | 0,500 ± 0,001 | 51,14 ± 0,01 | 0,736 ± 0,313 | 4/4 |
| 100% | LSBMR | 0,379 ± 0,007 | 52,35 ± 0,08 | 0,080 ± 0,148 | 1/4 |

Tabel lengkap (SSIM, BER, kriptografi): [`experiments/results/summary.md`](experiments/results/summary.md).

- Perubahan per bit sesuai teori (0,5 vs 0,375), sehingga PSNR LSBMR lebih tinggi ≈ 1,25 dB = 10·log₁₀(4/3).
- LSBMR terdeteksi RS analysis pada 2 dari 12 sampel, LSB pada 11 dari 12.
- Kelima skenario kriptografi berperilaku sesuai harapan pada ke-24 sampel.

## Batasan

- **Replay tidak dicegah**: stego yang sama dapat dikirim ulang dan tetap diterima (tidak ada penghitung atau stempel waktu).
- **Fragile**: kompresi, noise, atau crop membuat pesan ditolak. Tidak ada plaintext parsial yang ditampilkan.
- **Metode tidak tercatat di stego**: penerima harus memilih metode yang sama dengan pengirim.
- **LSBMR tidak sepenuhnya tak terdeteksi**: pada rasio ≥ 50%, sebagian cover tetap terdeteksi RS analysis.
- **Chi-square lemah terhadap penyisipan acak**: hanya mendeteksi LSB pada rasio 100%.

## Penyimpangan dari mockup Figma

| Layar | Mockup | Implementasi | Alasan |
|---|---|---|---|
| 02 Embed | "119 B dari 98.304 B" | Byte pesan vs kapasitas pesan (98.240 B); total payload di catatan | Sama dengan batas yang ditolak backend |
| 03 Extract | Tanpa pilihan metode | Kartu "3 · Metode penyisipan" | Metode tidak tercatat di stego |
| 03 Extract | Satu daftar penyebab | Dua daftar sesuai `reason` (tag gagal / header tidak valid) | Membantu pengguna menemukan penyebab |
| 04 Analisis | Pasangan cover dan stego | Satu cover + rasio; aplikasi membuat stego kedua metode | Perbandingan adil: cover dan pesan identik |
| 01, 04 | Impor kunci, Panduan, stempel waktu, Ekspor grafik PNG | Tidak dibangun | Di luar cakupan; grafik dibuat dari CSV |