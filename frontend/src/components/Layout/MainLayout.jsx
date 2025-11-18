import React from 'react'
import { Outlet, Link, useNavigate } from 'react-router-dom'
import { MapPin, BarChart3, LogOut } from 'lucide-react'

function MainLayout() {
  const navigate = useNavigate()

  const handleLogout = () => {
    localStorage.removeItem('token')
    navigate('/login')
  }

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-gradient-to-r from-green-600 to-green-700 text-white shadow-lg">
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <span className="text-3xl">🌍</span>
              <div>
                <h1 className="text-2xl font-bold">Agrismart Africa</h1>
                <p className="text-green-100 text-sm">Plateforme de Gestion Agricole</p>
              </div>
            </div>
            <nav className="flex items-center space-x-4">
              <Link
                to="/"
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-green-700 transition"
              >
                <MapPin size={18} />
                <span>Carte</span>
              </Link>
              <Link
                to="/dashboard"
                className="flex items-center space-x-2 px-4 py-2 rounded-lg hover:bg-green-700 transition"
              >
                <BarChart3 size={18} />
                <span>Dashboard</span>
              </Link>
              <button
                onClick={handleLogout}
                className="flex items-center space-x-2 px-4 py-2 bg-red-600 rounded-lg hover:bg-red-700 transition"
              >
                <LogOut size={18} />
                <span>Déconnexion</span>
              </button>
            </nav>
          </div>
        </div>
      </header>
      <main className="flex-1 overflow-hidden">
        <Outlet />
      </main>
    </div>
  )
}

export default MainLayout
