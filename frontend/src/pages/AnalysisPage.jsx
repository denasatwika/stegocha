// Layar Figma: 04 · Analisis & Pengujian
// TODO:
// - pilih cover + stego, tombol "Jalankan semua pengujian"
// - tabel Imperceptibility, Security, Kriptografi, Robustness (LSB vs LSBMR)
// - ekspor CSV

// Layar Figma: 04 · Analisis & Pengujian
import { useEffect, useState } from 'react'

import Badge from '../components/Badge.jsx'
import Button from '../components/Button.jsx'
import Callout from '../components/Callout.jsx'
import Card from '../components/Card.jsx'
import DataTable from '../components/DataTable.jsx'
import Dropzone from '../components/Dropzone.jsx'
import FileChip from '../components/FileChip.jsx'
import Segmented from '../components/Segmented.jsx'
import { CHI_SQUARE_THRESHOLD, METHODS, RS_THRESHOLD, isDetected, messageForRatio, runAnalysis, toCsv } from '../lib/analysis.js'
import { downloadText } from '../lib/download.js'
import { formatNumber } from '../lib/format.js'
import { readImageInfo, releaseImage } from '../lib/image.js'

const RATIOS = [
  { value: '0.1', label: '10%' },
  { value: '0.5', label: '50%' },
  { value: '1', label: '100%' },
]
const VIEWS = [
  { value: 'all', label: 'Semua' },
  { value: 'imperceptibility', label: 'Imperceptibility' },
  { value: 'security', label: 'Security' },
  { value: 'crypto', label: 'Kriptografi' },
  { value: 'robustness', label: 'Robustness' },
]
const METHOD_LABELS = { lsb: 'LSB replacement', lsbmr: 'LSBMR (usulan)' }
const ATTACK_LABELS = {
  tanpa_serangan: 'Tanpa serangan',
  jpeg_q95: 'Kompresi JPEG Q95',
  noise_sigma_1: 'Gaussian noise σ = 1',
  crop_10_persen: 'Crop 10%',
}
const SCENARIO_LABELS = {
  kunci_benar: 'Kunci benar, stego utuh',
  kunci_salah: 'Kunci salah (sk_R lain)',
  bit_ciphertext_dibalik: 'Satu bit ciphertext dibalik',
  nonce_header_diubah: 'Nonce di header diubah',
  kirim_ulang: 'Kirim ulang stego yang sama',
}

function CryptoBadge({ row }) {
  if (row.status !== row.expected) return <Badge status="danger">Tidak sesuai harapan</Badge>
  if (row.scenario === 'kirim_ulang') return <Badge status="warning">Diterima (replay)</Badge>
  return row.status === 'accepted'
    ? <Badge status="success">Diterima</Badge>
    : <Badge status="danger">Ditolak</Badge>
}

function BerCell({ row }) {
  return (
    <span className="cell-pair">
      {`${formatNumber(row.ber * 100, 1)}%`}
      <Badge status={row.recovered ? 'success' : 'danger'}>{row.recovered ? 'Ya' : 'Tidak'}</Badge>
    </span>
  )
}

const methodColumn = { header: 'Metode', render: (row) => METHOD_LABELS[row.method] }
const perMethod = (render) => METHODS.map((method) => ({
  header: METHOD_LABELS[method],
  render: (row) => render(row[method]),
}))

