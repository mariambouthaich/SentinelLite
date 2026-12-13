import { useEffect, useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Admin from './pages/Admin'
import AlertDetail from './pages/AlertDetail'
import Alerts from './pages/Alerts'
import Anomalies from './pages/Anomalies'
import Dashboard from './pages/Dashboard'
import Events from './pages/Events'
import Login from './pages/Login'
import { api } from './services/api'

export default function App() {
  const [user, setUser] = useState(undefined)

  useEffect(() => {
    const expire = () => setUser(null)
    window.addEventListener('session-expired', expire)
    api('/me').then(setUser).catch(expire)
    return () => window.removeEventListener('session-expired', expire)
  }, [])

  async function logout() {
    await api('/auth/logout', { method: 'POST' }).catch(() => {})
    setUser(null)
  }

  if (user === undefined) return <p className="p-6">Chargement…</p>
  // Sans session, aucune page privée n'est rendue (l'API vérifie aussi chaque route).
  if (!user) return <Login onLogin={setUser} />
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout user={user} onLogout={logout} />}>
          <Route index element={<Dashboard />} />
          <Route path="alerts" element={<Alerts />} />
          <Route path="alerts/:id" element={<AlertDetail />} />
          <Route path="events" element={<Events />} />
          <Route path="anomalies" element={<Anomalies />} />
          {user.role === 'admin' && <Route path="admin" element={<Admin />} />}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
