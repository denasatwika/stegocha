import { capacityBytes, payloadBytes, utf8Length } from '../capacity.js'

describe('capacityBytes', () => {
  it.each([
    [512, 512, 98240],
    [32, 32, 320],
    [8, 16, 0],
    [1, 1, 0],
  ])('citra %i × %i → %i byte pesan', (width, height, expected) => {
    expect(capacityBytes(width, height)).toBe(expected)
  })
})

describe('utf8Length', () => {
  it.each([
    ['Halo', 4],
    ['é', 2],
    ['🔐', 4],
    ['', 0],
  ])('%j → %i byte', (text, expected) => {
    expect(utf8Length(text)).toBe(expected)
  })
})

describe('payloadBytes', () => {
  it('header 48 B + ciphertext + tag 16 B', () => {
    expect(payloadBytes(55)).toBe(119)
  })
})