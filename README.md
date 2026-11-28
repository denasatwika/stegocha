# StegoCha
[![CI](https://github.com/denasatwika/stegocha/actions/workflows/ci.yml/badge.svg)](https://github.com/denasatwika/stegocha/actions/workflows/ci.yml)

Project UAS Steganografi Kelas A, Kelompok 3.
Integrasi **ChaCha20-Poly1305**, pertukaran kunci **X25519 (ECDH + HKDF-SHA256)**, dan steganografi **LSB Matching Revisited (LSBMR)** dengan urutan *encrypt-then-embed*.

> Ini adalah **starter**: struktur folder, konfigurasi, dan signature fungsi.
> Logika inti (kriptografi, stego, analisis) sengaja belum diisi dan dikerjakan bertahap dengan TDD.


---

## Struktur

```
stegocha/
├── backend/          FastAPI + modul inti (crypto, stego, analysis)
├── frontend/         React + Vite (4 layar sesuai desain Figma)
├── experiments/      skrip eksperimen batch untuk tabel laporan
└── docs/             laporan, diagram, ekspor desain
```

Prinsip utama:

1. `backend/app/crypto/` dan `backend/app/stego/` berisi **fungsi murni** (bytes/array masuk, bytes/array keluar) tanpa ketergantungan pada FastAPI, sehingga mudah dites.
2. `backend/app/api/` hanya lapisan HTTP: menerima request, memanggil `services/`, mengembalikan response. Konversi hex ↔ bytes terjadi di sini.
3. Semua pemrosesan piksel dilakukan di backend. Frontend hanya mengirim file dan menampilkan hasil.
4. Angka untuk laporan dihasilkan oleh `experiments/`, bukan dari klik di UI.

---

## Prasyarat

- Python 3.11 atau lebih baru
- Node.js 22 LTS

## Menjalankan saat development

**Backend** (terminal 1):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

Cek: buka http://localhost:8000/api/health → `{"status": "ok"}`.
Dokumentasi API otomatis: http://localhost:8000/docs

**Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Buka http://localhost:5173. Request ke `/api/...` diteruskan otomatis ke backend lewat proxy Vite.

## Menjalankan test

```bash
cd backend && pytest            # backend
cd frontend && npm run test:run # frontend
```

## Mode demo (satu server)

```bash
cd frontend && npm run build    # menghasilkan frontend/dist/
cd ../backend && uvicorn app.main:app --port 8000
```

Buka http://localhost:8000. FastAPI menyajikan API sekaligus hasil build frontend.

---

## Urutan pengerjaan (TDD, dari bawah ke atas)

| Tahap | Modul | Isi |
|---|---|---|
| 1 | `stego/payload.py` | pack/unpack header 48 B, konversi bytes ↔ bit |
| 2 | `crypto/keys.py` | pasangan kunci X25519, hex ↔ bytes |
| 3 | `crypto/kdf.py` | ECDH + HKDF → `k_enc`, `k_pos` |
| 4 | `crypto/aead.py` | ChaCha20-Poly1305 dengan associated data |
| 5 | `stego/image_io.py` | PNG ↔ array kanal, validasi lossless |
| 6 | `stego/positions.py` | Fisher-Yates + keystream ChaCha20 + rejection sampling |
| 7 | `stego/lsb.py` | LSB replacement (pembanding) |
| 8 | `stego/lsbmr.py` | LSBMR + nilai saturasi 0 dan 255 |
| 9 | `services/` | alur lengkap embed dan extract (test integrasi round-trip) |
| 10 | `analysis/` | MSE/PSNR/SSIM, chi-square, RS, serangan, BER |
| 11 | `api/` + `schemas/` | endpoint HTTP |
| 12 | `frontend/` | 4 layar sesuai Figma |
| 13 | `experiments/` | eksperimen batch untuk laporan |

Setiap tahap: tulis test dulu di `backend/tests/unit/`, pastikan gagal, lalu tulis implementasi minimal sampai lolos.

---
## Alur kerja Git

- `main` hanya berisi kode yang lolos CI. Jangan push langsung ke `main`.
- Satu branch per tahap atau fitur:
  `feat/...` (fitur), `fix/...` (perbaikan), `docs/...` (dokumentasi), `chore/...` (konfigurasi/CI).
- Pesan commit dalam bahasa Inggris dengan format Conventional Commits,
  misalnya `feat(crypto): X25519 key pair generation`.
- Merge melalui pull request setelah semua job GitHub Actions hijau.

```bash
git switch main && git pull
git switch -c feat/nama-fitur
# ... TDD: RED -> GREEN -> REFACTOR ...
git push -u origin feat/nama-fitur   # lalu buka pull request di GitHub
```
