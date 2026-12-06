// Layar Figma: 01 · Generate Key (penerima)
// TODO:
// - tombol "Bangkitkan pasangan kunci" -> POST /api/keys
// - kartu pk_R (salin, unduh .pub) dan kartu sk_R (disamarkan, tampilkan, unduh .key)
// - callout peringatan menyimpan sk_R

// Layar Figma: 01 · Generate Key (penerima)
import { useEffect, useState } from 'react'

import { generateKeyPair } from '../api/client.js'
import Badge from '../components/Badge.jsx'
import Button from '../components/Button.jsx'
import Callout from '../components/Callout.jsx'
import Card from '../components/Card.jsx'
import { downloadText } from '../lib/download.js'
import { formatHex, maskHex } from '../lib/format.js'

const STEPS = [
  ['Penerima', 'Bangkitkan sk_R dan bagikan pk_R'],
  ['Pengirim', 'Enkripsi pesan dan sisipkan ke cover'],
  ['Pengirim', 'Kirim stego PNG ke penerima'],
  ['Penerima', 'Ekstrak dan verifikasi tag Poly1305'],
]

function KeyValue({ children }) {
  return (
    <div className="key-field">
      <p className="key-field__label">Hex · 32 byte</p>
      <code className="key-field__value">{children}</code>
    </div>
  )
}

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!copied) return undefined
    const timer = setTimeout(() => setCopied(false), 2000)
    return () => clearTimeout(timer)
  }, [copied])

  async function copy() {
    await navigator.clipboard.writeText(text)
    setCopied(true)
  }

  return (
    <Button variant="secondary" onClick={copy}>
      {copied ? 'Tersalin' : 'Salin'}
    </Button>
  )
}

function PublicKeyCard({ hex }) {
  return (
    <Card title="Public key (pk_R)" subtitle="Aman dibagikan. Pengirim memakainya untuk menurunkan kunci enkripsi lewat ECDH.">
      <Badge>Boleh dibagikan</Badge>
      <KeyValue>{formatHex(hex)}</KeyValue>
      <div className="actions">
        <CopyButton text={hex} />
        <Button variant="secondary" onClick={() => downloadText('pk_R.pub', hex)}>
          Unduh pk_R.pub
        </Button>
      </div>
    </Card>
  )
}

function SecretKeyCard({ hex }) {
  const [revealed, setRevealed] = useState(false)
  return (
    <Card title="Secret key (sk_R)" subtitle="Hanya untuk penerima. Dibutuhkan untuk membuka stego-image yang dikirim kepada Anda.">
      <Badge status="danger">Rahasiakan</Badge>
      <KeyValue>{revealed ? formatHex(hex) : maskHex(hex)}</KeyValue>
      <div className="actions">
        <Button variant="secondary" onClick={() => setRevealed(!revealed)}>
          {revealed ? 'Sembunyikan' : 'Tampilkan'}
        </Button>
        <Button variant="dark" onClick={() => downloadText('sk_R.key', hex)}>
          Unduh sk_R.key
        </Button>
      </div>
    </Card>
  )
}

export default function GenerateKeyPage({ keyPair, onKeyPairChange }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleGenerate() {
    setLoading(true)
    setError(null)
    try {
      onKeyPairChange(await generateKeyPair())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="stack">
      <header className="page-header">
        <p className="eyebrow">Langkah 1 · Penerima</p>
        <h1>
          Bangkitkan pasangan <span className="accent">kunci X25519</span>
        </h1>
        <p className="lead">
          Penerima membuat pasangan kunci sekali saja. Public key dibagikan ke pengirim, sedangkan
          secret key disimpan sendiri dan dipakai saat ekstraksi pesan.
        </p>
      </header>

      <Card title="Pasangan kunci X25519" subtitle="Kurva Curve25519 · panjang kunci 32 byte · dibangkitkan dari CSPRNG">
        <div className="actions">
          <Button loading={loading} onClick={handleGenerate}>
            Bangkitkan pasangan kunci
          </Button>
        </div>
        {keyPair && (
          <div className="status-row">
            <Badge status="success">Berhasil dibangkitkan</Badge>
          </div>
        )}
      </Card>

      {error && (
        <Callout kind="danger" title="Gagal membangkitkan kunci">
          {error}
        </Callout>
      )}

      {keyPair && (
        <div className="grid-2">
          <PublicKeyCard hex={keyPair.public_key} />
          <SecretKeyCard key={keyPair.secret_key} hex={keyPair.secret_key} />
        </div>
      )}

      <Callout kind="warn" title="Simpan sk_R dengan aman">
        Jika sk_R hilang, stego-image yang dikirim kepada Anda tidak dapat dibuka lagi. Jika sk_R
        bocor, siapa pun yang memegang stego-image dapat membaca pesannya.
      </Callout>

      <Card title="Alur singkat" subtitle="Urutan pemakaian aplikasi dari dua sisi.">
        <ol className="steps">
          {STEPS.map(([actor, action], index) => (
            <li key={action} className="steps__item">
              <span className="steps__number">{index + 1}</span>
              <strong>{actor}</strong>
              <span>{action}</span>
            </li>
          ))}
        </ol>
      </Card>
    </div>
  )
}
