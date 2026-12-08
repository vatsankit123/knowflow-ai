import { useCallback, useEffect, useState } from 'react'
import { getErrorMessage } from '../api/client'

// Loads data for a page. `key` identifies the request (e.g. the URL params);
// whenever it changes a new load starts and `loading` is true until it settles.
// Loading is derived (result.key !== key) so no state is set synchronously in
// the effect body.
export function useApiData(loader, key) {
  const [reloadTick, setReloadTick] = useState(0)
  const [result, setResult] = useState({ key: null, data: null, error: null })
  const requestKey = `${key}#${reloadTick}`

  useEffect(() => {
    let cancelled = false
    loader()
      .then((data) => {
        if (!cancelled) setResult({ key: requestKey, data, error: null })
      })
      .catch((err) => {
        if (!cancelled) setResult({ key: requestKey, data: null, error: getErrorMessage(err) })
      })
    return () => {
      cancelled = true
    }
    // `loader` is recreated each render; `requestKey` captures what matters.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requestKey])

  const reload = useCallback(() => setReloadTick((tick) => tick + 1), [])
  const settled = result.key === requestKey

  return {
    data: settled ? result.data : null,
    error: settled ? result.error : null,
    loading: !settled,
    reload,
  }
}
