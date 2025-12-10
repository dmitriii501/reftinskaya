import { Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import Navigation from '../components/Navigation'

// Функция для получения читаемого названия роли
const getRoleDisplayName = (role: any): string => {
  if (!role) return 'Не указана'
  
  if (typeof role === 'string') return role
  
  if (typeof role === 'object') {
    // Если есть description, используем его
    if (role.description) return role.description
    
    // Преобразуем код роли в читаемое название
    const roleNames: Record<string, string> = {
      'production_director': 'Директор по производству',
      'factory_hr': 'HR-специалист от Фабрики',
      'outsourcing_director': 'Директор по аутсорсингу',
      'outsourcing_manager': 'Менеджер от Аутсорсера',
      'outsourcing_hr': 'HR-специалист от Аутсорсера',
      'temp_employee': 'Временный сотрудник',
      'commandant': 'Комендант',
      'factory_master': 'Мастер от Фабрики',
      'outsourcing_master': 'Мастер от Аутсорсера',
    }
    
    return roleNames[role.name] || role.name || 'Не указана'
  }
  
  return 'Не указана'
}

function DashboardPage() {
  const { user } = useAuth()

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="mb-6">
            <h1 className="text-3xl font-bold text-gray-900">Панель управления</h1>
            <p className="mt-2 text-gray-600">
              Добро пожаловать, {user?.first_name || user?.username || 'Пользователь'}!
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-6">
            <Link
              to="/plans"
              className="bg-white shadow rounded-lg p-6 hover:shadow-lg transition-shadow"
            >
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Планы производства</h3>
              <p className="text-gray-600 text-sm">Просмотр и создание планов потребности в персонале</p>
            </Link>
            
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">HR Планы</h3>
              <p className="text-gray-600 text-sm">Планы распределения персонала от HR</p>
            </div>
            
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Планы аутсорсинга</h3>
              <p className="text-gray-600 text-sm">Планы распределения персонала от Аутсорсера</p>
            </div>
          </div>

          {user && (
            <div className="bg-white shadow rounded-lg p-6 mb-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Информация о пользователе</h2>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="text-sm text-gray-500">Имя пользователя:</span>
                  <p className="text-gray-900">{user.username}</p>
                </div>
                {user.email && (
                  <div>
                    <span className="text-sm text-gray-500">Email:</span>
                    <p className="text-gray-900">{user.email}</p>
                  </div>
                )}
                {user.first_name && (
                  <div>
                    <span className="text-sm text-gray-500">Имя:</span>
                    <p className="text-gray-900">{user.first_name} {user.last_name || ''}</p>
                  </div>
                )}
                {user.role && (
                  <div>
                    <span className="text-sm text-gray-500">Роль:</span>
                    <p className="text-gray-900">{getRoleDisplayName(user.role)}</p>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default DashboardPage

