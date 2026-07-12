import { useState } from 'react'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'

export default function App() {
  const [documents, setDocuments] = useState([])
  const [sessions, setSessions] = useState([])
  const [activeSessionId, setActiveSessionId] = useState(null)

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      <Sidebar
        documents={documents}
        setDocuments={setDocuments}
        sessions={sessions}
        setSessions={setSessions}
        activeSessionId={activeSessionId}
        setActiveSessionId={setActiveSessionId}
      />
      <ChatPanel
        hasDocuments={documents.length > 0}
        sessions={sessions}
        setSessions={setSessions}
        activeSessionId={activeSessionId}
        setActiveSessionId={setActiveSessionId}
      />
    </div>
  )
}
