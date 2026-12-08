// Tombol yang membuka dialog file: label bergaya tombol membungkus input transparan.
export default function FileButton({ label, accept, onFile }) {
  return (
    <label className="button button--secondary file-button">
      <input
        type="file"
        accept={accept}
        aria-label={label}
        onChange={(event) => {
          const file = event.target.files?.[0]
          if (file) onFile(file)
          event.target.value = ''
        }}
      />
      {label}
    </label>
  )
}