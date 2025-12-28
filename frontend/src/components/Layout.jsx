import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { 
  HomeIcon, 
  DocumentPlusIcon, 
  TruckIcon, 
  ChartBarIcon, 
  CogIcon, 
  LogOutIcon,
  UserIcon
} from 'lucide-react'

const Layout = ({ children }) => {
  const { user, logout, hasRole } = useAuth()
  const location = useLocation()

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: HomeIcon, roles: ['PO_GENERATOR', 'FACTORY_ENTRY', 'ACCOUNTS_ADMIN', 'IT_ADMIN'] },
    { name: 'PO Generator', href: '/po-generator', icon: DocumentPlusIcon, roles: ['PO_GENERATOR', 'IT_ADMIN'] },
    { name: 'Factory Entry', href: '/factory-entry', icon: TruckIcon, roles: ['FACTORY_ENTRY', 'IT_ADMIN'] },
    { name: 'Accounts', href: '/accounts', icon: ChartBarIcon, roles: ['ACCOUNTS_ADMIN', 'IT_ADMIN'] },
    { name: 'Settings', href: '/settings', icon: CogIcon, roles: ['IT_ADMIN'] },
  ]

  const filteredNavigation = navigation.filter(item => 
    item.roles.some(role => hasRole(role))
  )

  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar */}
      <div className="flex flex-col w-64 bg-white shadow-lg">
        <div className="flex items-center justify-center h-16 px-4 bg-primary-600">
          <h1 className="text-xl font-bold text-white">PO Tracking</h1>
        </div>
        
        <nav className="flex-1 px-4 py-6 space-y-2">
          {filteredNavigation.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.href
            
            return (
              <Link
                key={item.name}
                to={item.href}
                className={`flex items-center px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                  isActive
                    ? 'bg-primary-100 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                }`}
              >
                <Icon className="w-5 h-5 mr-3" />
                {item.name}
              </Link>
            )
          })}
        </nav>
        
        {/* User info and logout */}
        <div className="p-4 border-t border-gray-200">
          <div className="flex items-center mb-3">
            <UserIcon className="w-8 h-8 text-gray-400 mr-3" />
            <div>
              <p className="text-sm font-medium text-gray-900">{user?.full_name}</p>
              <p className="text-xs text-gray-500">{user?.role}</p>
            </div>
          </div>
          <button
            onClick={logout}
            className="flex items-center w-full px-4 py-2 text-sm font-medium text-gray-600 rounded-lg hover:bg-gray-100 hover:text-gray-900 transition-colors"
          >
            <LogOutIcon className="w-5 h-5 mr-3" />
            Logout
          </button>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-50 p-6">
          {children}
        </main>
      </div>
    </div>
  )
}

export default Layout