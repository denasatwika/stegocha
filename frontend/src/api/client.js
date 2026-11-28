// Pemanggil endpoint backend. Semua path relatif (/api/...) agar bekerja
// baik lewat proxy Vite (development) maupun dari server FastAPI (demo).
//
// TODO (Tahap 12): tambahkan fungsi per endpoint, misalnya
//   generateKeyPair()                          -> POST /api/keys
//   embedMessage({ cover, publicKey, message, method }) -> POST /api/embed (FormData)
//   extractMessage({ stego, secretKey })       -> POST /api/extract (FormData)

export async function getHealth() {
  const response = await fetch('/api/health')
  if (!response.ok) throw new Error(`Health check gagal: ${response.status}`)
  return response.json()
}
