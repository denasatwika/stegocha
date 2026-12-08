import { fireEvent, render, screen } from '@testing-library/react'

import CopyButton from '../CopyButton.jsx'

describe('CopyButton', () => {
  beforeEach(() => {
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: vi.fn().mockResolvedValue() },
      configurable: true,
    })
  })

  it('menyalin teks lalu labelnya berubah menjadi Tersalin', async () => {
    render(<CopyButton text="rahasia" />)

    fireEvent.click(screen.getByRole('button', { name: 'Salin' }))

    expect(navigator.clipboard.writeText).toHaveBeenCalledWith('rahasia')
    expect(await screen.findByRole('button', { name: 'Tersalin' })).toBeInTheDocument()
  })

  it('label bisa diganti', () => {
    render(<CopyButton text="x" label="Salin pesan" />)

    expect(screen.getByRole('button', { name: 'Salin pesan' })).toBeInTheDocument()
  })
})