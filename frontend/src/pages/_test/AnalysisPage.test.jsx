import { fireEvent, render, screen, within } from '@testing-library/react'

import { ApiError } from '../../api/client.js'
import { runAnalysis } from '../../lib/analysis.js'
import { downloadText } from '../../lib/download.js'
import { readImageInfo } from '../../lib/image.js'
import AnalysisPage from '../AnalysisPage.jsx'

vi.mock('../../lib/analysis.js', async (importOriginal) => ({
  ...(await importOriginal()),
  runAnalysis: vi.fn(),
}))
vi.mock('../../lib/download.js', () => ({ downloadText: vi.fn() }))
vi.mock('../../lib/image.js', () => ({ readImageInfo: vi.fn(), releaseImage: vi.fn() }))

const cover = new File(['png'], 'astronaut.png', { type: 'image/png' })

const robustness = (ber) => [
  { attack: 'tanpa_serangan', ber: 0, recovered: true },
  { attack: 'jpeg_q95', ber, recovered: false },
  { attack: 'noise_sigma_1', ber: 0.312, recovered: false },
  { attack: 'crop_10_persen', ber: 0.501, recovered: false },
]
const crypto = [
  { scenario: 'kunci_benar', status: 'accepted', expected: 'accepted' },
  { scenario: 'kunci_salah', status: 'rejected', expected: 'rejected' },
  { scenario: 'bit_ciphertext_dibalik', status: 'rejected', expected: 'rejected' },
  { scenario: 'nonce_header_diubah', status: 'rejected', expected: 'rejected' },
  { scenario: 'kirim_ulang', status: 'accepted', expected: 'accepted' },
]
const RESULTS = {
  lsb: {
    payloadSize: 49184,
    metrics: { mse: 0.25, psnr: 54.15, ssim: 0.9993 },
    steganalysis: { chi_square_pvalue: 0, rs_estimate: 0.512 },
    robustness: robustness(0.478),
    crypto,
  },
  lsbmr: {
    payloadSize: 49184,
    metrics: { mse: 0.1875, psnr: 55.4, ssim: 0.9995 },
    steganalysis: { chi_square_pvalue: 0, rs_estimate: 0.057 },
    robustness: robustness(0.466),
    crypto,
  },
}

beforeEach(() => {
  runAnalysis.mockReset().mockResolvedValue(RESULTS)
  downloadText.mockReset()
  readImageInfo.mockReset().mockResolvedValue({ width: 512, height: 512, url: 'blob:cover' })
})

const runButton = () => screen.getByRole('button', { name: 'Jalankan semua pengujian' })

async function chooseCover() {
  fireEvent.change(screen.getByLabelText('Seret cover ke sini atau pilih file'), { target: { files: [cover] } })
  return screen.findByText('Cover · 512 × 512 px')
}

async function runAll() {
  render(<AnalysisPage />)
  await chooseCover()
  fireEvent.click(runButton())
  return screen.findByRole('table', { name: 'Imperceptibility' })
}

const rowOf = (tableName, label) =>
  within(screen.getByRole('table', { name: tableName })).getByRole('row', { name: new RegExp(`^${label}`) })

describe('AnalysisPage', () => {
  it('tombol menunggu cover; cover terpilih ditampilkan sebagai chip', async () => {
    render(<AnalysisPage />)
    expect(runButton()).toBeDisabled()

    await chooseCover()

    expect(screen.getByText('astronaut.png')).toBeInTheDocument()
    expect(runButton()).toBeEnabled()
  })

  it.each([
    ['50%', 49120],
    ['10%', 9824],
    ['100%', 98240],
  ])('rasio %s menghasilkan pesan %i byte', async (label, length) => {
    render(<AnalysisPage />)
    await chooseCover()
    fireEvent.click(screen.getByRole('radio', { name: label }))

    fireEvent.click(runButton())

    expect(runAnalysis).toHaveBeenCalledWith({ cover, message: 'A'.repeat(length) })
    await screen.findByRole('table', { name: 'Imperceptibility' })
  })

  it('imperceptibility: satu baris per metode dengan angka berformat', async () => {
    await runAll()

    expect(rowOf('Imperceptibility', 'LSB replacement')).toHaveTextContent('54,15')
    expect(rowOf('Imperceptibility', 'LSBMR')).toHaveTextContent('0,1875')
  })

  it('security: status mengikuti ambang deteksi', async () => {
    await runAll()

    expect(within(rowOf('Security (steganalisis)', 'LSB replacement')).getByText('Terdeteksi')).toBeInTheDocument()
    expect(within(rowOf('Security (steganalisis)', 'LSBMR')).getByText('Lolos')).toBeInTheDocument()
  })

  it('kriptografi: replay ditandai sebagai batasan', async () => {
    await runAll()

    expect(within(rowOf('Kriptografi', 'Kunci salah')).getAllByText('Ditolak')).toHaveLength(2)
    expect(within(rowOf('Kriptografi', 'Kirim ulang')).getAllByText('Diterima (replay)')).toHaveLength(2)
  })

  it('robustness: BER dalam persen dan status pulih per metode', async () => {
    await runAll()

    const jpeg = rowOf('Robustness', 'Kompresi JPEG Q95')
    expect(jpeg).toHaveTextContent('47,8%')
    expect(jpeg).toHaveTextContent('46,6%')
    expect(within(rowOf('Robustness', 'Tanpa serangan')).getAllByText('Ya')).toHaveLength(2)
  })

  it('filter menampilkan satu aspek saja', async () => {
    await runAll()

    fireEvent.click(screen.getByRole('radio', { name: 'Kriptografi' }))

    expect(screen.getByRole('table', { name: 'Kriptografi' })).toBeInTheDocument()
    expect(screen.queryByRole('table', { name: 'Imperceptibility' })).not.toBeInTheDocument()
    expect(screen.queryByRole('table', { name: 'Robustness' })).not.toBeInTheDocument()
  })

  it('ekspor CSV mengunduh hasil sebagai berkas', async () => {
    await runAll()

    fireEvent.click(screen.getByRole('button', { name: 'Ekspor CSV' }))

    const [filename, csv] = downloadText.mock.calls[0]
    expect(filename).toBe('hasil-analisis-astronaut-50.csv')
    expect(csv.split('\n')[0]).toBe('metode,aspek,metrik,nilai')
  })

  it('error dari server ditampilkan sebagai alert', async () => {
    runAnalysis.mockRejectedValue(new ApiError(400, 'pesan melebihi kapasitas'))
    render(<AnalysisPage />)
    await chooseCover()

    fireEvent.click(runButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('pesan melebihi kapasitas')
  })
})