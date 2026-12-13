import { useState } from 'react'
import { EventTable, Message, Pagination } from '../components/ui'
import { api, query } from '../services/api'
import { useApi } from '../services/useApi'

export default function Events() {
  const [page, setPage] = useState(1)
  const [username, setUsername] = useState('')
  const [report, setReport] = useState(null)
  const [notice, setNotice] = useState('')
  const [failure, setFailure] = useState('')
  const [busy, setBusy] = useState(false)
  const { data, error, loading, reload } = useApi(`/events${query({ page, page_size: 25, username })}`)

  async function run(action) {
    setBusy(true)
    setFailure('')
    setNotice('')
    try {
      await action()
    } catch (e) {
      setFailure(e.message)
    } finally {
      setBusy(false)
    }
  }

  const importFile = (event) => {
    event.preventDefault()
    const form = new FormData(event.target)
    setReport(null)
    run(async () => {
      setReport(await api('/events/import', { method: 'POST', form }))
      setPage(1)
      reload()
    })
  }

  const analyse = () => run(async () => {
    const r = await api('/analysis/run', { method: 'POST' })
    setNotice(`${r.events_analyzed} événements analysés : ${r.alerts_created} alerte(s) créée(s), ${r.alerts_updated} mise(s) à jour.`)
  })

  return (
    <>
      <h1 className="text-2xl font-bold">Événements</h1>
      <section className="card space-y-3">
        <form onSubmit={importFile} className="flex flex-wrap items-center gap-3">
          <label className="text-sm">Fichier CSV ou JSON (5 Mo max)
            <input className="input ml-2" type="file" name="file" accept=".csv,.json" required />
          </label>
          <button className="btn" disabled={busy}>Importer</button>
          <button type="button" className="btn-light" disabled={busy} onClick={analyse}>Lancer l’analyse</button>
        </form>
        <Message error={failure} />
        {notice && <p role="status" className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-800">{notice}</p>}
        {report && (
          <div role="status" className="rounded-lg bg-slate-100 p-3 text-sm">
            <p>{report.total_rows} lignes : {report.imported} importées, {report.duplicates} doublons, {report.invalid} invalides.</p>
            <ul className="mt-1 list-inside list-disc text-red-700">
              {report.errors.map((e) => <li key={e.line}>Ligne {e.line} : {e.message}</li>)}
            </ul>
          </div>
        )}
      </section>
      <section className="card">
        <label className="text-sm">Compte
          <input className="input mb-2 ml-2" value={username} placeholder="demo_user03" maxLength={64}
            onChange={(e) => { setUsername(e.target.value.trim()); setPage(1) }} />
        </label>
        <Message error={error} loading={loading && !data} />
        {data && (
          <>
            <EventTable events={data.items} />
            <Pagination page={page} pageSize={25} total={data.total} onChange={setPage} />
          </>
        )}
      </section>
    </>
  )
}
