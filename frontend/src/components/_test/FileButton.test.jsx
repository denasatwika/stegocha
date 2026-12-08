import { fireEvent, render, screen } from '@testing-library/react'

import FileButton from '../FileButton.jsx'

describe('FileButton', () => {
  it('memilih berkas memanggil onFile dan meneruskan accept', () => {
    const onFile = vi.fn()
    const file = new File(['abc'], 'sk_R.key', { type: 'text/plain' })
    render(<FileButton label="Muat dari file .key" accept=".key" onFile={onFile} />)

    const input = screen.getByLabelText('Muat dari file .key')
    fireEvent.change(input, { target: { files: [file] } })

    expect(input).toHaveAttribute('accept', '.key')
    expect(onFile).toHaveBeenCalledWith(file)
  })
})