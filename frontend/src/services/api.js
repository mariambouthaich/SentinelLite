// Le jeton reste dans un cookie HttpOnly : le JavaScript ne le lit jamais.
export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

export function query(params) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) search.set(key, value)
  })
  const text = search.toString()
  return text ? `?${text}` : ''
}

export async function api(path, { method = 'GET', json, form } = {}) {
  const headers = { 'X-Requested-With': 'sentinellite' }
  if (json) headers['Content-Type'] = 'application/json'
  const response = await fetch(`/api${path}`, {
    method,
    headers,
    credentials: 'same-origin',
    body: json ? JSON.stringify(json) : form,
  })
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    const detail = Array.isArray(data.detail) ? data.detail.map((d) => d.msg).join(', ') : data.detail
    if (response.status === 401 && path !== '/auth/login') window.dispatchEvent(new Event('session-expired'))
    throw new ApiError(response.status, detail || `Erreur ${response.status}`)
  }
  return response.status === 204 ? null : response.json()
}