function ResultCards({ results, view }) {
  const methodRows = METHODS.map((method) => ({ method, ...results[method] }))
  const show = (name) => view === 'all' || view === name
  // Baris skenario/serangan disusun dari hasil LSB; urutannya sama untuk kedua metode.
  const cryptoRows = results.lsb.crypto.map((row, index) => ({
    scenario: row.scenario,
    lsb: row,
    lsbmr: results.lsbmr.crypto[index],
  }))
  const attackRows = results.lsb.robustness.map((row, index) => ({
    attack: row.attack,
    lsb: row,
    lsbmr: results.lsbmr.robustness[index],
  }))

  return (
    <div className="grid-2 grid-2--start">
      {show('imperceptibility') && (
        <Card title="Imperceptibility" subtitle="Cover vs stego. Target: PSNR di atas 40 dB, SSIM mendekati 1.">
          <DataTable
            caption="Imperceptibility"
            rowKey={(row) => row.method}
            rows={methodRows}
            columns={[
              methodColumn,
              { header: 'MSE', numeric: true, render: (row) => formatNumber(row.metrics.mse, 4) },
              { header: 'PSNR (dB)', numeric: true, render: (row) => (row.metrics.psnr === null ? '∞' : formatNumber(row.metrics.psnr, 2)) },
              { header: 'SSIM', numeric: true, render: (row) => formatNumber(row.metrics.ssim, 4) },
            ]}
          />
          <p className="table-note">LSBMR rata-rata mengubah 0,375 nilai per bit pesan, dibanding 0,5 pada LSB replacement.</p>
        </Card>
      )}

      {show('security') && (
        <Card title="Security (steganalisis)" subtitle="Chi-square attack dan RS analysis pada rasio penyisipan yang sama.">
          <DataTable
            caption="Security (steganalisis)"
            rowKey={(row) => row.method}
            rows={methodRows}
            columns={[
              methodColumn,
              { header: 'p-value χ²', numeric: true, render: (row) => formatNumber(row.steganalysis.chi_square_pvalue, 4) },
              { header: 'Estimasi RS', numeric: true, render: (row) => formatNumber(row.steganalysis.rs_estimate, 4) },
              {
                header: 'Status',
                render: (row) => (isDetected(row.steganalysis)
                  ? <Badge status="danger">Terdeteksi</Badge>
                  : <Badge status="success">Lolos</Badge>),
              },
            ]}
          />
          <p className="table-note">
            {`Terdeteksi bila p-value χ² > ${formatNumber(CHI_SQUARE_THRESHOLD, 2)} atau estimasi RS ≥ ${formatNumber(RS_THRESHOLD, 2)}.`}
          </p>
        </Card>
      )}

      {show('crypto') && (
        <Card title="Kriptografi" subtitle="Skenario serangan terhadap autentikasi ChaCha20-Poly1305.">
          <DataTable
            caption="Kriptografi"
            rowKey={(row) => row.scenario}
            rows={cryptoRows}
            columns={[
              { header: 'Skenario', render: (row) => SCENARIO_LABELS[row.scenario] },
              ...perMethod((row) => <CryptoBadge row={row} />),
            ]}
          />
          <p className="table-note">Poly1305 menjamin integritas, tetapi tidak mencegah replay. Catat sebagai batasan sistem.</p>
        </Card>
      )}

      {show('robustness') && (
        <Card title="Robustness" subtitle="Bit error rate (BER) dan status pemulihan pesan setelah manipulasi stego-image.">
          <DataTable
            caption="Robustness"
            rowKey={(row) => row.attack}
            rows={attackRows}
            columns={[
              { header: 'Serangan', render: (row) => ATTACK_LABELS[row.attack] },
              ...perMethod((row) => <BerCell row={row} />),
            ]}
          />
          <Callout kind="info">
            Kegagalan ini perilaku yang diharapkan: skema bersifat fragile, sehingga manipulasi sekecil
            apa pun terdeteksi oleh tag Poly1305.
          </Callout>
        </Card>
      )}
    </div>
  )
}

export default function AnalysisPage() {
  const [cover, setCover] = useState(null)
  const [image, setImage] = useState(null)
  const [coverError, setCoverError] = useState(null)
  const [ratio, setRatio] = useState('0.5')
  const [view, setView] = useState('all')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [results, setResults] = useState(null)

  useEffect(() => () => releaseImage(image), [image])

  async function handleCover(file) {
    setResults(null)
    if (!['image/png', 'image/bmp'].includes(file.type)) {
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

  async function handleRun() {
    setLoading(true)
    setError(null)
    setResults(null)
    try {
      const message = messageForRatio(image.width, image.height, Number(ratio))
      setResults(await runAnalysis({ cover, message }))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleExport() {
    const base = cover.name.replace(/\.[^.]+$/, '')
    downloadText(`hasil-analisis-${base}-${Number(ratio) * 100}.csv`, toCsv(results))
  }

  return (
    <div className="stack">
      <header className="page-header">
        <p className="eyebrow">Evaluasi</p>
        <h1>
          Analisis & <span className="accent">pengujian</span>
        </h1>
        <p className="lead">
          Membandingkan LSBMR (usulan) dengan LSB replacement (paper acuan) pada empat aspek:
          imperceptibility, keamanan terhadap steganalisis, kriptografi, dan robustness.
        </p>
      </header>

      <Card title="Data uji" subtitle="Satu cover disisipi pesan berukuran sama dengan kedua metode, lalu keempat pengujian dijalankan untuk masing-masing stego.">
        <div className="grid-2">
          <Dropzone
            label="Seret cover ke sini atau pilih file"
            hint="PNG atau BMP · disarankan citra natural 512 × 512"
            accept="image/png,image/bmp"
            onFile={handleCover}
          />
          <div className="stack stack--tight">
            {cover && image
              ? <FileChip name={cover.name} meta={`Cover · ${image.width} × ${image.height} px`} />
              : <p className="empty empty--compact">Belum ada cover.</p>}
            <div className="inline-field">
              <span className="field-label">Rasio penyisipan</span>
              <Segmented label="Rasio penyisipan" name="ratio" options={RATIOS} value={ratio} onChange={setRatio} />
            </div>
          </div>
        </div>
        {coverError && <Callout kind="danger">{coverError}</Callout>}
        <div className="actions">
          <Button loading={loading} disabled={!cover} onClick={handleRun}>
            Jalankan semua pengujian
          </Button>
          <Button variant="secondary" disabled={!results} onClick={handleExport}>
            Ekspor CSV
          </Button>
        </div>
      </Card>

      {error && (
        <Callout kind="danger" title="Pengujian gagal">
          {error}
        </Callout>
      )}

      {results && (
        <>
          <Segmented label="Tampilkan aspek" name="view" options={VIEWS} value={view} onChange={setView} />
          <ResultCards results={results} view={view} />
        </>
      )}
    </div>
  )
}
