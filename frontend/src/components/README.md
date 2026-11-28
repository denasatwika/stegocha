# Komponen

Bangun komponen berikut sesuai frame "Komponen" di Figma (satu file per komponen,
dengan test `*.test.jsx` di sebelahnya):

| Komponen | Varian / properti di Figma |
|---|---|
| `TopNav` | navbar pill mengambang, item aktif berwarna aksen |
| `Button` | `variant`: primary (glow aksen), secondary (outline), dark |
| `Badge` | `status`: success, danger, warning, neutral |
| `Card` | judul, subjudul, isi |
| `MetricTile` | label, value, note |
| `Segmented` | daftar opsi, opsi aktif |
| `Dropzone` | area unggah file dengan border putus-putus |
| `Callout` | `kind`: warn, info, danger |
| `DataTable` | header, baris, sel berisi teks atau Badge |

Semua warna, radius, dan font diambil dari variabel di `src/styles/tokens.css`.
