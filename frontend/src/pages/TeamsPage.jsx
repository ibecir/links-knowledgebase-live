import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import Spinner from '../components/Spinner.jsx'
import TeamCard from '../components/TeamCard.jsx'
import TeamForm from '../components/TeamForm.jsx'
import { useTeams } from '../hooks/useTeams.js'

export default function TeamsPage() {
  const { teams, loading, error, reload, createTeam, renameTeam, deleteTeam, addMember, removeMember, leaveTeam } =
    useTeams()
  const [adding, setAdding] = useState(false)

  async function handleCreate(name) {
    await createTeam(name)
    setAdding(false)
  }

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Teams</h1>
        {!adding && !loading && !error && (
          <button type="button" className="btn btn-primary" onClick={() => setAdding(true)}>
            New team
          </button>
        )}
      </div>

      {adding && (
        <div className="card add-card">
          <h2 className="link-title">New team</h2>
          <TeamForm submitLabel="Create team" onSubmit={handleCreate} onCancel={() => setAdding(false)} />
        </div>
      )}

      {loading ? (
        <Spinner label="Loading your teams…" />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : teams.length === 0 ? (
        !adding && (
          <div className="card empty">
            <p>No teams yet.</p>
            <p className="muted">Create one to share links with several people at once.</p>
          </div>
        )
      ) : (
        <ul className="link-list">
          {teams.map((team) => (
            <li key={team.id}>
              <TeamCard
                team={team}
                onRename={renameTeam}
                onDelete={deleteTeam}
                onAddMember={addMember}
                onRemoveMember={removeMember}
                onLeave={leaveTeam}
              />
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
