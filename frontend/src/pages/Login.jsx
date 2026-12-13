import { useState } from 'react'
import { api } from '../services/api'
import { Message } from '../components/ui'

export default function Login({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    setError('')
    try {
      const { user } = await api('/auth/login', { method: 'POST', json: { email, password } })
      onLogin(user)
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-4">
      <form onSubmit={submit} className="card w-full max-w-sm space-y-3">
        <h1 className="text-xl font-bold text-indigo-700">SentinelLite</h1>
        <p className="text-sm text-slate-500">Connexion à la plateforme d’analyse</p>
        <label className="block text-sm">E-mail
          <input className="input mt-1 w-full" type="email" autoComplete="username" required
            value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label className="block text-sm">Mot de passe
          <input className="input mt-1 w-full" type="password" autoComplete="current-password" required
            value={password} onChange={(e) => setPassword(e.target.value)} />
        </label>
        <Message error={error} />
        <button className="btn w-full">Se connecter</button>
      </form>
    </main>
  )
}
