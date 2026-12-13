export default function BarChart({ title, data }) {
  const max = Math.max(1, ...data.map((d) => d.value))
  return (
    <section className="card">
      <h2 className="mb-3 font-semibold">{title}</h2>
      {data.length === 0 && <p className="text-sm text-slate-500">Aucune donnée.</p>}
      <ul className="space-y-2">
        {data.map((d) => (
          <li key={d.label} className="grid grid-cols-[7rem_1fr_3rem] items-center gap-2 text-sm">
            <span className="truncate">{d.label}</span>
            <span className="h-3 rounded bg-slate-100">
              <span className="block h-3 rounded bg-indigo-500" style={{ width: `${(d.value / max) * 100}%` }} />
            </span>
            <span className="text-right tabular-nums">{d.value}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}
