import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

import TopNav from '../TopNav.jsx'

const ITEMS = [
  { to: '/keys', label: 'Generate Key' },
  { to: '/embed', label: 'Embed Pesan' },
]

function renderAt(path) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <TopNav items={ITEMS} />
    </MemoryRouter>,
  )
}

describe('TopNav', () => {
  it('menampilkan merek dan semua menu di dalam navigasi utama', () => {
    renderAt('/keys')

    const nav = screen.getByRole('navigation', { name: 'Navigasi utama' })
    expect(nav).toHaveTextContent('stegocha')
    expect(screen.getByRole('link', { name: 'Generate Key' })).toHaveAttribute('href', '/keys')
    expect(screen.getByRole('link', { name: 'Embed Pesan' })).toHaveAttribute('href', '/embed')
  })

  it('menu halaman aktif ditandai aria-current="page"', () => {
    renderAt('/embed')

    expect(screen.getByRole('link', { name: 'Embed Pesan' })).toHaveAttribute('aria-current', 'page')
    expect(screen.getByRole('link', { name: 'Generate Key' })).not.toHaveAttribute('aria-current')
  })
})