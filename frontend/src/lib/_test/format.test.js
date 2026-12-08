import { formatHex, formatNumber, formatPsnr, formatFileSize, maskHex } from '../format.js'

const HEX = '8f3a1c7e52bd09e4a6f13d287c90e5b42d61f8a30b7c94e25a1fc836de074b19'

describe('formatHex', () => {
  it('mengelompokkan per 4 karakter dipisah spasi', () => {
    expect(formatHex(HEX)).toBe(
      '8f3a 1c7e 52bd 09e4 a6f1 3d28 7c90 e5b4 2d61 f8a3 0b7c 94e2 5a1f c836 de07 4b19',
    )
  })

  it('sisa karakter di akhir tetap ditampilkan', () => {
    expect(formatHex('abcdef')).toBe('abcd ef')
  })
})

describe('maskHex', () => {
  it('panjang dan pengelompokan sama, tetapi isinya tersamar', () => {
    const masked = maskHex(HEX)

    expect(masked).toHaveLength(formatHex(HEX).length)
    expect(masked).toMatch(/^(•{4} ){15}•{4}$/)
  })
})

describe('formatNumber', () => {
  it.each([
    [98240, 0, '98.240'],
    [0.0005, 4, '0,0005'],
    [58.5321, 2, '58,53'],
  ])('%f dengan %i desimal → %s', (value, digits, expected) => {
    expect(formatNumber(value, digits)).toBe(expected)
  })
})

describe('formatPsnr', () => {
  it('angka diberi satuan dB, null berarti tak hingga', () => {
    expect(formatPsnr(58.5321)).toBe('58,53 dB')
    expect(formatPsnr(null)).toBe('∞ dB')
  })
})

describe('formatFileSize', () => {
  it.each([
    [512, '512 B'],
    [1536, '1,5 KB'],
    [1153434, '1,1 MB'],
  ])('%i byte → %s', (bytes, expected) => {
    expect(formatFileSize(bytes)).toBe(expected)
  })
})