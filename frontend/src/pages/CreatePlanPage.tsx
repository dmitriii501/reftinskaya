import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Navigation from '../components/Navigation'

interface Area {
  name: string
  order: number
  operations: Operation[]
}

interface Operation {
  name: string
  personnel_count: number
  order: number
}

function CreatePlanPage() {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  
  const [formData, setFormData] = useState({
    start_date: '',
    end_date: '',
  })
  
  const [areas, setAreas] = useState<Area[]>([
    {
      name: '',
      order: 0,
      operations: [
        {
          name: '',
          personnel_count: 0,
          order: 0,
        },
      ],
    },
  ])

  const addArea = () => {
    setAreas([
      ...areas,
      {
        name: '',
        order: areas.length,
        operations: [
          {
            name: '',
            personnel_count: 0,
            order: 0,
          },
        ],
      },
    ])
  }

  const removeArea = (index: number) => {
    setAreas(areas.filter((_, i) => i !== index))
  }

  const updateArea = (index: number, field: keyof Area, value: any) => {
    const newAreas = [...areas]
    newAreas[index] = { ...newAreas[index], [field]: value }
    setAreas(newAreas)
  }

  const addOperation = (areaIndex: number) => {
    const newAreas = [...areas]
    newAreas[areaIndex].operations.push({
      name: '',
      personnel_count: 0,
      order: newAreas[areaIndex].operations.length,
    })
    setAreas(newAreas)
  }

  const removeOperation = (areaIndex: number, operationIndex: number) => {
    const newAreas = [...areas]
    newAreas[areaIndex].operations = newAreas[areaIndex].operations.filter(
      (_, i) => i !== operationIndex
    )
    setAreas(newAreas)
  }

  const updateOperation = (
    areaIndex: number,
    operationIndex: number,
    field: keyof Operation,
    value: any
  ) => {
    const newAreas = [...areas]
    newAreas[areaIndex].operations[operationIndex] = {
      ...newAreas[areaIndex].operations[operationIndex],
      [field]: value,
    }
    setAreas(newAreas)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/factory-plan/plans/', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          start_date: formData.start_date,
          end_date: formData.end_date,
          areas: areas.map((area, idx) => ({
            ...area,
            order: idx,
            operations: area.operations.map((op, opIdx) => ({
              ...op,
              order: opIdx,
            })),
          })),
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || errorData.detail || 'Ошибка создания плана')
      }

      const data = await response.json()
      navigate(`/plans/${data.id}`)
    } catch (err: any) {
      setError(err.message || 'Ошибка создания плана')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="mb-6">
            <h1 className="text-3xl font-bold text-gray-900">Создать план производства</h1>
            <p className="mt-2 text-gray-600">Заполните информацию о плане потребности в персонале</p>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="bg-white shadow rounded-lg p-6">
            <div className="grid grid-cols-2 gap-4 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Дата начала *
                </label>
                <input
                  type="date"
                  required
                  value={formData.start_date}
                  onChange={(e) =>
                    setFormData({ ...formData, start_date: e.target.value })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Дата окончания *
                </label>
                <input
                  type="date"
                  required
                  value={formData.end_date}
                  onChange={(e) =>
                    setFormData({ ...formData, end_date: e.target.value })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                />
              </div>
            </div>

            <div className="mb-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-semibold text-gray-900">Участки производства</h2>
                <button
                  type="button"
                  onClick={addArea}
                  className="px-3 py-1 text-sm bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
                >
                  + Добавить участок
                </button>
              </div>

              {areas.map((area, areaIndex) => (
                <div key={areaIndex} className="mb-6 p-4 border border-gray-200 rounded-lg">
                  <div className="flex justify-between items-center mb-3">
                    <h3 className="text-md font-medium text-gray-700">
                      Участок {areaIndex + 1}
                    </h3>
                    <button
                      type="button"
                      onClick={() => removeArea(areaIndex)}
                      className="text-red-600 hover:text-red-800 text-sm"
                    >
                      Удалить
                    </button>
                  </div>

                  <div className="mb-3">
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Название участка *
                    </label>
                    <input
                      type="text"
                      required
                      value={area.name}
                      onChange={(e) => updateArea(areaIndex, 'name', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-green-500 focus:border-green-500"
                      placeholder="Например: Участок сборки"
                    />
                  </div>

                  <div className="mb-3">
                    <div className="flex justify-between items-center mb-2">
                      <label className="block text-sm font-medium text-gray-700">
                        Операции
                      </label>
                      <button
                        type="button"
                        onClick={() => addOperation(areaIndex)}
                        className="px-2 py-1 text-xs bg-gray-200 text-gray-700 rounded hover:bg-gray-300"
                      >
                        + Добавить операцию
                      </button>
                    </div>

                    {area.operations.map((operation, operationIndex) => (
                      <div
                        key={operationIndex}
                        className="mb-2 p-3 bg-gray-50 rounded flex gap-2"
                      >
                        <input
                          type="text"
                          required
                          value={operation.name}
                          onChange={(e) =>
                            updateOperation(areaIndex, operationIndex, 'name', e.target.value)
                          }
                          placeholder="Название операции"
                          className="flex-1 px-2 py-1 border border-gray-300 rounded text-sm focus:outline-none focus:ring-green-500 focus:border-green-500"
                        />
                        <input
                          type="number"
                          required
                          min="0"
                          value={operation.personnel_count}
                          onChange={(e) =>
                            updateOperation(
                              areaIndex,
                              operationIndex,
                              'personnel_count',
                              parseInt(e.target.value) || 0
                            )
                          }
                          placeholder="Кол-во"
                          className="w-24 px-2 py-1 border border-gray-300 rounded text-sm focus:outline-none focus:ring-green-500 focus:border-green-500"
                        />
                        <button
                          type="button"
                          onClick={() => removeOperation(areaIndex, operationIndex)}
                          className="text-red-600 hover:text-red-800 text-sm"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            <div className="flex justify-end gap-3">
              <button
                type="button"
                onClick={() => navigate('/plans')}
                className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
              >
                Отмена
              </button>
              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 bg-[#4CAF50] text-white rounded-md hover:bg-green-600 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Создание...' : 'Создать план'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default CreatePlanPage

