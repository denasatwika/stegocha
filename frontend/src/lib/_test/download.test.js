import { downloadBlob, downloadText } from '../download.js'

describe('downloadText', () => {
  let createObjectURL
  let revokeObjectURL
  let click

  beforeEach(() => {
    createObjectURL = vi.fn(() => 'blob:fake')
    revokeObjectURL = vi.fn()
    vi.stubGlobal('URL', { ...URL, createObjectURL, revokeObjectURL })
    click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    click.mockRestore()
  })

  it('membuat file teks dengan nama yang diminta lalu mengekliknya', async () => {
    downloadText('pk_R.pub', 'abcd')

    const blob = createObjectURL.mock.calls[0][0]
    expect(await blob.text()).toBe('abcd\n')
    expect(blob.type).toBe('text/plain')

    const anchor = click.mock.contexts[0]
    expect(anchor.download).toBe('pk_R.pub')
    expect(anchor.href).toBe('blob:fake')
  })

  it('URL sementara dibebaskan dan anchor tidak tertinggal di DOM', () => {
    downloadText('sk_R.key', 'x')

    expect(revokeObjectURL).toHaveBeenCalledWith('blob:fake')
    expect(document.querySelector('a[download]')).toBeNull()
  })
})

describe('downloadBlob', () => {
  it('blob diteruskan apa adanya', () => {
    const createObjectURL = vi.fn(() => 'blob:fake')
    vi.stubGlobal('URL', { ...URL, createObjectURL, revokeObjectURL: vi.fn() })
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
    const png = new Blob([new Uint8Array([137, 80])], { type: 'image/png' })

    downloadBlob('stego.png', png)

    expect(createObjectURL).toHaveBeenCalledWith(png)
    expect(click.mock.contexts[0].download).toBe('stego.png')
    vi.unstubAllGlobals()
    click.mockRestore()
  })
})