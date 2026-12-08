// Layar Figma: 02 · Embed Pesan (pengirim)
// TODO:
// - dropzone cover image, input pk_R, textarea pesan + indikator kapasitas
// - pilihan metode LSBMR / LSB replacement
// - tombol "Enkripsi & sisipkan" -> POST /api/embed (multipart)
// - pratinjau cover vs stego, metrik MSE/PSNR/SSIM, unduh stego PNG
// Layar Figma: 02 · Embed Pesan (pengirim)

import { useEffect, useState } from 'react'

import { base64ToBlob, embedMessage } from '../api/client.js'
import Button from '../components/Button.jsx'
import Callout from '../components/Callout.jsx'
import Card from '../components/Card.jsx'
import Dropzone from '../components/Dropzone.jsx'
import FileChip from '../components/FileChip.jsx'
import MetricTile from '../components/MetricTile.jsx'
import Segmented from '../components/Segmented.jsx'
import { capacityBytes, payloadBytes, utf8Length } from '../lib/capacity.js'
import { downloadBlob } from '../lib/download.js'
import { formatNumber, formatPsnr } from '../lib/format.js'
import { readImageInfo, releaseImage } from '../lib/image.js'

const ACCEPTED_TYPES = ['image/png', 'image/bmp']
const METHODS = [
  { value: 'lsbmr', label: 'LSBMR (usulan)' },
  { value: 'lsb', label: 'LSB replacement (pembanding)' },
]
const METHOD_NAMES = { lsbmr: 'LSBMR', lsb: 'LSB replacement' }

function stegoName(coverName) {
  return `stego_${coverName.replace(/\.[^.]+$/, '')}.png`
}

function CapacityMeter({ used, capacity }) {
  const ratio = capacity > 0 ? used / capacity : 1
  const over = used > capacity
  return (
    <div className={`capacity${over ? ' capacity--over' : ''}`}>
      <div className="capacity__row">
        <span>Kapasitas terpakai</span>
        <span>{`${formatNumber(used)} B dari ${formatNumber(capacity)} B`}</span>
      </div>
      <div className="capacity__bar" aria-hidden="true">
        <span style={{ width: `${Math.min(ratio, 1) * 100}%` }} />
      </div>
      {over ? (
        <p className="capacity__note">Pesan melebihi kapasitas citra. Persingkat pesan atau pakai citra yang lebih besar.</p>
      ) : (
        <p className="capacity__note">
          {`Payload ${formatNumber(payloadBytes(used))} B = header 48 B (384 kanal pertama) + ciphertext ${formatNumber(used)} B + tag 16 B (posisi pseudorandom).`}
        </p>
      )}
    </div>
  )
}

function Preview({ src, label, filename }) {
  return (
    <figure className="preview">
      <img src={src} alt={label} />
      <figcaption>
        <strong>{label}</strong>
        <span>{filename}</span>
      </figcaption>
    </figure>
  )
}

