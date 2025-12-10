import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import Navigation from '../components/Navigation'

interface Plan {
  id: number
  plan_id: string
  start_date: string
  end_date: string
  status: string
  sender_name: string
  receiver_name: string | null
  sent_at: string | null
  created_at: string
  summary: {
    total_personnel: number
    total_areas: number
    total_operations: number
  } | null
}

const getStatusLabel = (status: string): string => {
  const statusMap: Record<string, string> = {
    'in_progress': 'В доработке',
    'sent': 'Отправлено',
    'completed': 'Завершен',
  }
  return statusMap[status] || status
}

const getStatusColor = (status: string): string => {
  const colorMap: Record<string, string> = {
    'in_progress': 'bg-yellow-100 text-yellow-800',
    'sent': 'bg-blue-100 text-blue-800',
    'completed': 'bg-green-100 text-green-800',
  }
  return colorMap[status] || 'bg-gray-100 text-gray-800'
}

function PlansPage() {
  const { user } = useAuth()
  const [plans, setPlans] = useState<Plan[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchPlans()
  }, [])

  const fetchPlans = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/factory-plan/plans/', {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        throw new Error('Ошибка загрузки планов')
      }

      const data = await response.json()
      setPlans(data)
    } catch (err: any) {
      setError(err.message || 'Ошибка загрузки планов')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-gray-600">Загрузка...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold text-gray-900">Планы производства</h1>
            <Link
              to="/plans/create"
              className="px-4 py-2 bg-[#4CAF50] text-white rounded-md hover:bg-green-600 focus:outline-none focus:ring-2 focus:ring-green-500"
            >
              Создать план
            </Link>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          {plans.length === 0 ? (
            <div className="bg-white shadow rounded-lg p-6 text-center">
              <p className="text-gray-600">Планы не найдены</p>
            </div>
          ) : (
            <div className="bg-white shadow overflow-hidden sm:rounded-md">
              <ul className="divide-y divide-gray-200">
                {plans.map((plan) => (
                  <li key={plan.id}>
                    <Link
                      to={`/plans/${plan.id}`}
                      className="block hover:bg-gray-50 px-4 py-4 sm:px-6"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <div className="flex items-center">
                            <p className="text-lg font-medium text-gray-900">
                              План {plan.plan_id}
                            </p>
                            <span
                              className={`ml-3 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(
                                plan.status
                              )}`}
                            >
                              {getStatusLabel(plan.status)}
                            </span>
                          </div>
                          <div className="mt-2 sm:flex sm:justify-between">
                            <div className="sm:flex">
                              <p className="flex items-center text-sm text-gray-500">
                                Период: {new Date(plan.start_date).toLocaleDateString('ru-RU')} -{' '}
                                {new Date(plan.end_date).toLocaleDateString('ru-RU')}
                              </p>
                            </div>
                            <div className="mt-2 flex items-center text-sm text-gray-500 sm:mt-0">
                              <p>Отправитель: {plan.sender_name}</p>
                              {plan.receiver_name && (
                                <p className="ml-4">Получатель: {plan.receiver_name}</p>
                              )}
                            </div>
                          </div>
                          {plan.summary && (
                            <div className="mt-2 flex items-center text-sm text-gray-500">
                              <span className="mr-4">
                                Персонал: {plan.summary.total_personnel}
                              </span>
                              <span className="mr-4">Участков: {plan.summary.total_areas}</span>
                              <span>Операций: {plan.summary.total_operations}</span>
                            </div>
                          )}
                        </div>
                      </div>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default PlansPage

