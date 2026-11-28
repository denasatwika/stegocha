// Layar Figma: 03 · Extract Pesan (penerima)
// TODO:
// - upload stego PNG, input sk_R
// - tombol "Ekstrak & dekripsi" -> POST /api/extract (multipart)
// - state "Diterima" (plaintext) dan state "Ditolak" (tanpa plaintext, daftar penyebab)
export default function ExtractPage() {
  return (
    <section>
      <p className="eyebrow">Langkah 3 · Penerima</p>
      <h1>Ekstrak dan dekripsi pesan</h1>
    </section>
  )
}
