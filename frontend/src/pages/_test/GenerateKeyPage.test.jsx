import { fireEvent, render, screen, within } from '@testing-library/react'
import { useState } from 'react'

import { ApiError, generateKeyPair } from '../../api/client.js'
import { downloadText } from '../../lib/download.js'
import GenerateKeyPage from '../GenerateKeyPage.jsx'

vi.mock('../../api/client.js', async (importOriginal) => ({
  ...(await importOriginal()),
  generateKeyPair: vi.fn(),
}))
vi.mock('../../lib/download.js', () => ({ downloadText: vi.fn() }))

const KEYS = {
  public_key: '8f3a1c7e52bd09e4a6f13d287c90e5b42d61f8a30b7c94e25a1fc836de074b19',
  secret_key: '77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a',
}

function Harness() {
  const [keyPair, setKeyPair] = useState(null)
  return <GenerateKeyPage keyPair={keyPair} onKeyPairChange={setKeyPair} />
}

async function generate() {
  render(<Harness />)
  fireEvent.click(screen.getByRole('button', { name: 'Bangkitkan pasangan kunci' }))
  return screen.findByRole('region', { name: 'Public key (pk_R)' })
}

beforeEach(() => {
  generateKeyPair.mockReset().mockResolvedValue(KEYS)
  downloadText.mockReset()
})

describe('GenerateKeyPage', () => {
  it('sebelum dibangkitkan, kartu kunci belum ada', () => {
    render(<Harness />)

    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('Bangkitkan pasangan kunci X25519')
    expect(screen.queryByRole('region', { name: 'Public key (pk_R)' })).not.toBeInTheDocument()
    expect(screen.queryByRole('region', { name: 'Secret key (sk_R)' })).not.toBeInTheDocument()
  })

  it('setelah dibangkitkan, pk_R tampil berkelompok dan status berhasil', async () => {
    const card = await generate()

    expect(generateKeyPair).toHaveBeenCalledTimes(1)
    expect(within(card).getByText('8f3a 1c7e 52bd 09e4 a6f1 3d28 7c90 e5b4 2d61 f8a3 0b7c 94e2 5a1f c836 de07 4b19')).toBeInTheDocument()
    expect(screen.getByText('Berhasil dibangkitkan')).toBeInTheDocument()
  })

  it('sk_R tersamar sampai tombol Tampilkan ditekan', async () => {
    await generate()
    const card = screen.getByRole('region', { name: 'Secret key (sk_R)' })
    expect(card).not.toHaveTextContent('7707 6d0a')

    fireEvent.click(within(card).getByRole('button', { name: 'Tampilkan' }))

    expect(card).toHaveTextContent('7707 6d0a')
    expect(within(card).getByRole('button', { name: 'Sembunyikan' })).toBeInTheDocument()
  })

  it('selama menunggu server, tombol nonaktif', async () => {
    let resolve
    generateKeyPair.mockReturnValue(new Promise((r) => { resolve = r }))
    render(<Harness />)

    fireEvent.click(screen.getByRole('button', { name: 'Bangkitkan pasangan kunci' }))

    expect(screen.getByRole('button', { name: 'Memproses…' })).toBeDisabled()
    resolve(KEYS)
    expect(await screen.findByRole('button', { name: 'Bangkitkan pasangan kunci' })).toBeEnabled()
  })

  it('error dari server ditampilkan sebagai alert tanpa kartu kunci', async () => {
    generateKeyPair.mockRejectedValue(new ApiError(0, 'Server tidak dapat dihubungi.'))
    render(<Harness />)

    fireEvent.click(screen.getByRole('button', { name: 'Bangkitkan pasangan kunci' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Server tidak dapat dihubungi.')
    expect(screen.queryByRole('region', { name: 'Public key (pk_R)' })).not.toBeInTheDocument()
  })

  it('Salin menyalin hex mentah pk_R ke clipboard', async () => {
    const writeText = vi.fn().mockResolvedValue()
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true })
    const card = await generate()

    fireEvent.click(within(card).getByRole('button', { name: 'Salin' }))

    expect(writeText).toHaveBeenCalledWith(KEYS.public_key)
    expect(await within(card).findByRole('button', { name: 'Tersalin' })).toBeInTheDocument()
  })

  it.each([
    ['Public key (pk_R)', 'Unduh pk_R.pub', 'pk_R.pub', KEYS.public_key],
    ['Secret key (sk_R)', 'Unduh sk_R.key', 'sk_R.key', KEYS.secret_key],
  ])('kartu %s: tombol unduh menyimpan file %s', async (cardName, buttonName, filename, hex) => {
    await generate()
    const card = screen.getByRole('region', { name: cardName })

    fireEvent.click(within(card).getByRole('button', { name: buttonName }))

    expect(downloadText).toHaveBeenCalledWith(filename, hex)
  })

  it('kunci yang sudah ada (dari induk) langsung ditampilkan', () => {
    render(<GenerateKeyPage keyPair={KEYS} onKeyPairChange={() => {}} />)

    expect(screen.getByRole('region', { name: 'Public key (pk_R)' })).toBeInTheDocument()
  })
})