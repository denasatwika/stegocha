import { Link, NavLink } from 'react-router-dom'

export default function TopNav({ items }) {
  return (
    <header className="topnav-bar">
      <nav className="topnav" aria-label="Navigasi utama">
        <Link to="/" className="topnav__brand">
          <svg className="topnav__logo" viewBox="0 0 20 20" aria-hidden="true">
            <rect x="0" y="12" width="6" height="6" rx="1" />
            <rect x="7" y="6" width="6" height="6" rx="1" />
            <rect x="14" y="0" width="6" height="6" rx="1" opacity="0.5" />
            <rect x="7" y="13" width="6" height="6" rx="1" opacity="0.5" />
          </svg>
          stegocha
        </Link>
        <ul className="topnav__items">
          {items.map((item) => (
            <li key={item.to}>
              <NavLink to={item.to} className="topnav__link">
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>
        <span className="topnav__chip">Kelompok 3 · Kelas A</span>
      </nav>
    </header>
  )
}