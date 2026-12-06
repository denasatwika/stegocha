import { render, screen } from '@testing-library/react'

import Card from '../Card.jsx'

describe('Card', () => {
  it('judul menjadi heading dan isi ditampilkan', () => {
    render(
      <Card title="Kunci publik" subtitle="Bagikan ke pengirim">
        <p>isi kartu</p>
      </Card>,
    )

    expect(screen.getByRole('heading', { name: 'Kunci publik' })).toBeInTheDocument()
    expect(screen.getByText('Bagikan ke pengirim')).toBeInTheDocument()
    expect(screen.getByText('isi kartu')).toBeInTheDocument()
  })

  it('kartu diberi nama dari judulnya', () => {
    render(<Card title="Kunci rahasia">-</Card>)

    expect(screen.getByRole('region', { name: 'Kunci rahasia' })).toBeInTheDocument()
  })
})