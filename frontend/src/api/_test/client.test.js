import {
  ApiError,
  analyzeCrypto,
  analyzeQuality,
  analyzeRobustness,
  analyzeSteganalysis,
  base64ToBlob,
  embedMessage,
  extractMessage,
  generateKeyPair,
} from '../client.js'

function jsonResponse(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

const png = (name = 'cover.png') => new File([new Uint8Array([137, 80, 78, 71])], name, { type: 'image/png' })

let fetchMock

beforeEach(() => {
  fetchMock = vi.fn()
  vi.stubGlobal('fetch', fetchMock)
})

afterEach(() => {
  vi.unstubAllGlobals()
})

function lastCall() {
  const [url, options] = fetchMock.mock.calls.at(-1)
  return { url, options, form: options.body }
}

describe('generateKeyPair', () => {
  it('POST /api/keys dan mengembalikan pasangan kunci', async () => {
    const keys = { public_key: 'ab'.repeat(32), secret_key: 'cd'.repeat(32) }
    fetchMock.mockResolvedValue(jsonResponse(keys))

    await expect(generateKeyPair()).resolves.toEqual(keys)

    const { url, options } = lastCall()
    expect(url).toBe('/api/keys')
    expect(options.method).toBe('POST')
  })
})

describe('embedMessage', () => {
  it('mengirim multipart dengan nama field sesuai backend', async () => {
    fetchMock.mockResolvedValue(jsonResponse({ stego_png: 'iVBO', payload_size: 70, capacity: 224 }))
    const cover = png()

    await embedMessage({ cover, publicKey: 'ab'.repeat(32), message: 'Halo', method: 'lsb' })

    const { url, form } = lastCall()
    expect(url).toBe('/api/embed')
    expect(form).toBeInstanceOf(FormData)
    expect(form.get('cover')).toBeInstanceOf(File)
    expect(form.get('public_key')).toBe('ab'.repeat(32))
    expect(form.get('message')).toBe('Halo')
    expect(form.get('method')).toBe('lsb')
  })

  it('metode default lsbmr', async () => {
    fetchMock.mockResolvedValue(jsonResponse({}))

    await embedMessage({ cover: png(), publicKey: 'ab', message: 'x' })

    expect(lastCall().form.get('method')).toBe('lsbmr')
  })
})

describe('extractMessage', () => {
  it('status rejected dikembalikan sebagai data, bukan dilempar', async () => {
    const rejected = { status: 'rejected', message: null, reason: 'authentication_failed' }
    fetchMock.mockResolvedValue(jsonResponse(rejected))

    await expect(extractMessage({ stego: png('s.png'), secretKey: 'cd' })).resolves.toEqual(rejected)

    const { url, form } = lastCall()
    expect(url).toBe('/api/extract')
    expect(form.get('stego')).toBeInstanceOf(File)
    expect(form.get('secret_key')).toBe('cd')
    expect(form.get('method')).toBe('lsbmr')
  })
})

describe('endpoint analisis', () => {
  beforeEach(() => fetchMock.mockResolvedValue(jsonResponse({})))

  it('quality mengirim cover dan stego', async () => {
    await analyzeQuality({ cover: png(), stego: png('s.png') })

    const { url, form } = lastCall()
    expect(url).toBe('/api/analysis/quality')
    expect([...form.keys()].sort()).toEqual(['cover', 'stego'])
  })

  it('steganalysis hanya mengirim stego', async () => {
    await analyzeSteganalysis({ stego: png('s.png') })

    const { url, form } = lastCall()
    expect(url).toBe('/api/analysis/steganalysis')
    expect([...form.keys()]).toEqual(['stego'])
  })

  it.each([
    ['robustness', analyzeRobustness],
    ['crypto', analyzeCrypto],
  ])('%s mengirim stego, secret_key, dan method', async (name, call) => {
    await call({ stego: png('s.png'), secretKey: 'cd', method: 'lsb' })

    const { url, form } = lastCall()
    expect(url).toBe(`/api/analysis/${name}`)
    expect(form.get('secret_key')).toBe('cd')
    expect(form.get('method')).toBe('lsb')
  })
})

describe('penanganan error', () => {
  it('400 dengan detail string menjadi ApiError berisi pesan backend', async () => {
    fetchMock.mockResolvedValue(jsonResponse({ detail: 'pesan melebihi kapasitas' }, 400))

    const error = await embedMessage({ cover: png(), publicKey: 'ab', message: 'x' }).catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(400)
    expect(error.message).toBe('pesan melebihi kapasitas')
  })

  it('422 dengan detail berupa daftar digabung menjadi satu pesan', async () => {
    const detail = [
      { loc: ['body', 'method'], msg: "Input should be 'lsbmr' or 'lsb'" },
      { loc: ['body', 'message'], msg: 'Field required' },
    ]
    fetchMock.mockResolvedValue(jsonResponse({ detail }, 422))

    const error = await embedMessage({ cover: png(), publicKey: 'ab', message: 'x' }).catch((e) => e)

    expect(error.status).toBe(422)
    expect(error.message).toBe("method: Input should be 'lsbmr' or 'lsb'; message: Field required")
  })

  it('respons bukan JSON tetap menjadi ApiError yang terbaca', async () => {
    fetchMock.mockResolvedValue(new Response('Internal Server Error', { status: 500 }))

    const error = await generateKeyPair().catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(500)
    expect(error.message).toBe('Permintaan gagal (HTTP 500)')
  })

  it('server tidak terjangkau menjadi ApiError berstatus 0', async () => {
    fetchMock.mockRejectedValue(new TypeError('Failed to fetch'))

    const error = await generateKeyPair().catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(0)
    expect(error.message).toMatch(/server/i)
  })
})

describe('base64ToBlob', () => {
  it('mengembalikan byte asli dengan tipe image/png', async () => {
    const blob = base64ToBlob(btoa(String.fromCharCode(137, 80, 78, 71, 0, 255)))

    expect(blob.type).toBe('image/png')
    expect([...new Uint8Array(await blob.arrayBuffer())]).toEqual([137, 80, 78, 71, 0, 255])
  })
})