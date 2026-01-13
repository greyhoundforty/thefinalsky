import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import LandingPage from './components/LandingPage'
import Login from './components/Login'
import Dashboard from './components/Dashboard'
import UserDiscovery from './components/UserDiscovery'
import { api } from './utils/api'
import './App.css'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [user, setUser] = useState(null)
  const [currentView, setCurrentView] = useState('landing')
  const [showLogin, setShowLogin] = useState(false)

  useEffect(() => {
    // Check for Last.fm callback
    const urlParams = new URLSearchParams(window.location.search)
    const lastfmSuccess = urlParams.get('lastfm_success')
    const lastfmError = urlParams.get('lastfm_error')
    
    if (lastfmSuccess === 'true') {
      // Last.fm connected successfully, refresh profile
      window.history.replaceState({}, document.title, window.location.pathname)
      const token = localStorage.getItem('access_token')
      if (token) {
        checkAuth()
      }
    } else if (lastfmError) {
      // Last.fm connection failed
      window.history.replaceState({}, document.title, window.location.pathname)
      alert(`Last.fm connection failed: ${lastfmError}`)
    }
    
    // Check if user is already authenticated
    const token = localStorage.getItem('access_token')
    if (token && !lastfmSuccess) {
      checkAuth()
    }
  }, [])

  const checkAuth = async () => {
    try {
      const profile = await api.getProfile()
      setUser(profile)
      setIsAuthenticated(true)
      setCurrentView('dashboard')
    } catch (error) {
      // Token invalid, clear it
      localStorage.removeItem('access_token')
      setIsAuthenticated(false)
    }
  }

  const handleLogin = (token, userData) => {
    localStorage.setItem('access_token', token)
    setUser(userData)
    setIsAuthenticated(true)
    setCurrentView('dashboard')
    setShowLogin(false)
  }

  const handleLogout = () => {
    localStorage.removeItem('access_token')
    setIsAuthenticated(false)
    setUser(null)
    setCurrentView('landing')
  }

  if (showLogin && !isAuthenticated) {
    return <Login onLogin={handleLogin} onClose={() => setShowLogin(false)} />
  }

  if (isAuthenticated) {
    return (
      <div className="app">
        <nav className="app-nav">
          <div className="nav-brand">Finalsky</div>
          <div className="nav-links">
            <button 
              className={currentView === 'dashboard' ? 'active' : ''}
              onClick={() => setCurrentView('dashboard')}
            >
              My Music
            </button>
            <button 
              className={currentView === 'discover' ? 'active' : ''}
              onClick={() => setCurrentView('discover')}
            >
              Discover
            </button>
            <div className="nav-user">
              <span>@{user?.handle}</span>
              <button onClick={handleLogout}>Logout</button>
            </div>
          </div>
        </nav>
        <main className="app-main">
          {currentView === 'dashboard' && <Dashboard user={user} />}
          {currentView === 'discover' && <UserDiscovery />}
        </main>
      </div>
    )
  }

  return (
    <LandingPage onGetStarted={() => setShowLogin(true)} />
  )
}

export default App
