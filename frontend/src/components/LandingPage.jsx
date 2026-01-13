import { motion } from 'framer-motion'
import '../styles/landing.css'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.2,
      delayChildren: 0.1,
    },
  },
}

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

const featureVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: [0.22, 1, 0.36, 1],
    },
  },
}

function LandingPage({ onGetStarted }) {
  const features = [
    {
      icon: '🎵',
      title: 'Your Music',
      description: 'View all your scrobbled tracks from Last.fm in a beautiful, curated interface.',
    },
    {
      icon: '🔗',
      title: 'AT Protocol',
      description: 'Login with your AT Proto handle and connect with the decentralized social web.',
    },
    {
      icon: '👥',
      title: 'Discover Friends',
      description: 'Find users you follow on Bluesky and see what music they\'re listening to.',
    },
  ]

  return (
    <div className="landing">
      <div className="landing-overlay"></div>
      <motion.div
        className="landing-content"
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        {/* Hero Section */}
        <section className="hero">
          <motion.h1 className="hero-title display-large" variants={itemVariants}>
            Your Music on{' '}
            <span className="text-gradient">AT Protocol</span>
          </motion.h1>
          <motion.p className="hero-subtitle body-large" variants={itemVariants}>
            Bridge your Last.fm scrobbles with the decentralized social web.
            Discover what your friends are listening to and share your musical journey.
          </motion.p>
          <motion.div variants={itemVariants}>
            <button className="cta-button" onClick={onGetStarted}>
              Get Started
            </button>
          </motion.div>
        </section>

        {/* Features Section */}
        <section className="features">
          <div className="features-container">
            <motion.h2
              className="features-title h2"
              variants={itemVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true, amount: 0.3 }}
            >
              Everything You Need
            </motion.h2>
            <div className="features-grid">
              {features.map((feature, index) => (
                <motion.div
                  key={index}
                  className="feature-card"
                  variants={featureVariants}
                  initial="hidden"
                  whileInView="visible"
                  viewport={{ once: true, amount: 0.3 }}
                  transition={{ delay: index * 0.1 }}
                  whileHover={{ scale: 1.02 }}
                >
                  <div className="feature-icon">{feature.icon}</div>
                  <h3 className="feature-title">{feature.title}</h3>
                  <p className="feature-description body-medium">
                    {feature.description}
                  </p>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* Footer */}
        <footer className="footer">
          <p className="body-small">
            Finalsky / Lastsky — Bridging music and the decentralized web
          </p>
        </footer>
      </motion.div>
    </div>
  )
}

export default LandingPage
