import { useCallback, useEffect, useState } from 'react'
import { api } from './api'

export function useApi(path) {
  const [state, setState] = useState({ data: null, error: '', loading: true })
  const [version, setVersion] = useState(0)
  useEffect(() => {
    let active = true
    setState((previous) => ({ ...previous, error: '', loading: true }))
    api(path)
      .then((data) => active && setState({ data, error: '', loading: false }))
      .catch((e) => active && setState({ data: null, error: e.message, loading: false }))
    return () => { active = false }
  }, [path, version])
  const reload = useCallback(() => setVersion((v) => v + 1), [])
  return { ...state, reload }
}
