import { useCallback } from 'react'
import * as api from '../services/api.js'
import { useList } from './useList.js'

// The current user's own links, with create/update/delete/ingest actions that keep the
// list in sync without refetching it.
export function useLinks() {
  const { items: links, setItems: setLinks, loading, error, reload } = useList(api.getLinks)

  // Reads the link's page into the knowledge base, which can take a while.
  const ingestLink = useCallback(
    async (id) => {
      const change = (fields) => setLinks((current) => current.map((l) => (l.id === id ? { ...l, ...fields } : l)))
      change({ status: 'processing' })
      try {
        const { status } = await api.ingestLink(id)
        change({ status })
      } catch (err) {
        change({ status: 'failed' })
        throw err
      }
    },
    [setLinks],
  )

  // Each action throws on failure so the calling form/card can show the error.
  const createLink = useCallback(
    async (data) => {
      const link = await api.createLink(data)
      setLinks((current) => [link, ...current])
      ingestLink(link.id).catch(() => {}) // not awaited; the card shows the status
    },
    [setLinks, ingestLink],
  )

  const updateLink = useCallback(
    async (id, data) => {
      const link = await api.updateLink(id, data)
      setLinks((current) => current.map((l) => (l.id === id ? link : l)))
      if (link.status === 'pending') ingestLink(id).catch(() => {}) // new, or its URL changed
    },
    [setLinks, ingestLink],
  )

  const deleteLink = useCallback(
    async (id) => {
      await api.deleteLink(id)
      setLinks((current) => current.filter((l) => l.id !== id))
    },
    [setLinks],
  )

  return { links, loading, error, reload, createLink, updateLink, deleteLink, ingestLink }
}
