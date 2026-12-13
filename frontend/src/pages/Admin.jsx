import { useState } from 'react'
import { formatDate, Message } from '../components/ui'
import { api } from '../services/api'
import { useApi } from '../services/useApi'

export default function Admin() {
  const users = useApi('/users')
  const rules = useApi('/rules')
  const audit = useApi('/audit?limit=30')
  const [failure, setFailure] = useState('')

  async function send(path, method, json, done) {
    setFailure('')
    try {
      await api(path, { method, json })
      done?.()
      audit.reload()
    } catch (e) {
      setFailure(e.message)
    }
  }

  function createUser(event) {
    event.preventDefault()
    const form = event.target
    send('/users', 'POST', Object.fromEntries(new FormData(form)), () => { form.reset(); users.reload() })
  }

  return (
    <>
      <h1 className="text-2xl font-bold">Administration</h1>
      <Message error={failure || users.error || rules.error || audit.error} />
      <section className="card space-y-3">
        <h2 className="font-semibold">Comptes</h2>
        <ul className="text-sm">{users.data?.map((u) => <li key={u.id}>{u.email} : {u.role}</li>)}</ul>
        <form onSubmit={createUser} className="flex flex-wrap gap-2">
          <input className="input" name="email" type="email" placeholder="E-mail" aria-label="E-mail" required />
          <input className="input" name="password" type="password" placeholder="Mot de passe (10 car. min.)"
            aria-label="Mot de passe" minLength={10} maxLength={72} autoComplete="new-password" required />
          <select className="input" name="role" aria-label="Rôle"><option value="analyst">analyst</option><option value="admin">admin</option></select>
          <button className="btn">Créer le compte</button>
        </form>
      </section>
      <section className="card overflow-x-auto">
        <h2 className="mb-2 font-semibold">Règles de détection</h2>
        <table className="table">
          <thead><tr><th>Règle</th><th>Description</th><th>Seuils</th><th>Active</th></tr></thead>
          <tbody>
            {rules.data?.map((rule) => (
              <tr key={rule.id}>
                <td>{rule.id} : {rule.name}</td>
                <td>{rule.description}</td>
                <td>
                  {Object.entries(rule.threshold_config).map(([key, value]) => (
                    <label key={key} className="block text-xs">{key}
                      <input className="input ml-2 w-20 py-1" type="number" min="0" defaultValue={value}
                        onBlur={(e) => Number(e.target.value) !== value &&
                          send(`/rules/${rule.id}`, 'PATCH', { threshold_config: { [key]: Number(e.target.value) } }, rules.reload)} />
                    </label>
                  ))}
                </td>
                <td>
                  <input type="checkbox" aria-label={`Activer ${rule.id}`} checked={rule.enabled}
                    onChange={(e) => send(`/rules/${rule.id}`, 'PATCH', { enabled: e.target.checked }, rules.reload)} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="card overflow-x-auto">
        <h2 className="mb-2 font-semibold">Historique d’audit</h2>
        <table className="table">
          <thead><tr><th>Date</th><th>Utilisateur</th><th>Action</th><th>Cible</th></tr></thead>
          <tbody>
            {audit.data?.map((a) => (
              <tr key={a.id}>
                <td>{formatDate(a.timestamp)}</td><td>{a.user ?? '-'}</td><td>{a.action}</td>
                <td>{a.target_type} {a.target_id}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  )
}
