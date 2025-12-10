import { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { isAuthenticated as checkAuth, getUser as getStoredUser } from '../utils/auth'

interface AuthContextType {
  isAuthenticated: boolean
  user: any | null
  loading: boolean
  setAuth: (access: string, refresh: string, user: any) => void
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [authenticated, setAuthenticated] = useState(false)
  const [user, setUser] = useState<any | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Проверяем аутентификацию при загрузке
    try {
      const authStatus = checkAuth()
      setAuthenticated(authStatus)
      if (authStatus) {
        setUser(getStoredUser())
      }
    } catch (error) {
      console.error('Ошибка при проверке аутентификации:', error)
      setAuthenticated(false)
    } finally {
      setLoading(false)
    }
  }, [])

  const setAuth = (access: string, refresh: string, userData: any) => {
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    localStorage.setItem('user', JSON.stringify(userData))
    setAuthenticated(true)
    setUser(userData)
  }

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    setAuthenticated(false)
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated: authenticated,
        user,
        loading,
        setAuth,
        logout: handleLogout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

