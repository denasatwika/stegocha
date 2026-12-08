// Orkestrasi layar Analisis: satu cover, satu pesan, dua metode.
import {
  analyzeCrypto,
  analyzeRobustness,
  analyzeSteganalysis,
  base64ToBlob,
  embedMessage,
  generateKeyPair,
} from '../api/client.js'
import { capacityBytes } from './capacity.js'

// Urutan baris di tabel: pembanding dulu, lalu usulan (sesuai mockup).
export const METHODS = ['lsb', 'lsbmr']

// Ambang status "Terdeteksi". Diukur pada citra astronaut 512 × 512:
// cover asli RS ≈ 0,02; LSB 10% ≈ 0,13; LSBMR 10% ≈ 0,06.
export const CHI_SQUARE_THRESHOLD = 0.95
export const RS_THRESHOLD = 0.1

export function messageForRatio(width, height, ratio) {
  return 'A'.repeat(Math.floor(capacityBytes(width, height) * ratio))
}

export async function runAnalysis({ cover, message }) {
  const { public_key: publicKey, secret_key: secretKey } = await generateKeyPair()
  const results = {}
  for (const method of METHODS) {
    const embedded = await embedMessage({ cover, publicKey, message, method })
    const stego = base64ToBlob(embedded.stego_png)
    const [steganalysis, robustness, crypto] = await Promise.all([
      analyzeSteganalysis({ stego }),
      analyzeRobustness({ stego, secretKey, method }),
      analyzeCrypto({ stego, secretKey, method }),
    ])
    results[method] = {
      payloadSize: embedded.payload_size,
      metrics: embedded.metrics,
      steganalysis,
      robustness: robustness.results,
      crypto: crypto.results,
    }
  }
  return results
}

export function isDetected({ chi_square_pvalue: chiSquare, rs_estimate: rs }) {
  return chiSquare > CHI_SQUARE_THRESHOLD || rs >= RS_THRESHOLD
}

// CSV memakai titik desimal agar langsung terbaca spreadsheet dan pandas.
export function toCsv(results) {
  const rows = [['metode', 'aspek', 'metrik', 'nilai']]
  for (const [method, result] of Object.entries(results)) {
    const { mse, psnr, ssim } = result.metrics
    rows.push(
      [method, 'imperceptibility', 'mse', mse],
      [method, 'imperceptibility', 'psnr', psnr ?? 'inf'],
      [method, 'imperceptibility', 'ssim', ssim],
      [method, 'security', 'chi_square_pvalue', result.steganalysis.chi_square_pvalue],
      [method, 'security', 'rs_estimate', result.steganalysis.rs_estimate],
    )
    for (const { attack, ber, recovered } of result.robustness) {
      rows.push([method, 'robustness', `ber_${attack}`, ber], [method, 'robustness', `pulih_${attack}`, recovered])
    }
    for (const { scenario, status } of result.crypto) {
      rows.push([method, 'kriptografi', scenario, status])
    }
  }
  return rows.map((row) => row.join(',')).join('\n')
}