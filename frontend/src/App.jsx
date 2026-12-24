import { Navigate, Outlet, Route, Routes } from 'react-router'
import Layout from './components/Layout.jsx'
import { useAuthStore } from './context/authStore.js'
import EmailLinkPage from './pages/EmailLinkPage.jsx'
import LinksPage from './pages/LinksPage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import QuestionsPage from './pages/QuestionsPage.jsx'
import SharedLinksPage from './pages/SharedLinksPage.jsx'
import TeamsPage from './pages/TeamsPage.jsx'

function ProtectedRoute() {
  const token = useAuthStore((s) => s.token)
  return token ? <Outlet /> : <Navigate to="/login" replace />
}

function PublicOnlyRoute() {
  const token = useAuthStore((s) => s.token)
  return token ? <Navigate to="/" replace /> : <Outlet />
}

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route element={<PublicOnlyRoute />}>
          <Route path="/login" element={<LoginPage />} />
        </Route>
        <Route path="/open" element={<EmailLinkPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<LinksPage />} />
          <Route path="/shared" element={<SharedLinksPage />} />
          <Route path="/questions" element={<QuestionsPage />} />
          <Route path="/teams" element={<TeamsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}
