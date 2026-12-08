import { useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import TopNav from './components/TopNav.jsx'
import AnalysisPage from './pages/AnalysisPage.jsx'
import EmbedPage from './pages/EmbedPage.jsx'
import ExtractPage from './pages/ExtractPage.jsx'
import GenerateKeyPage from './pages/GenerateKeyPage.jsx'

export const NAV_ITEMS = [
  { to: '/keys', label: 'Generate Key' },
  { to: '/embed', label: 'Embed Pesan' },
  { to: '/extract', label: 'Extract Pesan' },
  { to: '/analysis', label: 'Analisis & Pengujian' },
]

export default function App() {
  // Diangkat ke App agar kunci tidak hilang saat berpindah halaman.
  const [keyPair, setKeyPair] = useState(null)

  return (
    <>
      <TopNav items={NAV_ITEMS} />
      <main className="page">
        <Routes>
          <Route path="/" element={<Navigate to="/keys" replace />} />
          <Route path="/keys" element={<GenerateKeyPage keyPair={keyPair} onKeyPairChange={setKeyPair} />} />
          <Route path="/embed" element={<EmbedPage defaultPublicKey={keyPair?.public_key} />} />
          <Route path="/extract" element={<ExtractPage defaultSecretKey={keyPair?.secret_key} />} />
          <Route path="/analysis" element={<AnalysisPage />} />
        </Routes>
      </main>
    </>
  )
}