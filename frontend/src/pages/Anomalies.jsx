import { useState } from 'react'
import { formatDate, Message } from '../components/ui'
import { api } from '../services/api'
import { useApi } from '../services/useApi'

const percent = (value) => `${Math.round(value * 100)} %`

export default function Anomalies() {
  const { data, error, loading, reload } = useApi('/analysis/anomalies')
  const [busy, setBusy] = useState(false)
  const [failure, setFailure] = useState('')

  async function run() {
    setBusy(true)
    setFailure('')
    try {
      await api('/analysis/run?ml=true', { method: 'POST' })
      reload()
    } catch (e) {
      setFailure(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <div className="flex items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Anomalies (modèle)</h1>
        <button className="btn" onClick={run} disabled={busy}>Lancer le modèle</button>
      </div>
      <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-900">
        Résultats d’Isolation Forest, séparés des règles. Le score sert à trier : ce n’est pas une preuve d’attaque,
        et un analyste doit vérifier chaque ligne.
      </p>
      <Message error={failure || error} loading={loading && !data} />
      {data && !data.run && <p className="text-sm text-slate-500">Le modèle n’a pas encore été lancé.</p>}
      {data?.run && (
        <>
          <section className="card overflow-x-auto">
            <h2 className="mb-2 font-semibold">Évaluation sur le jeu synthétique étiqueté</h2>
            <table className="table">
              <thead><tr><th>Méthode</th><th>Précision</th><th>Rappel</th><th>F1</th><th>Faux positifs</th></tr></thead>
              <tbody>
                {[['Isolation Forest', data.run.metrics.model], ['Règles', data.run.metrics.rules]].map(([name, m]) => (
                  <tr key={name}>
                    <td>{name}</td><td>{percent(m.precision)}</td><td>{percent(m.recall)}</td>
                    <td>{percent(m.f1)}</td><td>{m.fp}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="mt-2 text-xs text-slate-500">
              Version des données {data.run.dataset_version}. Les règles ont été conçues pour ces scénarios :
              leur score élevé ne prouve rien sur du trafic réel.
            </p>
          </section>
          <section className="card overflow-x-auto">
            <h2 className="mb-2 font-semibold">Fenêtres atypiques ({data.items.length})</h2>
            <table className="table">
              <thead><tr><th>Fenêtre</th><th>Compte</th><th>Adresse IP</th><th>Score</th><th>Événements</th><th>Échecs</th><th>Règles concordantes</th></tr></thead>
              <tbody>
                {data.items.map((a) => (
                  <tr key={a.id}>
                    <td className="whitespace-nowrap">{formatDate(a.window_start)}</td>
                    <td>{a.username}</td><td className="font-mono">{a.source_ip}</td>
                    <td>{a.score.toFixed(3)}</td><td>{a.features.events}</td><td>{a.features.failures}</td>
                    <td>{a.matched_rules.join(', ') || 'aucune (à vérifier)'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        </>
      )}
    </>
  )
}
