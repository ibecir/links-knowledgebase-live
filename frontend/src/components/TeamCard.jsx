import { useState } from 'react'
import { useAuthStore } from '../context/authStore.js'
import { TEAM_NAME_MAX } from '../hooks/useTeams.js'
import ConfirmModal from './ConfirmModal.jsx'
import Modal from './Modal.jsx'
import TextForm from './TextForm.jsx'

// A team the user belongs to. The owner manages it; other members can only leave.
export default function TeamCard({ team, onRename, onDelete, onAddMember, onRemoveMember, onLeave }) {
  const user = useAuthStore((s) => s.user)
  const isOwner = team.owner_id === user?.id
  const [modal, setModal] = useState(null) // null | add-member | rename | delete | leave | a member to remove
  const close = () => setModal(null)

  return (
    <>
      <article className="card link-card">
        <h2 className="link-title">{team.name}</h2>
        <ul className="row-list">
          {team.members.map((member) => (
            <li key={member.id} className="row">
              <span className="row-name">
                {member.email}
                {member.id === team.owner_id && <span className="muted"> · Owner</span>}
              </span>
              {isOwner && member.id !== team.owner_id && (
                <button
                  type="button"
                  className="btn btn-secondary"
                  aria-label={`Remove ${member.email}`}
                  onClick={() => setModal(member)}
                >
                  Remove
                </button>
              )}
            </li>
          ))}
        </ul>
        <div className="actions">
          {isOwner ? (
            <>
              <button type="button" className="btn btn-secondary" onClick={() => setModal('add-member')}>
                Add member
              </button>
              <button type="button" className="btn btn-secondary" onClick={() => setModal('rename')}>
                Rename
              </button>
              <button type="button" className="btn btn-secondary" onClick={() => setModal('delete')}>
                Delete
              </button>
            </>
          ) : (
            <button type="button" className="btn btn-secondary" onClick={() => setModal('leave')}>
              Leave
            </button>
          )}
        </div>
      </article>

      {modal === 'add-member' && (
        <Modal title={`Add a member to “${team.name}”`} onClose={close}>
          <TextForm
            label="Email"
            type="email"
            placeholder="person@example.com"
            submitLabel="Add member"
            onSubmit={async (email) => {
              await onAddMember(team.id, email)
              close()
            }}
            onCancel={close}
          />
        </Modal>
      )}
      {modal === 'rename' && (
        <Modal title="Rename team" onClose={close}>
          <TextForm
            label="Team name"
            initialValue={team.name}
            maxLength={TEAM_NAME_MAX}
            submitLabel="Save"
            onSubmit={async (name) => {
              await onRename(team.id, name)
              close()
            }}
            onCancel={close}
          />
        </Modal>
      )}
      {modal === 'delete' && (
        <ConfirmModal
          title={`Delete “${team.name}”?`}
          text="Links shared with this team will no longer be shared with it. The links themselves are kept."
          confirmLabel="Delete"
          onConfirm={() => onDelete(team.id)}
          onClose={close}
        />
      )}
      {modal === 'leave' && (
        <ConfirmModal
          title={`Leave “${team.name}”?`}
          text="You will lose access to links shared with this team, and your links will stop being shared with it."
          confirmLabel="Leave"
          onConfirm={() => onLeave(team.id, user.id)}
          onClose={close}
        />
      )}
      {modal?.email && (
        <ConfirmModal
          title={`Remove ${modal.email}?`}
          text="They will lose access to links shared with this team, and their links will stop being shared with it."
          confirmLabel="Remove"
          onConfirm={() => onRemoveMember(team.id, modal.id)}
          onClose={close}
        />
      )}
    </>
  )
}
