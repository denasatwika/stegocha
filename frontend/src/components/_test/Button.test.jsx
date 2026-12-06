import { fireEvent, render, screen } from '@testing-library/react'

import Button from '../Button.jsx'

describe('Button', () => {
  it('tampil sebagai tombol dengan teksnya dan memanggil onClick', () => {
    const onClick = vi.fn()
    render(<Button onClick={onClick}>Bangkitkan kunci</Button>)

    fireEvent.click(screen.getByRole('button', { name: 'Bangkitkan kunci' }))

    expect(onClick).toHaveBeenCalledTimes(1)
  })

  it('default type="button" agar tidak mengirim form tanpa sengaja', () => {
    render(<Button>Salin</Button>)

    expect(screen.getByRole('button')).toHaveAttribute('type', 'button')
  })

  it('varian default primary dan bisa diganti', () => {
    const { rerender } = render(<Button>A</Button>)
    expect(screen.getByRole('button')).toHaveClass('button', 'button--primary')

    rerender(<Button variant="secondary">A</Button>)
    expect(screen.getByRole('button')).toHaveClass('button--secondary')
  })

  it('loading: nonaktif, aria-busy, dan onClick tidak terpanggil', () => {
    const onClick = vi.fn()
    render(<Button loading onClick={onClick}>Sisipkan</Button>)

    const button = screen.getByRole('button')
    fireEvent.click(button)

    expect(button).toBeDisabled()
    expect(button).toHaveAttribute('aria-busy', 'true')
    expect(button).toHaveTextContent('Memproses…')
    expect(onClick).not.toHaveBeenCalled()
  })
})