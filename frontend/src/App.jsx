/**
 * App.jsx — root application component.
 * Wires ChatWindow and AnalyticsPanel together.
 */

import { useState } from 'react'
import ChatWindow from './components/ChatWindow'
import AnalyticsPanel from './components/AnalyticsPanel'

export default function App() {
  const [analytics, setAnalytics] = useState(null)

  function handleReset() {
    setAnalytics(null)
    // Force ChatWindow to remount and start a fresh session
    window.location.reload()
  }

  return (
    <main className="app">
      <ChatWindow onAnalyticsReady={setAnalytics} />
      {analytics && (
        <AnalyticsPanel analytics={analytics} onClose={handleReset} />
      )}
    </main>
  )
}
