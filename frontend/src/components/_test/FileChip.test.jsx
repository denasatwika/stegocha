import { render, screen } from '@testing-library/react'

import FileChip from '../FileChip.jsx'

describe('FileChip', () => {
  it('menampilkan nama, keterangan, dan status berkas', () => {
    render(<FileChip name="lena_512.png" meta="512 × 512 px · RGB · 786.432 kanal" />)

    expect(screen.getByText('lena_512.png')).toBeInTheDocument()
    expect(screen.getByText('512 × 512 px · RGB · 786.432 kanal')).toBeInTheDocument()
    expect(screen.getByText('Siap')).toHaveClass('badge--success')
  })
})