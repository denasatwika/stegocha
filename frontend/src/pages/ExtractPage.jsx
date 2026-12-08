// Layar Figma: 03 · Extract Pesan (penerima)
// TODO:
// - upload stego PNG, input sk_R
// - tombol "Ekstrak & dekripsi" -> POST /api/extract (multipart)
// - state "Diterima" (plaintext) dan state "Ditolak" (tanpa plaintext, daftar penyebab)
// Layar Figma: 03 · Extract Pesan (penerima)
import { useState } from 'react'

import { extractMessage } from '../api/client.js'
import Badge from '../components/Badge.jsx'
import Button from '../components/Button.jsx'
import Callout from '../components/Callout.jsx'
import Card from '../components/Card.jsx'
import CopyButton from '../components/CopyButton.jsx'
import Dropzone from '../components/Dropzone.jsx'
import FileButton from '../components/FileButton.jsx'
import FileChip from '../components/FileChip.jsx'
import Segmented from '../components/Segmented.jsx'
import { utf8Length } from '../lib/capacity.js'
import { formatFileSize, formatNumber } from '../lib/format.js'

const METHODS = [
  { value: 'lsbmr', label: 'LSBMR' },
  { value: 'lsb', label: 'LSB replacement' },
]

// Penolakan dibedakan berdasarkan `reason` dari backend (Tahap 11a).
const REJECTIONS = {
  authentication_failed: {
    badge: 'Tag tidak valid · ditolak',
    causes: [
      'Secret key tidak cocok dengan pk_R yang dipakai pengirim',
      'Stego-image dimodifikasi (kompresi, noise, crop, resize)',
      'Header (pk_E, nonce, panjang) diubah',
    ],
  },
  invalid_stego: {
    badge: 'Header tidak valid · ditolak',
    causes: [
      'Metode penyisipan berbeda dengan saat pesan disisipkan',
      'Berkas bukan stego-image dari aplikasi ini',
      'Citra di-crop atau diubah ukurannya sehingga header rusak',
    ],
  },
}

function AcceptedCard({ message }) {
  return (
    <Card tone="success" title="Pesan berhasil dibuka" subtitle="Tag Poly1305 cocok, sehingga isi dan header terbukti tidak diubah.">
      <Badge status="success">Tag valid · diterima</Badge>
      <div>
        <p className="field-label">Plaintext</p>
        <output className="plaintext">{message}</output>
      </div>
      <dl className="detail">
        <div><dt>Panjang pesan</dt><dd>{`${formatNumber(utf8Length(message))} B`}</dd></div>
        <div><dt>Nonce</dt><dd>12 B (dari header)</dd></div>
        <div><dt>pk_E</dt><dd>terbaca dari header</dd></div>
      </dl>
      <div className="actions">
        <CopyButton text={message} label="Salin pesan" />
      </div>
    </Card>
  )
}

function RejectedCard({ reason, onRetry }) {
  const { badge, causes } = REJECTIONS[reason]
  return (
    <Card tone="danger" title="Pesan ditolak" subtitle="Plaintext tidak ditampilkan sama sekali, termasuk sebagian.">
      <Badge status="danger">{badge}</Badge>
      <div className="causes">
        <p className="causes__title">Kemungkinan penyebab</p>
        <ul>
          {causes.map((cause) => <li key={cause}>{cause}</li>)}
        </ul>
      </div>
      <div className="actions">
        <Button variant="secondary" onClick={onRetry}>Coba kunci lain</Button>
      </div>
    </Card>
  )
}

export default function ExtractPage({ defaultSecretKey = '' }) {
  const [stego, setStego] = useState(null)
  const [stegoError, setStegoError] = useState(null)
  const [secretKey, setSecretKey] = useState(defaultSecretKey)
  const [revealed, setRevealed] = useState(false)
  const [method, setMethod] = useState('lsbmr')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  function handleStego(file) {
    setResult(null)
    if (file.type !== 'image/png') {
      setStego(null)
      setStegoError('Stego-image harus berupa file PNG hasil langkah Embed.')
      return
    }
    setStegoError(null)
    setStego(file)
  }

  async function handleKeyFile(file) {
    setSecretKey((await file.text()).trim())
    setResult(null)
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await extractMessage({ stego, secretKey, method }))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleRetry() {
    setSecretKey('')
    setResult(null)
  }

  const ready = stego && secretKey.trim()

  return (
    <div className="stack">
      <header className="page-header">
        <p className="eyebrow">Langkah 3 · Penerima</p>
        <h1>
          Ekstrak dan <span className="accent">dekripsi pesan</span>
        </h1>
        <p className="lead">
          Header dibaca dari region tetap, posisi badan pesan dibangkitkan ulang dengan k_pos, lalu
          tag Poly1305 diverifikasi sebelum plaintext ditampilkan.
        </p>
      </header>

      <div className="split split--extract">
        <form className="stack stack--tight" onSubmit={handleSubmit}>
          <Card title="1 · Stego-image" subtitle="Unggah file PNG yang diterima dari pengirim.">
            <Dropzone
              label="Seret stego-image ke sini atau pilih file"
              hint="PNG · ukuran sama seperti saat dikirim"
              accept="image/png"
              onFile={handleStego}
            />
            {stegoError && <Callout kind="danger">{stegoError}</Callout>}
            {stego && <FileChip name={stego.name} meta={`PNG · ${formatFileSize(stego.size)}`} />}
          </Card>

          <Card title="2 · Secret key (sk_R)" subtitle="Kunci rahasia milik penerima. Tidak pernah dikirim bersama stego-image.">
            <input
              className="input input--mono"
              type={revealed ? 'text' : 'password'}
              aria-label="Secret key penerima"
              placeholder="64 karakter hex"
              value={secretKey}
              onChange={(event) => {
                setSecretKey(event.target.value)
                setResult(null)
              }}
              spellCheck={false}
              autoComplete="off"
            />
            <div className="actions">
              <FileButton label="Muat dari file .key" accept=".key,text/plain" onFile={handleKeyFile} />
              <Button variant="secondary" onClick={() => setRevealed(!revealed)}>
                {revealed ? 'Sembunyikan' : 'Tampilkan'}
              </Button>
            </div>
          </Card>

          <Card title="3 · Metode penyisipan" subtitle="Harus sama dengan metode yang dipakai pengirim; metode tidak tercatat di stego-image.">
            <Segmented label="Metode penyisipan" name="extract-method" options={METHODS} value={method} onChange={setMethod} />
          </Card>

          <Callout kind="info" title="Proses di balik layar">
            Baca header (pk_E, nonce, panjang) → ECDH(sk_R, pk_E) → HKDF-SHA256 → k_enc dan k_pos →
            ambil bit dari posisi pseudorandom → verifikasi tag Poly1305 → dekripsi ChaCha20.
          </Callout>

          {error && (
            <Callout kind="danger" title="Ekstraksi gagal">
              {error}
            </Callout>
          )}

          <div className="actions">
            <Button type="submit" loading={loading} disabled={!ready}>
              Ekstrak & dekripsi
            </Button>
          </div>
        </form>

        <aside className="stack stack--tight">
          {result?.status === 'accepted' && <AcceptedCard message={result.message} />}
          {result?.status === 'rejected' && <RejectedCard reason={result.reason} onRetry={handleRetry} />}
          {!result && (
            <Card title="Hasil ekstraksi" subtitle="Plaintext hanya ditampilkan bila tag Poly1305 terverifikasi.">
              <p className="empty">Hasil muncul di sini setelah ekstraksi.</p>
            </Card>
          )}
        </aside>
      </div>
    </div>
  )
}