export default function EmbedPage({ defaultPublicKey = '' }) {
  const [cover, setCover] = useState(null)
  const [image, setImage] = useState(null)
  const [coverError, setCoverError] = useState(null)
  const [publicKey, setPublicKey] = useState(defaultPublicKey)
  const [message, setMessage] = useState('')
  const [method, setMethod] = useState('lsbmr')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  useEffect(() => () => releaseImage(image), [image])

  async function handleCover(file) {
    setResult(null)
    if (!ACCEPTED_TYPES.includes(file.type)) {
      setCover(null)
      setImage(null)
      setCoverError('Cover harus berformat PNG atau BMP (lossless).')
      return
    }
    setCoverError(null)
    try {
      setImage(await readImageInfo(file))
      setCover(file)
    } catch (err) {
      setCover(null)
      setImage(null)
      setCoverError(err.message)
    }
  }

  async function handlePublicKeyFile(event) {
    const file = event.target.files?.[0]
    if (file) setPublicKey((await file.text()).trim())
    event.target.value = ''
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    try {
      setResult({ ...(await embedMessage({ cover, publicKey, message, method })), method })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleReset() {
    setCover(null)
    setImage(null)
    setCoverError(null)
    setPublicKey(defaultPublicKey)
    setMessage('')
    setMethod('lsbmr')
    setError(null)
    setResult(null)
  }

  const used = utf8Length(message)
  const capacity = image ? capacityBytes(image.width, image.height) : 0
  const ready = cover && publicKey.trim() && message && used <= capacity

  return (
    <div className="stack">
      <header className="page-header">
        <p className="eyebrow">Langkah 2 · Pengirim</p>
        <h1>
          Enkripsi dan <span className="accent">sisipkan pesan</span>
        </h1>
        <p className="lead">
          Pesan dienkripsi dengan ChaCha20-Poly1305 memakai kunci turunan ECDH X25519 + HKDF, lalu
          disisipkan ke cover image dengan LSB Matching Revisited (encrypt-then-embed).
        </p>
      </header>

      <div className="split">
        <form className="stack stack--tight" onSubmit={handleSubmit}>
          <Card title="1 · Cover image" subtitle="Format lossless (PNG/BMP), citra RGB 8 bit per kanal.">
            <Dropzone
              label="Seret file ke sini atau pilih file"
              hint="PNG atau BMP · maks 10 MB"
              accept={ACCEPTED_TYPES.join(',')}
              onFile={handleCover}
            />
            {coverError && <Callout kind="danger">{coverError}</Callout>}
            {cover && image && (
              <FileChip
                name={cover.name}
                meta={`${image.width} × ${image.height} px · ${formatNumber(image.width * image.height * 3)} kanal`}
              />
            )}
          </Card>

          <Card title="2 · Public key penerima (pk_R)" subtitle="Tempel pk_R yang dibagikan penerima, atau muat dari file .pub.">
            <input
              className="input input--mono"
              aria-label="Public key penerima"
              placeholder="64 karakter hex"
              value={publicKey}
              onChange={(event) => setPublicKey(event.target.value)}
              spellCheck={false}
              autoComplete="off"
            />
            <label className="button button--secondary file-button">
              <input type="file" accept=".pub,text/plain" aria-label="Muat dari file .pub" onChange={handlePublicKeyFile} />
              Muat dari file .pub
            </label>
          </Card>

          <Card title="3 · Pesan rahasia" subtitle="Teks UTF-8. Panjang pesan menentukan kapasitas yang terpakai.">
            <textarea
              className="input"
              aria-label="Pesan rahasia"
              rows={4}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
            />
            <CapacityMeter used={used} capacity={capacity} />
          </Card>

          <Card title="4 · Metode penyisipan" subtitle="LSB replacement hanya dipakai sebagai pembanding eksperimen.">
            <Segmented label="Metode penyisipan" name="method" options={METHODS} value={method} onChange={setMethod} />
          </Card>

          {error && (
            <Callout kind="danger" title="Penyisipan gagal">
              {error}
            </Callout>
          )}

          <div className="actions">
            <Button type="submit" loading={loading} disabled={!ready}>
              Enkripsi & sisipkan
            </Button>
            <Button variant="secondary" onClick={handleReset}>
              Reset
            </Button>
          </div>
        </form>

        <aside className="stack stack--tight">
          <Card title="Hasil penyisipan" subtitle="Cover dan stego ditampilkan berdampingan untuk membandingkan perubahan visual.">
            {result ? (
              <>
                <div className="preview-pair">
                  <Preview src={image.url} label="Cover" filename={cover.name} />
                  <Preview src={`data:image/png;base64,${result.stego_png}`} label="Stego" filename={stegoName(cover.name)} />
                </div>
                <div className="metric-row">
                  <MetricTile label="MSE" value={formatNumber(result.metrics.mse, 4)} note="↓ lebih baik" />
                  <MetricTile label="PSNR" value={formatPsnr(result.metrics.psnr)} note="↑ lebih baik" />
                  <MetricTile label="SSIM" value={formatNumber(result.metrics.ssim, 4)} note="maks 1,0" />
                </div>
                <dl className="detail">
                  <div><dt>Metode</dt><dd>{METHOD_NAMES[result.method]}</dd></div>
                  <div><dt>Payload</dt><dd>{`${formatNumber(result.payload_size)} B`}</dd></div>
                  <div><dt>Kunci</dt><dd>k_enc & k_pos (HKDF-SHA256)</dd></div>
                  <div><dt>Nonce</dt><dd>12 B acak</dd></div>
                  <div><dt>Ephemeral sk_E</dt><dd>dihapus setelah enkripsi</dd></div>
                </dl>
                <Button
                  className="button--block"
                  onClick={() => downloadBlob(stegoName(cover.name), base64ToBlob(result.stego_png))}
                >
                  {`Unduh ${stegoName(cover.name)}`}
                </Button>
              </>
            ) : (
              <p className="empty">Hasil muncul di sini setelah pesan disisipkan.</p>
            )}
          </Card>

          <Callout kind="warn" title="Jangan kompres ulang">
            Kirim file PNG apa adanya. Kompresi JPEG atau resize oleh aplikasi chat akan merusak bit
            pesan sehingga tag Poly1305 gagal diverifikasi.
          </Callout>
        </aside>
      </div>
    </div>
  )
}