// Membaca ukuran citra di browser. jsdom tidak bisa mendekode gambar,
// jadi modul ini dipalsukan di test halaman dan diperiksa langsung di browser.
export function readImageInfo(file) {
  const url = URL.createObjectURL(file)
  return new Promise((resolve, reject) => {
    const image = new Image()
    image.onload = () => resolve({ width: image.naturalWidth, height: image.naturalHeight, url })
    image.onerror = () => {
      URL.revokeObjectURL(url)
      reject(new Error('Berkas tidak dapat dibaca sebagai citra.'))
    }
    image.src = url
  })
}

export function releaseImage(info) {
  if (info) URL.revokeObjectURL(info.url)
}