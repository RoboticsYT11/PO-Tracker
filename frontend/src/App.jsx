import React from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AuthProvider } from './contexts/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import POGenerator from './pages/POGenerator'
import FactoryEntry from './pages/FactoryEntry'
import AccountsAdmin from './pages/AccountsAdmin'
import Settings from './pages/Settings'

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="min-h-screen bg-gray-50">
          <Toaster position="top-right" />
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Dashboard />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/po-generator"
              element={
                <ProtectedRoute allowedRoles={['PO_GENERATOR', 'IT_ADMIN']}>
                  <Layout>
                    <POGenerator />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/factory-entry"
              element={
                <ProtectedRoute allowedRoles={['FACTORY_ENTRY', 'IT_ADMIN']}>
                  <Layout>
                    <FactoryEntry />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/accounts"
              element={
                <ProtectedRoute allowedRoles={['ACCOUNTS_ADMIN', 'IT_ADMIN']}>
                  <Layout>
                    <AccountsAdmin />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/settings"
              element={
                <ProtectedRoute allowedRoles={['IT_ADMIN']}>
                  <Layout>
                    <Settings />
                  </Layout>
                </ProtectedRoute>
              }
            />
          </Routes>
        </div>
      </Router>
    </AuthProvider>
  )
}

export default App