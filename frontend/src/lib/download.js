// Memicu unduhan file dari browser tanpa server.
export function downloadBlob(filename, blob) {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  document.body.append(anchor)
  anchor.click()
  anchor.remove()
  URL.revokeObjectURL(url)
}

export function downloadText(filename, text) {
  downloadBlob(filename, new Blob([`${text}\n`], { type: 'text/plain' }))
}