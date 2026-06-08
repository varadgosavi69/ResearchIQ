import { useState } from 'react'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'

export default function App() {
  const [documents, setDocuments] = useState([])

  return (
    <div className="flex h-screen overflow-hidden bg-slate-950">
      <Sidebar documents={documents} setDocuments={setDocuments} />
      <ChatPanel hasDocuments={documents.length > 0} />
    </div>
  )
}
