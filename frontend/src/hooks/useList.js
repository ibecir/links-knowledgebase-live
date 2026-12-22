import { useCallback, useEffect, useState } from 'react'

// A list loaded from the API, with loading/error state. `fetchList` must keep the same
// identity between renders (a function from api.js, or one wrapped in useCallback).
// `setItems` lets the calling hook apply its own changes without refetching.
export function useList(fetchList) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let ignore = false
    fetchList()
      .then((data) => {
        if (!ignore) {
          setItems(data)
          setError(null)
        }
      })
      .catch((err) => {
        if (!ignore) setError(err.message)
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })
    return () => {
      ignore = true
    }
  }, [fetchList, attempt])

  const reload = useCallback(() => {
    setLoading(true)
    setError(null)
    setAttempt((n) => n + 1)
  }, [])

  return { items, setItems, loading, error, reload }
}
