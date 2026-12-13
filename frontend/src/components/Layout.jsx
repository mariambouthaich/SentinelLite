import { NavLink, Outlet } from 'react-router-dom'

export default function Layout({ user, onLogout }) {
  const links = [['/', 'Tableau de bord'], ['/alerts', 'Alertes'], ['/events', 'Événements'], ['/anomalies', 'Anomalies']]
  if (user.role === 'admin') links.push(['/admin', 'Administration'])
  return (
    <>
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-4 px-4 py-3">
          <strong className="text-lg text-indigo-700">SentinelLite</strong>
          <nav className="flex flex-wrap gap-1">
            {links.map(([to, label]) => (
              <NavLink key={to} to={to} end={to === '/'}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-1.5 text-sm ${isActive ? 'bg-indigo-100 text-indigo-800' : 'hover:bg-slate-100'}`}>
                {label}
              </NavLink>
            ))}
          </nav>
          <span className="ml-auto text-sm text-slate-500">{user.email} ({user.role})</span>
          <button className="btn-light" onClick={onLogout}>Déconnexion</button>
        </div>
      </header>
      <main className="mx-auto max-w-6xl space-y-4 px-4 py-6">
        <Outlet />
      </main>
    </>
  )
}
