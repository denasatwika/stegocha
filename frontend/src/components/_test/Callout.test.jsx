import { render, screen } from '@testing-library/react'

import Callout from '../Callout.jsx'

describe('Callout', () => {
  it('kind danger diumumkan sebagai alert', () => {
    render(<Callout kind="danger" title="Pesan ditolak">Tag Poly1305 tidak cocok</Callout>)

    const alert = screen.getByRole('alert')
    expect(alert).toHaveTextContent('Pesan ditolak')
    expect(alert).toHaveTextContent('Tag Poly1305 tidak cocok')
  })

  it.each(['warn', 'info'])('kind %s bukan alert, melainkan note', (kind) => {
    render(<Callout kind={kind} title="Perhatian">Simpan sk_R</Callout>)

    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(screen.getByRole('note')).toHaveClass(`callout--${kind}`)
  })
})