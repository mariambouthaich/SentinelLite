export const SEVERITY = { high: 'Élevée', medium: 'Moyenne', low: 'Faible' }
export const STATUS = { new: 'Nouvelle', in_progress: 'En cours', resolved: 'Résolue' }
const COLORS = {
  high: 'bg-red-100 text-red-800',
  medium: 'bg-amber-100 text-amber-800',
  low: 'bg-sky-100 text-sky-800',
  new: 'bg-violet-100 text-violet-800',
  in_progress: 'bg-amber-100 text-amber-800',
  resolved: 'bg-emerald-100 text-emerald-800',
}

export const formatDate = (value) =>
  new Date(value).toLocaleString('fr-FR', { timeZone: 'UTC', dateStyle: 'short', timeStyle: 'medium' }) + ' UTC'

export function Badge({ value, labels }) {
  return (
    <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${COLORS[value] ?? ''}`}>
      {labels[value] ?? value}
    </span>
  )
}

export function Message({ error, loading, children }) {
  if (error) return <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-800">{error}</p>
  if (loading) return <p className="text-sm text-slate-500">Chargement…</p>
  return children ?? null
}

export function Pagination({ page, pageSize, total, onChange }) {
  const pages = Math.max(1, Math.ceil(total / pageSize))
  return (
    <div className="mt-3 flex items-center justify-between text-sm text-slate-600">
      <span>{total} résultat(s), page {page} / {pages}</span>
      <span className="flex gap-2">
        <button className="btn-light" disabled={page <= 1} onClick={() => onChange(page - 1)}>Précédent</button>
        <button className="btn-light" disabled={page >= pages} onClick={() => onChange(page + 1)}>Suivant</button>
      </span>
    </div>
  )
}

export function EventTable({ events }) {
  return (
    <div className="overflow-x-auto">
      <table className="table">
        <thead>
          <tr><th>Date</th><th>Compte</th><th>Adresse IP</th><th>Type</th><th>Résultat</th></tr>
        </thead>
        <tbody>
          {events.map((event) => (
            <tr key={event.id}>
              <td className="whitespace-nowrap">{formatDate(event.timestamp)}</td>
              <td>{event.username}</td>
              <td className="font-mono">{event.source_ip}</td>
              <td>{event.event_type}</td>
              <td>{event.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
