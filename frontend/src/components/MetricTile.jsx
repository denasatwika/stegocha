import { useId } from 'react'

export default function MetricTile({ label, value, note }) {
  const labelId = useId()
  return (
    <div className="metric-tile" role="group" aria-labelledby={labelId}>
      <p id={labelId} className="metric-tile__label">{label}</p>
      <p className="metric-tile__value">{value ?? '—'}</p>
      {note && <p className="metric-tile__note">{note}</p>}
    </div>
  )
}