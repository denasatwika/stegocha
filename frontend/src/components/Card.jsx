import { useId } from 'react'

export default function Card({ title, subtitle, actions, tone, children }) {
  const titleId = useId()
  return (
    <section className={tone ? `card card--${tone}` : 'card'} aria-labelledby={titleId}>
      <header className="card__header">
        <div>
          <h2 id={titleId} className="card__title">{title}</h2>
          {subtitle && <p className="card__subtitle">{subtitle}</p>}
        </div>
        {actions && <div className="card__actions">{actions}</div>}
      </header>
      <div className="card__body">{children}</div>
    </section>
  )
}