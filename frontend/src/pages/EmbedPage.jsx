// Layar Figma: 02 · Embed Pesan (pengirim)
// TODO:
// - dropzone cover image, input pk_R, textarea pesan + indikator kapasitas
// - pilihan metode LSBMR / LSB replacement
// - tombol "Enkripsi & sisipkan" -> POST /api/embed (multipart)
// - pratinjau cover vs stego, metrik MSE/PSNR/SSIM, unduh stego PNG
export default function EmbedPage() {
  return (
    <section>
      <p className="eyebrow">Langkah 2 · Pengirim</p>
      <h1>Enkripsi dan sisipkan pesan</h1>
    </section>
  )
}
