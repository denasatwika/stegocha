import { render, screen, within } from '@testing-library/react'

import MetricTile from '../MetricTile.jsx'

describe('MetricTile', () => {
  it('label menjadi nama grup berisi nilai dan catatan', () => {
    render(<MetricTile label="PSNR" value="58,21 dB" note="> 40 dB tidak terlihat" />)

    const tile = screen.getByRole('group', { name: 'PSNR' })
    expect(within(tile).getByText('58,21 dB')).toBeInTheDocument()
    expect(within(tile).getByText('> 40 dB tidak terlihat')).toBeInTheDocument()
  })

  it('nilai kosong ditampilkan sebagai tanda pisah', () => {
    render(<MetricTile label="SSIM" value={null} />)

    expect(within(screen.getByRole('group', { name: 'SSIM' })).getByText('—')).toBeInTheDocument()
  })
})