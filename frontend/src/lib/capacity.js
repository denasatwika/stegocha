// Cermin dari app/stego/payload.py. Kalau rumus di backend berubah, ubah juga di sini.
export const HEADER_SIZE = 48
export const TAG_SIZE = 16
export const HEADER_CHANNELS = HEADER_SIZE * 8

export function capacityBytes(width, height) {
  const channels = width * height * 3
  return Math.max(0, Math.floor((channels - HEADER_CHANNELS) / 8) - TAG_SIZE)
}

export function utf8Length(text) {
  return new TextEncoder().encode(text).length
}

export function payloadBytes(messageLength) {
  return HEADER_SIZE + messageLength + TAG_SIZE
}