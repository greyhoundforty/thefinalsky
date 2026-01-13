import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { api, APIError } from '../utils/api'
import './Login.css'

function Login({ onLogin, onClose }) {
  const [step, setStep] = useState('atproto') // 'atproto', 'lastfm', 'success'
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [lastfmConnecting, setLastfmConnecting] = useState(false)

  const handleAtProtoLogin = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await api.loginAtProto(handle, password)
      localStorage.setItem('access_token', response.access_token)
      
      // Check if Last.fm is already connected
      const profile = await api.getProfile()
      if (profile.lastfm_connected) {
        onLogin(response.access_token, {
          handle: response.handle,
          did: response.did,
          lastfm_connected: true,
        })
      } else {
        setStep('lastfm')
      }
    } catch (err) {
      if (err instanceof APIError) {
        setError(err.message || 'Login failed. Please check your credentials.')
      } else {
        setError('An unexpected error occurred. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleLastFMConnect = async () => {
    setError('')
    setLastfmConnecting(true)

    try {
      const authUrl = await api.getLastFMAuthUrl()
      // Redirect to Last.fm OAuth
      window.location.href = authUrl
    } catch (err) {
      setError('Failed to initiate Last.fm connection. Please try again.')
      setLastfmConnecting(false)
    }
  }

  const handleSkipLastFM = () => {
    // User can skip Last.fm connection for now
    const token = localStorage.getItem('access_token')
    if (token) {
      api.getProfile().then(profile => {
        onLogin(token, profile)
      })
    }
  }

  return (
    <div className="login-overlay" onClick={onClose}>
      <motion.div
        className="login-modal"
        onClick={(e) => e.stopPropagation()}
        initial={{ opacity: 0, scale: 0.9, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.9, y: 20 }}
        transition={{ duration: 0.3 }}
      >
        <button className="login-close" onClick={onClose}>×</button>

        <AnimatePresence mode="wait">
          {step === 'atproto' && (
            <motion.div
              key="atproto"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.3 }}
            >
              <h2 className="login-title">Login with AT Protocol</h2>
              <p className="login-subtitle">
                Enter your AT Proto handle and app password
              </p>

              <form onSubmit={handleAtProtoLogin} className="login-form">
                <div className="form-group">
                  <label htmlFor="handle">Handle</label>
                  <input
                    id="handle"
                    type="text"
                    value={handle}
                    onChange={(e) => setHandle(e.target.value)}
                    placeholder="yourhandle.bsky.social"
                    required
                    disabled={loading}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="password">App Password</label>
                  <input
                    id="password"
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your app password"
                    required
                    disabled={loading}
                  />
                  <small className="form-hint">
                    Use an app password, not your main account password
                  </small>
                </div>

                {error && <div className="error-message">{error}</div>}

                <button
                  type="submit"
                  className="login-button"
                  disabled={loading}
                >
                  {loading ? 'Logging in...' : 'Login'}
                </button>
              </form>
            </motion.div>
          )}

          {step === 'lastfm' && (
            <motion.div
              key="lastfm"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.3 }}
            >
              <h2 className="login-title">Connect Last.fm</h2>
              <p className="login-subtitle">
                Connect your Last.fm account to view your scrobbled music
              </p>

              <div className="lastfm-connect">
                <div className="lastfm-icon">🎵</div>
                <p className="body-medium">
                  You'll be redirected to Last.fm to authorize the connection.
                  This allows us to fetch your scrobbled tracks.
                </p>

                {error && <div className="error-message">{error}</div>}

                <div className="lastfm-actions">
                  <button
                    className="login-button"
                    onClick={handleLastFMConnect}
                    disabled={lastfmConnecting}
                  >
                    {lastfmConnecting ? 'Connecting...' : 'Connect Last.fm'}
                  </button>
                  <button
                    className="login-button-secondary"
                    onClick={handleSkipLastFM}
                    disabled={lastfmConnecting}
                  >
                    Skip for now
                  </button>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  )
}

export default Login
