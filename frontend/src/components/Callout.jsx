export default function Callout({ kind = 'info', title, children }) {
  return (
    <div className={`callout callout--${kind}`} role={kind === 'danger' ? 'alert' : 'note'}>
      {title && <p className="callout__title">{title}</p>}
      <div className="callout__body">{children}</div>
    </div>
  )
}