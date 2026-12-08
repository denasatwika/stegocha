import Badge from './Badge.jsx'

export default function FileChip({ name, meta, status = 'success', statusLabel = 'Siap' }) {
  return (
    <div className="file-chip">
      <span className="file-chip__icon" aria-hidden="true" />
      <div className="file-chip__text">
        <p className="file-chip__name">{name}</p>
        {meta && <p className="file-chip__meta">{meta}</p>}
      </div>
      <Badge status={status}>{statusLabel}</Badge>
    </div>
  )
}