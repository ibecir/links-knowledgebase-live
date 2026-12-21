import { useCallback, useEffect, useState } from 'react'
import * as api from '../services/api.js'

// The current user's links, with loading/error state and create/update/delete
// actions that keep the list in sync without refetching it.
export function useLinks() {
  const [links, setLinks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let ignore = false
    api
      .getLinks()
      .then((data) => {
        if (!ignore) {
          setLinks(data)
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
  }, [attempt])

  const reload = useCallback(() => {
    setLoading(true)
    setError(null)
    setAttempt((n) => n + 1)
  }, [])

  // Each action throws on failure so the calling form/card can show the error.
  const createLink = useCallback(async (data) => {
    const link = await api.createLink(data)
    setLinks((current) => [link, ...current])
  }, [])

  const updateLink = useCallback(async (id, data) => {
    const link = await api.updateLink(id, data)
    setLinks((current) => current.map((l) => (l.id === id ? link : l)))
  }, [])

  const deleteLink = useCallback(async (id) => {
    await api.deleteLink(id)
    setLinks((current) => current.filter((l) => l.id !== id))
  }, [])

  return { links, loading, error, reload, createLink, updateLink, deleteLink }
}
