import { NavLink } from 'react-router'

export default function LinkTabs() {
  return (
    <nav className="tabs" aria-label="Links">
      <NavLink to="/" end className="tab">
        My links
      </NavLink>
      <NavLink to="/shared" className="tab">
        Shared with me
      </NavLink>
      <NavLink to="/ask" className="tab">
        Ask
      </NavLink>
    </nav>
  )
}
