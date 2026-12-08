import { fireEvent, render, screen, within } from '@testing-library/react'

import { ApiError, embedMessage } from '../../api/client.js'
import { downloadBlob } from '../../lib/download.js'
import { readImageInfo } from '../../lib/image.js'
import EmbedPage from '../EmbedPage.jsx'

vi.mock('../../api/client.js', async (importOriginal) => ({
  ...(await importOriginal()),
  embedMessage: vi.fn(),
}))
vi.mock('../../lib/download.js', () => ({ downloadBlob: vi.fn() }))
vi.mock('../../lib/image.js', () => ({ readImageInfo: vi.fn(), releaseImage: vi.fn() }))

const PK = '8f3a1c7e52bd09e4a6f13d287c90e5b42d61f8a30b7c94e25a1fc836de074b19'
const cover = new File(['png'], 'lena_512.png', { type: 'image/png' })
const RESULT = {
  stego_png: btoa('stego'),
  payload_size: 68,
  capacity: 98240,
  metrics: { mse: 0.0005, psnr: 81.62, ssim: 0.99998 },
}

beforeEach(() => {
  embedMessage.mockReset().mockResolvedValue(RESULT)
  downloadBlob.mockReset()
  readImageInfo.mockReset().mockResolvedValue({ width: 512, height: 512, url: 'blob:cover' })
})

const submitButton = () => screen.getByRole('button', { name: 'Enkripsi & sisipkan' })

async function chooseCover(file = cover) {
  fireEvent.change(screen.getByLabelText('Seret file ke sini atau pilih file'), { target: { files: [file] } })
  return screen.findByText(file.name)
}

function typeMessage(text) {
  fireEvent.change(screen.getByLabelText('Pesan rahasia'), { target: { value: text } })
}

async function fillForm() {
  render(<EmbedPage defaultPublicKey={PK} />)
  await chooseCover()
  typeMessage('Halo')
}

describe('EmbedPage', () => {
  it('pk_R terisi dari induk dan tombol nonaktif sebelum form lengkap', () => {
    render(<EmbedPage defaultPublicKey={PK} />)

    expect(screen.getByLabelText('Public key penerima')).toHaveValue(PK)
    expect(submitButton()).toBeDisabled()
  })

  it('memilih cover menampilkan ukuran dan kapasitas', async () => {
    render(<EmbedPage />)

    await chooseCover()

    expect(screen.getByText('512 × 512 px · 786.432 kanal')).toBeInTheDocument()
    expect(screen.getByText('0 B dari 98.240 B')).toBeInTheDocument()
  })

  it('format selain PNG/BMP ditolak tanpa membaca citra', () => {
    render(<EmbedPage />)

    fireEvent.change(screen.getByLabelText('Seret file ke sini atau pilih file'), {
      target: { files: [new File(['x'], 'foto.jpg', { type: 'image/jpeg' })] },
    })

    expect(screen.getByRole('alert')).toHaveTextContent('PNG atau BMP')
    expect(readImageInfo).not.toHaveBeenCalled()
  })

  it('kapasitas terpakai dihitung dalam byte UTF-8', async () => {
    await fillForm()

    typeMessage('Halo 🔐')

    expect(screen.getByText('9 B dari 98.240 B')).toBeInTheDocument()
    expect(submitButton()).toBeEnabled()
  })

  it('pesan melebihi kapasitas: peringatan dan tombol nonaktif', async () => {
    readImageInfo.mockResolvedValue({ width: 32, height: 32, url: 'blob:kecil' })
    render(<EmbedPage defaultPublicKey={PK} />)
    await chooseCover()

    typeMessage('x'.repeat(321))

    expect(screen.getByText(/melebihi kapasitas/)).toBeInTheDocument()
    expect(submitButton()).toBeDisabled()
  })

  it('muat pk_R dari file .pub', async () => {
    render(<EmbedPage />)

    fireEvent.change(screen.getByLabelText('Muat dari file .pub'), {
      target: { files: [new File([`${PK}\n`], 'pk_R.pub', { type: 'text/plain' })] },
    })

    expect(await screen.findByDisplayValue(PK)).toBeInTheDocument()
  })

  it('mengirim semua isian ke API dengan metode yang dipilih', async () => {
    await fillForm()
    fireEvent.click(screen.getByRole('radio', { name: 'LSB replacement (pembanding)' }))

    fireEvent.click(submitButton())

    expect(embedMessage).toHaveBeenCalledWith({ cover, publicKey: PK, message: 'Halo', method: 'lsb' })
    expect(await screen.findByText('LSB replacement')).toBeInTheDocument()
  })

  it('hasil: metrik tampil berformat dan stego bisa diunduh', async () => {
    await fillForm()
    fireEvent.click(submitButton())

    const psnr = await screen.findByRole('group', { name: 'PSNR' })
    const result = screen.getByRole('region', { name: 'Hasil penyisipan' })
    expect(within(psnr).getByText('81,62 dB')).toBeInTheDocument()
    expect(within(result).getByRole('img', { name: 'Stego' })).toHaveAttribute(
      'src', `data:image/png;base64,${RESULT.stego_png}`,
    )

    fireEvent.click(within(result).getByRole('button', { name: 'Unduh stego_lena_512.png' }))

    const [filename, blob] = downloadBlob.mock.calls[0]
    expect(filename).toBe('stego_lena_512.png')
    expect(await blob.text()).toBe('stego')
  })

  it('PSNR null ditampilkan sebagai tak hingga', async () => {
    embedMessage.mockResolvedValue({ ...RESULT, metrics: { mse: 0, psnr: null, ssim: 1 } })
    await fillForm()

    fireEvent.click(submitButton())

    expect(await screen.findByText('∞ dB')).toBeInTheDocument()
  })

  it('error dari server ditampilkan sebagai alert', async () => {
    embedMessage.mockRejectedValue(new ApiError(400, 'citra harus RGB tanpa alpha'))
    await fillForm()

    fireEvent.click(submitButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('citra harus RGB tanpa alpha')
  })
})