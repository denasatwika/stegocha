import { render, screen } from '@testing-library/react'

import Badge from '../Badge.jsx'

describe('Badge', () => {
  it('menampilkan teks dengan status neutral sebagai default', () => {
    render(<Badge>LSBMR</Badge>)

    expect(screen.getByText('LSBMR')).toHaveClass('badge', 'badge--neutral')
  })

  it.each(['success', 'danger', 'warning'])('status %s menjadi kelas modifier', (status) => {
    render(<Badge status={status}>x</Badge>)

    expect(screen.getByText('x')).toHaveClass(`badge--${status}`)
  })
})