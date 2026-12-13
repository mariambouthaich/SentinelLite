import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Badge, formatDate, Message, Pagination, SEVERITY, STATUS } from '../components/ui'
import { query } from '../services/api'
import { useApi } from '../services/useApi'

const EMPTY = { severity: '', status: '', rule_id: '', from: '', to: '' }

export default function Alerts() {
  const [filters, setFilters] = useState(EMPTY)
  const [page, setPage] = useState(1)
  const params = {
    severity: filters.severity,
    status: filters.status,
    rule_id: filters.rule_id,
    date_from: filters.from && `${filters.from}T00:00:00Z`,
    date_to: filters.to && `${filters.to}T23:59:59Z`,
  }
  const { data, error, loading } = useApi(`/alerts${query({ ...params, page, page_size: 20 })}`)
  const set = (key) => (event) => { setFilters({ ...filters, [key]: event.target.value }); setPage(1) }
  const select = (key, label, options) => (
    <label className="text-sm">{label}
      <select className="input ml-2" value={filters[key]} onChange={set(key)}>
        <option value="">Tous</option>
        {Object.entries(options).map(([value, text]) => <option key={value} value={value}>{text}</option>)}
      </select>
    </label>
  )

  return (
    <>
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Alertes</h1>
        <a className="btn" href={`/api/exports/alerts.csv${query(params)}`} download>Exporter en CSV</a>
      </div>
      <div className="card flex flex-wrap items-center gap-3">
        {select('severity', 'Gravité', SEVERITY)}
        {select('status', 'Statut', STATUS)}
        {select('rule_id', 'Règle', { R1: 'R1', R2: 'R2', R3: 'R3', R4: 'R4', R5: 'R5' })}
        <label className="text-sm">Du <input type="date" className="input ml-1" value={filters.from} onChange={set('from')} /></label>
        <label className="text-sm">au <input type="date" className="input ml-1" value={filters.to} onChange={set('to')} /></label>
        <button className="btn-light" onClick={() => { setFilters(EMPTY); setPage(1) }}>Réinitialiser</button>
      </div>
      <Message error={error} loading={loading && !data} />
      {data && (
        <div className="card overflow-x-auto">
          <table className="table">
            <thead><tr><th>Date</th><th>Règle</th><th>Gravité</th><th>Raison</th><th>Statut</th><th /></tr></thead>
            <tbody>
              {data.items.map((alert) => (
                <tr key={alert.id}>
                  <td className="whitespace-nowrap">{formatDate(alert.occurred_at)}</td>
                  <td>{alert.rule_id}</td>
                  <td><Badge value={alert.severity} labels={SEVERITY} /></td>
                  <td>{alert.reason}</td>
                  <td><Badge value={alert.status} labels={STATUS} /></td>
                  <td><Link className="text-indigo-700 underline" to={`/alerts/${alert.id}`}>Détail</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pagination page={page} pageSize={20} total={data.total} onChange={setPage} />
        </div>
      )}
    </>
  )
}
