import { useCallback } from 'react'
import * as api from '../services/api.js'
import { useList } from './useList.js'

export const TEAM_NAME_MAX = 100

const byName = (a, b) => a.name.localeCompare(b.name)

// The teams the current user belongs to, with actions that keep the list in sync.
export function useTeams() {
  const { items: teams, setItems: setTeams, loading, error, reload } = useList(api.getTeams)

  const replaceTeam = useCallback(
    (team) => setTeams((current) => current.map((t) => (t.id === team.id ? team : t)).sort(byName)),
    [setTeams],
  )
  const dropTeam = useCallback((id) => setTeams((current) => current.filter((t) => t.id !== id)), [setTeams])

  // Each action throws on failure so the calling form/card can show the error.
  const createTeam = useCallback(
    async (name) => {
      const team = await api.createTeam({ name })
      setTeams((current) => [...current, team].sort(byName))
    },
    [setTeams],
  )

  const renameTeam = useCallback(async (id, name) => replaceTeam(await api.updateTeam(id, { name })), [replaceTeam])

  const deleteTeam = useCallback(
    async (id) => {
      await api.deleteTeam(id)
      dropTeam(id)
    },
    [dropTeam],
  )

  const addMember = useCallback(async (id, email) => replaceTeam(await api.addTeamMember(id, email)), [replaceTeam])

  const removeMember = useCallback(
    async (id, userId) => {
      await api.removeTeamMember(id, userId)
      setTeams((current) =>
        current.map((t) => (t.id === id ? { ...t, members: t.members.filter((m) => m.id !== userId) } : t)),
      )
    },
    [setTeams],
  )

  const leaveTeam = useCallback(
    async (id, userId) => {
      await api.removeTeamMember(id, userId)
      dropTeam(id)
    },
    [dropTeam],
  )

  return { teams, loading, error, reload, createTeam, renameTeam, deleteTeam, addMember, removeMember, leaveTeam }
}
