import { useCallback } from 'react'
import * as api from '../services/api.js'
import { useList } from './useList.js'

// The current user's own links, with create/update/delete actions that keep the
// list in sync without refetching it.
export function useLinks() {
  const { items: links, setItems: setLinks, loading, error, reload } = useList(api.getLinks)

  // Each action throws on failure so the calling form/card can show the error.
  const createLink = useCallback(
    async (data) => {
      const link = await api.createLink(data)
      setLinks((current) => [link, ...current])
    },
    [setLinks],
  )

  const updateLink = useCallback(
    async (id, data) => {
      const link = await api.updateLink(id, data)
      setLinks((current) => current.map((l) => (l.id === id ? link : l)))
    },
    [setLinks],
  )

  const deleteLink = useCallback(
    async (id) => {
      await api.deleteLink(id)
      setLinks((current) => current.filter((l) => l.id !== id))
    },
    [setLinks],
  )

  const ingestLink = useCallback(
    async (id) => {
      const link = await api.ingestLink(id)
      setLinks((current) => current.map((l) => (l.id === id ? link : l)))
    },
    [setLinks],
  )

  return { links, loading, error, reload, createLink, updateLink, deleteLink, ingestLink }
}
