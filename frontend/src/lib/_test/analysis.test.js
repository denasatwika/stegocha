import {
  analyzeCrypto,
  analyzeRobustness,
  analyzeSteganalysis,
  embedMessage,
  generateKeyPair,
} from '../../api/client.js'
import { isDetected, messageForRatio, runAnalysis, toCsv } from '../analysis.js'

vi.mock('../../api/client.js', async (importOriginal) => ({
  ...(await importOriginal()),
  generateKeyPair: vi.fn(),
  embedMessage: vi.fn(),
  analyzeSteganalysis: vi.fn(),
  analyzeRobustness: vi.fn(),
  analyzeCrypto: vi.fn(),
}))

describe('messageForRatio', () => {
  it.each([
    [32, 32, 0.5, 160],
    [512, 512, 0.1, 9824],
    [512, 512, 1, 98240],
  ])('%i × %i pada rasio %f → %i byte', (width, height, ratio, expected) => {
    expect(messageForRatio(width, height, ratio)).toHaveLength(expected)
  })
})

describe('runAnalysis', () => {
  const cover = new File(['png'], 'lena.png', { type: 'image/png' })
  const metrics = { mse: 0.1, psnr: 58, ssim: 0.999 }
  const stegoBase64 = btoa('stego')

  beforeEach(() => {
    generateKeyPair.mockResolvedValue({ public_key: 'pk', secret_key: 'sk' })
    embedMessage.mockResolvedValue({ stego_png: stegoBase64, payload_size: 68, capacity: 320, metrics })
    analyzeSteganalysis.mockResolvedValue({ chi_square_pvalue: 0.5, rs_estimate: 0.2 })
    analyzeRobustness.mockResolvedValue({ results: [{ attack: 'tanpa_serangan', ber: 0, recovered: true }] })
    analyzeCrypto.mockResolvedValue({ results: [{ scenario: 'kunci_benar', status: 'accepted', expected: 'accepted' }] })
  })

  it('satu pasangan kunci, lalu embed sekali per metode dengan pesan yang sama', async () => {
    await runAnalysis({ cover, message: 'Halo' })

    expect(generateKeyPair).toHaveBeenCalledTimes(1)
    expect(embedMessage.mock.calls.map(([args]) => args)).toEqual([
      { cover, publicKey: 'pk', message: 'Halo', method: 'lsb' },
      { cover, publicKey: 'pk', message: 'Halo', method: 'lsbmr' },
    ])
  })

  it('stego hasil embed dikirim ke analisis bersama sk dan metodenya', async () => {
    await runAnalysis({ cover, message: 'Halo' })

    const [{ stego, secretKey, method }] = analyzeRobustness.mock.calls[1]
    expect(await stego.text()).toBe('stego')
    expect(secretKey).toBe('sk')
    expect(method).toBe('lsbmr')
    expect(analyzeCrypto).toHaveBeenCalledTimes(2)
    expect(analyzeSteganalysis).toHaveBeenCalledTimes(2)
  })

  it('hasil dikelompokkan per metode', async () => {
    const results = await runAnalysis({ cover, message: 'Halo' })

    expect(Object.keys(results)).toEqual(['lsb', 'lsbmr'])
    expect(results.lsbmr).toEqual({
      payloadSize: 68,
      metrics,
      steganalysis: { chi_square_pvalue: 0.5, rs_estimate: 0.2 },
      robustness: [{ attack: 'tanpa_serangan', ber: 0, recovered: true }],
      crypto: [{ scenario: 'kunci_benar', status: 'accepted', expected: 'accepted' }],
    })
  })
})

describe('isDetected', () => {
  it.each([
    ['cover asli', 0, 0.024, false],
    ['LSBMR 10%', 0, 0.057, false],
    ['LSB 10%', 0, 0.126, true],
    ['LSB 100%', 1, 0.668, true],
  ])('%s → %s', (_, chi, rs, expected) => {
    expect(isDetected({ chi_square_pvalue: chi, rs_estimate: rs })).toBe(expected)
  })
})

describe('toCsv', () => {
  it('satu baris per metrik dengan desimal titik; PSNR tak hingga ditulis inf', () => {
    const csv = toCsv({
      lsbmr: {
        metrics: { mse: 0, psnr: null, ssim: 1 },
        steganalysis: { chi_square_pvalue: 0.07, rs_estimate: 0.03 },
        robustness: [{ attack: 'jpeg_q95', ber: 0.478, recovered: false }],
        crypto: [{ scenario: 'kunci_salah', status: 'rejected', expected: 'rejected' }],
      },
    })

    expect(csv.split('\n')).toEqual([
      'metode,aspek,metrik,nilai',
      'lsbmr,imperceptibility,mse,0',
      'lsbmr,imperceptibility,psnr,inf',
      'lsbmr,imperceptibility,ssim,1',
      'lsbmr,security,chi_square_pvalue,0.07',
      'lsbmr,security,rs_estimate,0.03',
      'lsbmr,robustness,ber_jpeg_q95,0.478',
      'lsbmr,robustness,pulih_jpeg_q95,false',
      'lsbmr,kriptografi,kunci_salah,rejected',
    ])
  })
})