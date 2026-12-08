import { fireEvent, render, screen, within } from '@testing-library/react'

import { ApiError, extractMessage } from '../../api/client.js'
import ExtractPage from '../ExtractPage.jsx'

vi.mock('../../api/client.js', async (importOriginal) => ({
  ...(await importOriginal()),
  extractMessage: vi.fn(),
}))

const SK = '77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a'
const PLAINTEXT = 'Rapat dipindah ke Gedung BF lantai 3, pukul 10.00 WITA.'
const stego = new File(['png'], 'stego_lena.png', { type: 'image/png' })
const ACCEPTED = { status: 'accepted', message: PLAINTEXT, reason: null }

beforeEach(() => {
  extractMessage.mockReset().mockResolvedValue(ACCEPTED)
})

const submitButton = () => screen.getByRole('button', { name: 'Ekstrak & dekripsi' })
const keyInput = () => screen.getByLabelText('Secret key penerima')

function chooseStego(file = stego) {
  fireEvent.change(screen.getByLabelText('Seret stego-image ke sini atau pilih file'), {
    target: { files: [file] },
  })
}

function extract(response = ACCEPTED) {
  extractMessage.mockResolvedValue(response)
  render(<ExtractPage defaultSecretKey={SK} />)
  chooseStego()
  fireEvent.click(submitButton())
}

describe('ExtractPage', () => {
  it('sk_R terisi dari induk dalam keadaan tersamar; tombol menunggu stego', () => {
    render(<ExtractPage defaultSecretKey={SK} />)

    expect(keyInput()).toHaveValue(SK)
    expect(keyInput()).toHaveAttribute('type', 'password')
    expect(submitButton()).toBeDisabled()
  })

  it('Tampilkan membuka sk_R', () => {
    render(<ExtractPage defaultSecretKey={SK} />)

    fireEvent.click(screen.getByRole('button', { name: 'Tampilkan' }))

    expect(keyInput()).toHaveAttribute('type', 'text')
    expect(screen.getByRole('button', { name: 'Sembunyikan' })).toBeInTheDocument()
  })

  it('memilih stego PNG menampilkan nama dan ukuran berkas', () => {
    render(<ExtractPage />)

    chooseStego()

    expect(screen.getByText('stego_lena.png')).toBeInTheDocument()
    expect(screen.getByText('PNG · 3 B')).toBeInTheDocument()
  })

  it('selain PNG ditolak', () => {
    render(<ExtractPage defaultSecretKey={SK} />)

    chooseStego(new File(['x'], 'stego.bmp', { type: 'image/bmp' }))

    expect(screen.getByRole('alert')).toHaveTextContent('PNG')
    expect(submitButton()).toBeDisabled()
  })

  it('muat sk_R dari file .key', async () => {
    render(<ExtractPage />)

    fireEvent.change(screen.getByLabelText('Muat dari file .key'), {
      target: { files: [new File([`${SK}\n`], 'sk_R.key', { type: 'text/plain' })] },
    })

    expect(await screen.findByDisplayValue(SK)).toBeInTheDocument()
  })

  it('mengirim stego, sk_R, dan metode ke API', async () => {
    render(<ExtractPage defaultSecretKey={SK} />)
    chooseStego()
    fireEvent.click(screen.getByRole('radio', { name: 'LSB replacement' }))

    fireEvent.click(submitButton())

    expect(extractMessage).toHaveBeenCalledWith({ stego, secretKey: SK, method: 'lsb' })
    expect(await screen.findByRole('region', { name: 'Pesan berhasil dibuka' })).toBeInTheDocument()
  })

  it('state A: plaintext, badge valid, panjang pesan, dan tombol salin', async () => {
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockResolvedValue() },
      configurable: true,
    })
    extract()

    const card = await screen.findByRole('region', { name: 'Pesan berhasil dibuka' })
    expect(within(card).getByText(PLAINTEXT)).toBeInTheDocument()
    expect(within(card).getByText('Tag valid · diterima')).toBeInTheDocument()
    expect(within(card).getByText('55 B')).toBeInTheDocument()

    fireEvent.click(within(card).getByRole('button', { name: 'Salin pesan' }))
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(PLAINTEXT)
    expect(await within(card).findByRole('button', { name: 'Tersalin' })).toBeInTheDocument()
  })

  it('state B (tag gagal): ditolak tanpa plaintext, penyebab terkait kunci/manipulasi', async () => {
    extract({ status: 'rejected', message: null, reason: 'authentication_failed' })

    const card = await screen.findByRole('region', { name: 'Pesan ditolak' })
    expect(card).toHaveClass('card--danger')
    expect(within(card).getByText('Tag tidak valid · ditolak')).toBeInTheDocument()
    expect(within(card).getByText(/Secret key tidak cocok/)).toBeInTheDocument()
    expect(screen.queryByRole('region', { name: 'Pesan berhasil dibuka' })).not.toBeInTheDocument()
  })

  it('state B (header tidak valid): penyebab terkait metode atau berkas', async () => {
    extract({ status: 'rejected', message: null, reason: 'invalid_stego' })

    const card = await screen.findByRole('region', { name: 'Pesan ditolak' })
    expect(within(card).getByText('Header tidak valid · ditolak')).toBeInTheDocument()
    expect(within(card).getByText(/Metode penyisipan berbeda/)).toBeInTheDocument()
  })

  it('Coba kunci lain mengosongkan sk_R dan hasil', async () => {
    extract({ status: 'rejected', message: null, reason: 'authentication_failed' })
    const card = await screen.findByRole('region', { name: 'Pesan ditolak' })

    fireEvent.click(within(card).getByRole('button', { name: 'Coba kunci lain' }))

    expect(keyInput()).toHaveValue('')
    expect(screen.queryByRole('region', { name: 'Pesan ditolak' })).not.toBeInTheDocument()
  })

  it('error dari server ditampilkan sebagai alert', async () => {
    extractMessage.mockRejectedValue(new ApiError(400, 'secret key harus 32 byte hex'))
    render(<ExtractPage defaultSecretKey="abc" />)
    chooseStego()

    fireEvent.click(submitButton())

    expect(await screen.findByRole('alert')).toHaveTextContent('secret key harus 32 byte hex')
  })
})