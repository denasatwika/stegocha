import { render, screen, within } from '@testing-library/react'

import DataTable from '../DataTable.jsx'

const COLUMNS = [
  { header: 'Metode', render: (row) => row.name },
  { header: 'PSNR (dB)', render: (row) => row.psnr, numeric: true },
]
const ROWS = [
  { id: 'lsb', name: 'LSB replacement', psnr: '80,4' },
  { id: 'lsbmr', name: 'LSBMR (usulan)', psnr: '81,6' },
]

describe('DataTable', () => {
  it('tabel diberi nama dari caption dengan header kolom', () => {
    render(<DataTable caption="Imperceptibility" columns={COLUMNS} rows={ROWS} rowKey={(row) => row.id} />)

    const table = screen.getByRole('table', { name: 'Imperceptibility' })
    expect(within(table).getAllByRole('columnheader').map((th) => th.textContent)).toEqual(['Metode', 'PSNR (dB)'])
  })

  it('setiap baris data dirender lewat fungsi render kolom', () => {
    render(<DataTable caption="Imperceptibility" columns={COLUMNS} rows={ROWS} rowKey={(row) => row.id} />)

    const [, first, second] = screen.getAllByRole('row')
    expect(within(first).getAllByRole('cell').map((td) => td.textContent)).toEqual(['LSB replacement', '80,4'])
    expect(within(second).getByRole('cell', { name: '81,6' })).toHaveClass('numeric')
  })
})