import { lazy, Suspense, useState, useEffect } from 'react'
import { Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence, motion, useReducedMotion } from 'framer-motion'
import { AppProvider } from './store'
import Sidebar from './components/chrome/Sidebar'
import TabBar from './components/chrome/TabBar'
import CommandPalette from './components/chrome/CommandPalette'

const Today      = lazy(() => import('./screens/Today'))
const Journey    = lazy(() => import('./screens/Journey'))
const Studio     = lazy(() => import('./screens/Studio'))
const Talk       = lazy(() => import('./screens/Talk'))
const Words      = lazy(() => import('./screens/Words'))
const Grammar    = lazy(() => import('./screens/Grammar'))
const Sentences  = lazy(() => import('./screens/Sentences'))
const Alphabet   = lazy(() => import('./screens/Alphabet'))
const Progress   = lazy(() => import('./screens/Progress'))
const Media      = lazy(() => import('./screens/Media'))
const Tutor      = lazy(() => import('./screens/Tutor'))

function Loader() {
  return <div className="spinner" aria-label="Loading" />
}

function AnimatedRoutes() {
  const location = useLocation()
  const reduce = useReducedMotion()
  const t = reduce
    ? { initial: { opacity: 0 }, animate: { opacity: 1 }, exit: { opacity: 0 }, transition: { duration: 0.08 } }
    : { initial: { opacity: 0, y: 8 }, animate: { opacity: 1, y: 0 }, exit: { opacity: 0 }, transition: { duration: 0.18, ease: [0.22, 1, 0.36, 1] } }

  return (
    <AnimatePresence mode="sync">
      <motion.div key={location.pathname} {...t} style={{ minHeight: '70vh' }}>
        <Suspense fallback={<Loader />}>
          <Routes location={location}>
            <Route path="/"             element={<Today />} />
            <Route path="/learn"        element={<Journey />} />
            <Route path="/lab"          element={<Studio />} />
            <Route path="/conversation" element={<Talk />} />
            <Route path="/vocabulary"   element={<Words />} />
            <Route path="/grammar"      element={<Grammar />} />
            <Route path="/sentences"    element={<Sentences />} />
            <Route path="/alphabet"     element={<Alphabet />} />
            <Route path="/songs"        element={<Media kind="song" />} />
            <Route path="/video"        element={<Media kind="video" />} />
            <Route path="/tutor"        element={<Tutor />} />
            <Route path="/analytics"    element={<Progress />} />
            <Route path="*"             element={<Today />} />
          </Routes>
        </Suspense>
      </motion.div>
    </AnimatePresence>
  )
}

export default function App() {
  const [cmdOpen, setCmdOpen] = useState(false)

  useEffect(() => {
    const onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        setCmdOpen((o) => !o)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  return (
    <AppProvider>
      <div className="atmos" aria-hidden="true" />
      <div className="app">
        <Sidebar onSearch={() => setCmdOpen(true)} />
        <main className="main">
          <div className="page">
            <AnimatedRoutes />
          </div>
        </main>
      </div>
      <TabBar />
      <AnimatePresence>
        {cmdOpen && <CommandPalette key="cmd" onClose={() => setCmdOpen(false)} />}
      </AnimatePresence>
    </AppProvider>
  )
}
