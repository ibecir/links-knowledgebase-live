import { useCallback } from 'react'
import * as api from '../services/api.js'
import { useList } from './useList.js'

// Who one of the user's own links is shared with.
export function useShares(linkId) {
  const fetchShares = useCallback(() => api.getShares(linkId), [linkId])
  const { items: shares, setItems: setShares, loading, error, reload } = useList(fetchShares)

  // Each action throws on failure so the panel can show the error.
  const addShare = useCallback(
    async (data) => {
      const share = await api.createShare(linkId, data)
      setShares((current) => [...current, share])
    },
    [linkId, setShares],
  )

  const updateShare = useCallback(
    async (id, permission) => {
      const share = await api.updateShare(linkId, id, { permission })
      setShares((current) => current.map((s) => (s.id === id ? share : s)))
    },
    [linkId, setShares],
  )

  const removeShare = useCallback(
    async (id) => {
      await api.deleteShare(linkId, id)
      setShares((current) => current.filter((s) => s.id !== id))
    },
    [linkId, setShares],
  )

  return { shares, loading, error, reload, addShare, updateShare, removeShare }
}
