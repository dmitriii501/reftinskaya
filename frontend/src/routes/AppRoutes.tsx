import { Routes, Route, Navigate } from 'react-router-dom'
import LoginPage from '../pages/LoginPage'
import DashboardPage from '../pages/DashboardPage'
import PlansPage from '../pages/PlansPage'
import CreatePlanPage from '../pages/CreatePlanPage'
import { useAuth } from '../contexts/AuthContext'

function AppRoutes() {
  const { isAuthenticated, loading } = useAuth()

  // Показываем загрузку пока проверяем аутентификацию
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-gray-600">Загрузка...</div>
      </div>
    )
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />}
      />
      <Route
        path="/dashboard"
        element={isAuthenticated ? <DashboardPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/plans"
        element={isAuthenticated ? <PlansPage /> : <Navigate to="/login" replace />}
      />
      <Route
        path="/plans/create"
        element={isAuthenticated ? <CreatePlanPage /> : <Navigate to="/login" replace />}
      />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}

export default AppRoutes

