// Tampilan hex berkelompok 4 karakter, sama seperti di mockup Figma.
// Backend (from_hex) menerima format ini maupun hex polos.
export function formatHex(hex) {
  return hex.match(/.{1,4}/g)?.join(' ') ?? ''
}

export function maskHex(hex) {
  return formatHex(hex).replace(/[^ ]/g, '•')
}