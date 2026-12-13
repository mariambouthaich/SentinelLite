import BarChart from '../components/BarChart'
import { Message, SEVERITY, STATUS } from '../components/ui'
import { useApi } from '../services/useApi'

export default function Dashboard() {
  const { data, error, loading } = useApi('/stats/overview')
  if (!data) return <Message error={error} loading={loading} />
  const counters = [
    ['Événements', data.events_total],
    ['Échecs de connexion', data.failed_logins],
    ['Alertes', data.alerts_total],
    ['Alertes non résolues', data.alerts_open],
  ]
  const bars = (object, labels = {}) =>
    Object.entries(object).sort().map(([key, value]) => ({ label: labels[key] ?? key, value }))

  return (
    <>
      <h1 className="text-2xl font-bold">Tableau de bord</h1>
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {counters.map(([label, value]) => (
          <div key={label} className="card">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="text-3xl font-bold" data-testid={label}>{value}</p>
          </div>
        ))}
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <BarChart title="Événements par jour" data={data.events_by_day.map((d) => ({ label: d.day, value: d.count }))} />
        <BarChart title="Alertes par gravité" data={bars(data.alerts_by_severity, SEVERITY)} />
        <BarChart title="Alertes par règle" data={bars(data.alerts_by_rule)} />
        <BarChart title="Alertes par statut" data={bars(data.alerts_by_status, STATUS)} />
      </div>
    </>
  )
}
