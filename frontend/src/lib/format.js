// Tampilan hex berkelompok 4 karakter, sama seperti di mockup Figma.
// Backend (from_hex) menerima format ini maupun hex polos.
export function formatHex(hex) {
  return hex.match(/.{1,4}/g)?.join(' ') ?? ''
}

export function maskHex(hex) {
  return formatHex(hex).replace(/[^ ]/g, '•')
}

// Angka gaya Indonesia: titik ribuan, koma desimal.
export function formatNumber(value, fractionDigits = 0) {
  return value.toLocaleString('id-ID', {
    minimumFractionDigits: fractionDigits,
    maximumFractionDigits: fractionDigits,
  })
}

// Backend mengirim psnr = null untuk citra identik (PSNR tak hingga).
export function formatPsnr(psnr) {
  return psnr === null ? '∞ dB' : `${formatNumber(psnr, 2)} dB`
}