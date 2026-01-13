import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { api, APIError } from '../utils/api'
import './Dashboard.css'

function Dashboard({ user }) {
  const [scrobbles, setScrobbles] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [page, setPage] = useState(1)
  const [hasMore, setHasMore] = useState(true)
  const [filter, setFilter] = useState('all') // 'all', 'today', 'week', 'month'

  useEffect(() => {
    if (user?.lastfm_connected) {
      loadScrobbles()
    } else {
      setLoading(false)
    }
  }, [user, page, filter])

  const loadScrobbles = async () => {
    try {
      setLoading(true)
      setError('')
      const data = await api.getScrobbles(50, page)
      setScrobbles(prev => page === 1 ? data : [...prev, ...data])
      setHasMore(data.length === 50)
    } catch (err) {
      if (err instanceof APIError) {
        setError(err.message || 'Failed to load scrobbles')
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

  // Sort scrobbles by timestamp (newest first) and then filter
  const sortedScrobbles = [...scrobbles].sort((a, b) => {
    return new Date(b.timestamp) - new Date(a.timestamp)
  })

  const filteredScrobbles = sortedScrobbles.filter(scrobble => {
    if (filter === 'all') return true
    const scrobbleDate = new Date(scrobble.timestamp)
    const now = new Date()
    const diff = now - scrobbleDate
    const days = Math.floor(diff / (1000 * 60 * 60 * 24))

    if (filter === 'today') return days === 0
    if (filter === 'week') return days <= 7
    if (filter === 'month') return days <= 30
    return true
  })

  // Group scrobbles by date for better organization
  const groupedScrobbles = filteredScrobbles.reduce((groups, scrobble) => {
    const date = new Date(scrobble.timestamp)
    const dateKey = date.toLocaleDateString('en-US', { 
      weekday: 'long', 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    })
    if (!groups[dateKey]) {
      groups[dateKey] = []
    }
    groups[dateKey].push(scrobble)
    return groups
  }, {})

  const handleConnectLastFM = async () => {
    try {
      const authUrl = await api.getLastFMAuthUrl()
      window.location.href = authUrl
    } catch (error) {
      setError('Failed to initiate Last.fm connection. Please try again.')
    }
  }

  if (!user?.lastfm_connected) {
    return (
      <div className="dashboard-empty">
        <div className="empty-icon">🎵</div>
        <h2 className="h2">Connect Last.fm</h2>
        <p className="body-medium">
          Connect your Last.fm account to view your scrobbled music
        </p>
        <button className="cta-button" onClick={handleConnectLastFM}>
          Connect Last.fm
        </button>
      </div>
    )
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div>
          <h1 className="h1">My Music</h1>
          <p className="body-medium">
            Your scrobbled tracks from Last.fm
          </p>
        </div>
        <div className="filter-buttons">
          {['all', 'today', 'week', 'month'].map((f) => (
            <button
              key={f}
              className={`filter-button ${filter === f ? 'active' : ''}`}
              onClick={() => {
                setFilter(f)
                setPage(1)
                setScrobbles([])
              }}
            >
              {f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="error-banner">
          {error}
        </div>
      )}

      {loading && scrobbles.length === 0 ? (
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading your scrobbles...</p>
        </div>
      ) : filteredScrobbles.length === 0 ? (
        <div className="dashboard-empty">
          <div className="empty-icon">🎧</div>
          <p className="body-medium">No scrobbles found for this period</p>
        </div>
      ) : (
        <>
          <div className="scrobbles-container">
            {Object.entries(groupedScrobbles).map(([dateKey, dateScrobbles], groupIndex) => (
              <div key={dateKey} className="scrobbles-date-group">
                <h2 className="date-header">{dateKey}</h2>
                <div className="scrobbles-grid">
                  {dateScrobbles.map((scrobble, index) => (
                    <motion.div
                      key={`${scrobble.timestamp}-${index}`}
                      className="scrobble-card"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: (groupIndex * 0.1) + (index * 0.02) }}
                      whileHover={{ scale: 1.02, y: -5 }}
                    >
                      {scrobble.image && (
                        <div className="scrobble-image-container">
                          <img 
                            src={scrobble.image} 
                            alt={`${scrobble.artist} - ${scrobble.track}`}
                            className="scrobble-image"
                            onError={(e) => {
                              e.target.style.display = 'none'
                            }}
                          />
                        </div>
                      )}
                      <div className="scrobble-content">
                        <div className="scrobble-track">{scrobble.track}</div>
                        <div className="scrobble-artist">{scrobble.artist}</div>
                        {scrobble.album && (
                          <div className="scrobble-album">{scrobble.album}</div>
                        )}
                        <div className="scrobble-time">{formatDate(scrobble.timestamp)}</div>
                      </div>
                      {scrobble.url && (
                        <a
                          href={scrobble.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="scrobble-link"
                          onClick={(e) => e.stopPropagation()}
                        >
                          →
                        </a>
                      )}
                    </motion.div>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {hasMore && !loading && (
            <div className="load-more-container">
              <button
                className="load-more-button"
                onClick={() => setPage(prev => prev + 1)}
                disabled={loading}
              >
                {loading ? 'Loading...' : 'Load More'}
              </button>
            </div>
          )}

          {loading && scrobbles.length > 0 && (
            <div className="loading-more">
              <div className="spinner"></div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default Dashboard
