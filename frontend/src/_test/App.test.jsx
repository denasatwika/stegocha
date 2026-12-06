import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

import App, { NAV_ITEMS } from '../App.jsx'

describe('App (smoke test)', () => {
  it('menampilkan keempat menu navigasi', () => {
    render(
      <MemoryRouter initialEntries={['/keys']}>
        <App />
      </MemoryRouter>,
    )

    for (const item of NAV_ITEMS) {
      expect(screen.getByRole('link', { name: item.label })).toBeInTheDocument()
    }
  })
})
