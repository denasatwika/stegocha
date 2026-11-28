// Layar Figma: 01 · Generate Key (penerima)
// TODO:
// - tombol "Bangkitkan pasangan kunci" -> POST /api/keys
// - kartu pk_R (salin, unduh .pub) dan kartu sk_R (disamarkan, tampilkan, unduh .key)
// - callout peringatan menyimpan sk_R
export default function GenerateKeyPage() {
  return (
    <section>
      <p className="eyebrow">Langkah 1 · Penerima</p>
      <h1>Bangkitkan pasangan kunci X25519</h1>
    </section>
  )
}
