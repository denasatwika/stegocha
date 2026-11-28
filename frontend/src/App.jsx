import { Navigate, NavLink, Route, Routes } from 'react-router-dom'

import GenerateKeyPage from './pages/GenerateKeyPage.jsx'
import EmbedPage from './pages/EmbedPage.jsx'
import ExtractPage from './pages/ExtractPage.jsx'
import AnalysisPage from './pages/AnalysisPage.jsx'

export const NAV_ITEMS = [
  { to: '/keys', label: 'Generate Key' },
  { to: '/embed', label: 'Embed Pesan' },
  { to: '/extract', label: 'Extract Pesan' },
  { to: '/analysis', label: 'Analisis & Pengujian' },
]

// Navigasi sementara. Ganti dengan komponen TopNav sesuai Figma.
function TemporaryNav() {
  return (
    <nav aria-label="Navigasi utama" className="temp-nav">
      {NAV_ITEMS.map((item) => (
        <NavLink key={item.to} to={item.to}>
          {item.label}
        </NavLink>
      ))}
    </nav>
  )
}

export default function App() {
  return (
    <>
      <TemporaryNav />
      <main className="page">
        <Routes>
          <Route path="/" element={<Navigate to="/keys" replace />} />
          <Route path="/keys" element={<GenerateKeyPage />} />
          <Route path="/embed" element={<EmbedPage />} />
          <Route path="/extract" element={<ExtractPage />} />
          <Route path="/analysis" element={<AnalysisPage />} />
        </Routes>
      </main>
    </>
  )
}
