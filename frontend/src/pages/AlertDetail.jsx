import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { Badge, EventTable, formatDate, Message, SEVERITY, STATUS } from '../components/ui'
import { api } from '../services/api'
import { useApi } from '../services/useApi'

export default function AlertDetail() {
  const { id } = useParams()
  const { data, error, loading, reload } = useApi(`/alerts/${encodeURIComponent(id)}`)
  const [failure, setFailure] = useState('')

  async function setStatus(status) {
    setFailure('')
    try {
      await api(`/alerts/${data.id}`, { method: 'PATCH', json: { status } })
      reload()
    } catch (e) {
      setFailure(e.message)
    }
  }

  if (!data) return <Message error={error} loading={loading} />
  return (
    <>
      <Link className="text-sm text-indigo-700 underline" to="/alerts">← Retour aux alertes</Link>
      <h1 className="text-2xl font-bold">Alerte n° {data.id} ({data.rule_id})</h1>
      <section className="card space-y-2">
        <p><Badge value={data.severity} labels={SEVERITY} /> <Badge value={data.status} labels={STATUS} /></p>
        <p>{data.reason}</p>
        <p className="text-sm text-slate-500">Dernier événement : {formatDate(data.occurred_at)}</p>
        <div className="flex flex-wrap gap-2">
          {Object.entries(STATUS).map(([value, label]) => (
            <button key={value} className="btn-light" disabled={data.status === value}
              onClick={() => setStatus(value)}>Marquer : {label}</button>
          ))}
        </div>
        <Message error={failure} />
      </section>
      <section className="card">
        <h2 className="mb-2 font-semibold">Événements déclencheurs ({data.events.length})</h2>
        <EventTable events={data.events} />
      </section>
    </>
  )
}
