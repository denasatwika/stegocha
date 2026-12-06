import { fireEvent, render, screen } from '@testing-library/react'

import Segmented from '../Segmented.jsx'

const OPTIONS = [
  { value: 'lsbmr', label: 'LSBMR' },
  { value: 'lsb', label: 'LSB replacement' },
]

describe('Segmented', () => {
  it('setiap opsi adalah radio dan yang aktif tercentang', () => {
    render(<Segmented label="Metode" name="method" options={OPTIONS} value="lsbmr" onChange={() => {}} />)

    expect(screen.getByRole('group', { name: 'Metode' })).toBeInTheDocument()
    expect(screen.getByRole('radio', { name: 'LSBMR' })).toBeChecked()
    expect(screen.getByRole('radio', { name: 'LSB replacement' })).not.toBeChecked()
  })

  it('memilih opsi lain memanggil onChange dengan value-nya', () => {
    const onChange = vi.fn()
    render(<Segmented label="Metode" name="method" options={OPTIONS} value="lsbmr" onChange={onChange} />)

    fireEvent.click(screen.getByRole('radio', { name: 'LSB replacement' }))

    expect(onChange).toHaveBeenCalledWith('lsb')
  })
})