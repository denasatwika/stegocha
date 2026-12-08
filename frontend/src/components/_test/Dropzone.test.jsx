import { fireEvent, render, screen } from '@testing-library/react'

import Dropzone from '../Dropzone.jsx'

const file = new File(['x'], 'lena.png', { type: 'image/png' })

function renderZone(onFile = vi.fn()) {
  render(
    <Dropzone
      label="Seret file ke sini atau pilih file"
      hint="PNG atau BMP · maks 10 MB"
      accept="image/png,image/bmp"
      onFile={onFile}
    />,
  )
  return onFile
}

describe('Dropzone', () => {
  it('input file diberi nama dari label, petunjuk sebagai deskripsi', () => {
    renderZone()

    const input = screen.getByLabelText('Seret file ke sini atau pilih file')
    expect(input).toHaveAttribute('type', 'file')
    expect(input).toHaveAttribute('accept', 'image/png,image/bmp')
    expect(input).toHaveAccessibleDescription('PNG atau BMP · maks 10 MB')
  })

  it('memilih file lewat dialog memanggil onFile', () => {
    const onFile = renderZone()

    fireEvent.change(screen.getByLabelText('Seret file ke sini atau pilih file'), {
      target: { files: [file] },
    })

    expect(onFile).toHaveBeenCalledWith(file)
  })

  it('menjatuhkan file ke area memanggil onFile', () => {
    const onFile = renderZone()
    const zone = screen.getByText('Seret file ke sini atau pilih file').closest('.dropzone')

    fireEvent.dragOver(zone)
    expect(zone).toHaveClass('dropzone--active')
    fireEvent.drop(zone, { dataTransfer: { files: [file] } })

    expect(onFile).toHaveBeenCalledWith(file)
    expect(zone).not.toHaveClass('dropzone--active')
  })
})