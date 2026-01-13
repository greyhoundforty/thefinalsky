import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { api, APIError } from '../utils/api'
import './UserDiscovery.css'

function UserDiscovery() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadUsers()
  }, [])

  const loadUsers = async () => {
    try {
      setLoading(true)
      setError('')
      const data = await api.discoverUsers()
      setUsers(data)
    } catch (err) {
      if (err instanceof APIError) {
        setError(err.message || 'Failed to load users')
      } else {
        setError('An unexpected error occurred')
      }
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString) => {
    const date = new Date(dateString)
    const now = new Date()
    const diff = now - date
    const minutes = Math.floor(diff / 60000)
    const hours = Math.floor(minutes / 60)
    const days = Math.floor(hours / 24)

    if (minutes < 1) return 'Just now'
    if (minutes < 60) return `${minutes}m ago`
    if (hours < 24) return `${hours}h ago`
    if (days < 7) return `${days}d ago`
    return date.toLocaleDateString()
  }

  if (loading) {
    return (
      <div className="discovery">
        <h1 className="h1">Discover Users</h1>
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Finding users with Last.fm connected...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="discovery">
      <div className="discovery-header">
        <div>
          <h1 className="h1">Discover Users</h1>
          <p className="body-medium">
            Find AT Protocol users you follow who have connected their Last.fm accounts
          </p>
        </div>
        <button className="refresh-button" onClick={loadUsers}>
          Refresh
        </button>
      </div>

      {error && (
        <div className="error-banner">
          {error}
        </div>
      )}

      {users.length === 0 ? (
        <div className="discovery-empty">
          <div className="empty-icon">👥</div>
          <h2 className="h2">No users found</h2>
          <p className="body-medium">
            No users you follow have connected their Last.fm accounts yet.
            Share Finalsky with your friends!
          </p>
        </div>
      ) : (
        <div className="users-grid">
          {users.map((user, index) => (
            <motion.div
              key={user.handle}
              className="user-card"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              whileHover={{ scale: 1.02, y: -5 }}
            >
              <div className="user-header">
                <div className="user-avatar">
                  {user.handle.charAt(0).toUpperCase()}
                </div>
                <div className="user-info">
                  <div className="user-handle">@{user.handle}</div>
                  {user.lastfm_username && (
                    <div className="user-lastfm">
                      🎵 {user.lastfm_username}
                    </div>
                  )}
                </div>
              </div>

              {user.recent_scrobbles && user.recent_scrobbles.length > 0 && (
                <div className="user-scrobbles">
                  <h3 className="user-scrobbles-title">Recent Tracks</h3>
                  <div className="scrobbles-list">
                    {user.recent_scrobbles.slice(0, 5).map((scrobble, idx) => (
                      <div key={idx} className="scrobble-item">
                        <div className="scrobble-item-artist">{scrobble.artist}</div>
                        <div className="scrobble-item-track">{scrobble.track}</div>
                        <div className="scrobble-item-time">
                          {formatDate(scrobble.timestamp)}
                        </div>
                      </div>
                    ))}
                  </div>
                  {user.recent_scrobbles.length > 5 && (
                    <div className="more-scrobbles">
                      +{user.recent_scrobbles.length - 5} more
                    </div>
                  )}
                </div>
              )}

              {(!user.recent_scrobbles || user.recent_scrobbles.length === 0) && (
                <div className="no-scrobbles">
                  <p className="body-small">No recent scrobbles</p>
                </div>
              )}
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}

export default UserDiscovery
