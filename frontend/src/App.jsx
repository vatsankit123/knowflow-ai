// Route table (TASK-008 step 5): /login, /articles, /articles/new,
// /articles/:id, /articles/:id/edit, /articles/:id/versions, /categories, /ask-ai.
import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/AppLayout'
import ProtectedRoute from './routes/ProtectedRoute'
import AskAiPage from './pages/AskAiPage'
import ArticleDetailPage from './pages/ArticleDetailPage'
import ArticleFormPage from './pages/ArticleFormPage'
import ArticleVersionsPage from './pages/ArticleVersionsPage'
import ArticlesListPage from './pages/ArticlesListPage'
import CategoriesPage from './pages/CategoriesPage'
import LoginPage from './pages/LoginPage'
import NotFoundPage from './pages/NotFoundPage'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/articles" replace />} />
          <Route path="/articles" element={<ArticlesListPage />} />
          <Route path="/articles/:id" element={<ArticleDetailPage />} />
          <Route path="/ask-ai" element={<AskAiPage />} />

          {/* Cosmetic role gates: the backend is the real enforcement point. */}
          <Route element={<ProtectedRoute roles={['ADMIN', 'EDITOR']} />}>
            <Route path="/articles/new" element={<ArticleFormPage />} />
            <Route path="/articles/:id/edit" element={<ArticleFormPage />} />
            <Route path="/articles/:id/versions" element={<ArticleVersionsPage />} />
          </Route>
          <Route element={<ProtectedRoute roles={['ADMIN']} />}>
            <Route path="/categories" element={<CategoriesPage />} />
          </Route>

          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  )
}
