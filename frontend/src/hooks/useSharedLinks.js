import { useCallback } from 'react'
import * as api from '../services/api.js'
import { useList } from './useList.js'

// Links other users shared with the current user.
export function useSharedLinks() {
  const { items: links, setItems: setLinks, loading, error, reload } = useList(api.getSharedLinks)

  const updateLink = useCallback(
    async (id, data) => {
      const link = await api.updateLink(id, data)
      // Merge: the response has the link's fields only, not who shared it or how.
      setLinks((current) => current.map((l) => (l.id === id ? { ...l, ...link } : l)))
    },
    [setLinks],
  )

  return { links, loading, error, reload, updateLink }
}
