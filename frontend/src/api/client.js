// Pemanggil endpoint backend. Semua path relatif (/api/...) agar bekerja
// baik lewat proxy Vite (development) maupun dari server FastAPI (demo).
//
// TODO (Tahap 12): tambahkan fungsi per endpoint, misalnya
//   generateKeyPair()                          -> POST /api/keys
//   embedMessage({ cover, publicKey, message, method }) -> POST /api/embed (FormData)
//   extractMessage({ stego, secretKey })       -> POST /api/extract (FormData)


export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function errorMessage(status, body) {
  const detail = body?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((item) => `${item.loc?.at(-1) ?? 'input'}: ${item.msg}`).join('; ')
  }
  return `Permintaan gagal (HTTP ${status})`
}

function toForm(fields) {
  const form = new FormData()
  for (const [name, value] of Object.entries(fields)) form.append(name, value)
  return form
}

async function post(path, fields) {
  let response
  try {
    response = await fetch(path, { method: 'POST', body: fields ? toForm(fields) : undefined })
  } catch {
    throw new ApiError(0, 'Server tidak dapat dihubungi. Pastikan backend berjalan.')
  }
  const body = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(response.status, errorMessage(response.status, body))
  return body
}

export async function getHealth() {
  const response = await fetch('/api/health')
  if (!response.ok) throw new Error(`Health check gagal: ${response.status}`)
  return response.json()
}

export const generateKeyPair = () => post('/api/keys')

export const embedMessage = ({ cover, publicKey, message, method = 'lsbmr' }) =>
  post('/api/embed', { cover, public_key: publicKey, message, method })

export const extractMessage = ({ stego, secretKey, method = 'lsbmr' }) =>
  post('/api/extract', { stego, secret_key: secretKey, method })

export const analyzeQuality = ({ cover, stego }) => post('/api/analysis/quality', { cover, stego })

export const analyzeSteganalysis = ({ stego }) => post('/api/analysis/steganalysis', { stego })

export const analyzeRobustness = ({ stego, secretKey, method = 'lsbmr' }) =>
  post('/api/analysis/robustness', { stego, secret_key: secretKey, method })

export const analyzeCrypto = ({ stego, secretKey, method = 'lsbmr' }) =>
  post('/api/analysis/crypto', { stego, secret_key: secretKey, method })

export function base64ToBlob(base64, type = 'image/png') {
  const binary = atob(base64)
  const bytes = Uint8Array.from(binary, (char) => char.charCodeAt(0))
  return new Blob([bytes], { type })
}